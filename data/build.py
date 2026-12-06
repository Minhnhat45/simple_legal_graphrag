"""Collect local law documents using exact corpus law-number matches."""

import argparse
import csv
import hashlib
import json
import re
import shutil
import tempfile
from collections import Counter, defaultdict
from contextlib import ExitStack
from pathlib import Path

DATA = Path(__file__).resolve().parent
HEADER = re.compile(
    r'(?mi)^[^\S\r\n]*(?:Số|Luật số|Pháp lệnh số)[^\S\r\n]*:'
    r'[^\S\r\n]*([^\r\n]+)'
)


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


def row_hash(row):
    return hashlib.sha256(dump(row).encode('utf-8')).hexdigest()


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def csv_rows(path, required):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f'Missing columns in {path}: {required}')
        for index, row in enumerate(reader, 1):
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f'Malformed CSV record {index} in {path}')
            yield index, row


def write_csv(path, fields, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def validate(directory, ids, expected):
    """Re-read every saved document and check its exact match and source hash."""
    actual = Counter()
    with (directory / 'matches.jsonl').open(encoding='utf-8') as stream:
        matches = [json.loads(line) for line in stream]
    department_index = defaultdict(list)
    for match in matches:
        if match['law_id'] not in ids:
            raise ValueError(f'Unexpected law ID: {match}')
        if match['source'] == 'departments':
            department_index[match['output_file']].append(match)
        else:
            target = directory / match['output_file']
            if file_hash(target) != match['sha256']:
                raise ValueError(f'Copy checksum mismatch: {target}')
            record = json.loads(target.read_text(encoding='utf-8-sig'))
            if not isinstance(record.get('passage'), str):
                raise ValueError(f'Missing passage: {target}')
            if not any(e['value'] == match['law_id'] for e in match['evidence']):
                raise ValueError(f'Invalid exact-match evidence: {target}')
            actual['vilegalexperts_document_matches'] += 1
    for relative, entries in department_index.items():
        rows = list(csv_rows(directory / relative, {'Số hiệu'}))
        if len(rows) != len(entries):
            raise ValueError(f'Record count mismatch: {relative}')
        for (_, row), entry in zip(rows, entries, strict=True):
            if row['Số hiệu'] != entry['law_id'] or row_hash(row) != entry['sha256']:
                raise ValueError(f'Changed department record: {relative}')
            actual['department_records_saved'] += 1
    for key in ('department_records_saved', 'vilegalexperts_document_matches'):
        if actual[key] != expected[key]:
            raise ValueError(f'Validation count mismatch: {key}')
    return dict(actual)


def build(args, directory):
    csv.field_size_limit(100_000_000)
    corpus_counts = Counter(row['law_id'] for _, row in csv_rows(args.corpus, {'law_id'}))
    if not corpus_counts or any(not key.strip() for key in corpus_counts):
        raise ValueError('Corpus has no law IDs or contains empty IDs')
    ids = set(corpus_counts)
    write_csv(directory / 'law_ids.csv', ['law_id', 'corpus_records'],
              ({'law_id': key, 'corpus_records': corpus_counts[key]} for key in sorted(ids)))
    department_counts, expert_counts, metadata_counts = Counter(), Counter(), Counter()
    counts = Counter(corpus_records=sum(corpus_counts.values()), unique_law_ids=len(ids))
    metadata = {}
    by_name, by_url = defaultdict(set), defaultdict(set)
    paths = sorted(args.experts.rglob('*.json'))
    context_root = args.experts / 'contexts'
    context_paths = [p for p in paths if p.is_relative_to(context_root)]
    if not context_paths:
        raise ValueError(f'No context JSON files in {context_root}')
    for path in paths:
        if path.is_relative_to(context_root):
            continue
        counts['vilegalexperts_metadata_files_scanned'] += 1
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        for question_id, question in data.items():
            for context_id, context in question.get('contexts', {}).items():
                counts['vilegalexperts_metadata_occurrences_scanned'] += 1
                number, ref = context.get('Số hiệu:'), context.get('content')
                if not isinstance(number, str) or not isinstance(ref, str):
                    raise ValueError(f'Missing context identity: {path}:{question_id}:{context_id}')
                key = (ref, number)
                if key not in metadata:
                    metadata[key] = {
                        'context_file': ref, 'law_id': number, 'occurrences': 0,
                        'source_files': Counter(), 'example_metadata': context,
                        'example_location': {'file': str(path), 'question_id': question_id,
                                             'context_id': context_id},
                    }
                entry = metadata[key]
                entry['occurrences'] += 1
                entry['source_files'][str(path)] += 1
                by_name[ref].add(key)
                if context.get('link'):
                    by_url[context['link']].add(key)
    print(f'Indexed {len(metadata)} ViLegalExperts context/number pairs', flush=True)
    with ExitStack() as stack:
        matches = stack.enter_context((directory / 'matches.jsonl').open('w', encoding='utf-8'))
        issues = stack.enter_context((directory / 'issues.jsonl').open('w', encoding='utf-8'))

        def issue(record):
            issues.write(dump(record) + '\n')
            counts['issues'] += 1

        department_paths = sorted(args.departments.rglob('*.csv'))
        if not department_paths:
            raise ValueError(f'No department CSV files in {args.departments}')
        for path in department_paths:
            counts['department_files_scanned'] += 1
            with ExitStack() as files:
                writer = None
                for index, row in csv_rows(path, {'Số hiệu'}):
                    counts['department_records_scanned'] += 1
                    number = row['Số hiệu']
                    if number not in ids:
                        continue
                    relative = Path('departments') / path.relative_to(args.departments)
                    if writer is None:
                        destination = directory / relative
                        destination.parent.mkdir(parents=True, exist_ok=True)
                        stream = files.enter_context(
                            destination.open('w', encoding='utf-8-sig', newline='')
                        )
                        writer = csv.DictWriter(stream, fieldnames=list(row))
                        writer.writeheader()
                        counts['department_files_saved'] += 1
                    writer.writerow(row)
                    department_counts[number] += 1
                    counts['department_records_saved'] += 1
                    matches.write(dump({
                        'source': 'departments', 'law_id': number, 'source_file': str(path),
                        'source_record_index': index, 'output_file': relative.as_posix(),
                        'match_field': 'Số hiệu', 'sha256': row_hash(row),
                    }) + '\n')
        print(f'Saved {counts["department_records_saved"]} department records', flush=True)
        available_keys = set()
        for path in context_paths:
            counts['vilegalexperts_context_files_scanned'] += 1
            record = json.loads(path.read_text(encoding='utf-8-sig'))
            keys = by_name.get(path.name, set()) | by_url.get(record.get('link'), set())
            available_keys.update(keys)
            evidence = defaultdict(list)
            for key in sorted(keys):
                number = key[1]
                if number in ids:
                    evidence[number].append({
                        'field': 'Số hiệu:', 'value': number,
                        'join': (
                            'context_filename' if key in by_name.get(path.name, set())
                            else 'exact_document_url'
                        ),
                        'metadata_context_file': key[0],
                        'location': metadata[key]['example_location'],
                    })
            # Only the first document-number line in the opening header is eligible.
            # Mentions in the body and cited laws never count as document identity.
            header_match = HEADER.search(record.get('passage', '')[:2000])
            header = header_match.group(1).strip() if header_match else None
            if header in ids:
                evidence[header].append({'field': 'passage.header_number', 'value': header,
                                         'raw_line': header_match.group(0)})
            metadata_numbers = {key[1] for key in keys}
            if header and metadata_numbers and header not in metadata_numbers:
                issue({'type': 'header_metadata_disagreement', 'source_file': str(path),
                       'header_number': header, 'metadata_numbers': sorted(metadata_numbers)})
            if not evidence:
                continue
            relative = Path('ViLegalExperts/contexts') / path.relative_to(context_root)
            destination = directory / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(path, destination)
            digest = file_hash(path)
            counts['vilegalexperts_context_files_saved'] += 1
            for number, reasons in sorted(evidence.items()):
                expert_counts[number] += 1
                counts['vilegalexperts_document_matches'] += 1
                matches.write(dump({
                    'source': 'ViLegalExperts', 'law_id': number, 'source_file': str(path),
                    'output_file': relative.as_posix(), 'sha256': digest, 'evidence': reasons,
                }) + '\n')
        metadata_path = directory / 'ViLegalExperts/metadata_matches.jsonl'
        metadata_path.parent.mkdir(parents=True, exist_ok=True)
        with metadata_path.open('w', encoding='utf-8') as stream:
            for key, entry in sorted(metadata.items()):
                if key[1] not in ids:
                    continue
                metadata_counts[key[1]] += 1
                counts['vilegalexperts_metadata_pairs_matched'] += 1
                entry['local_document_available'] = key in available_keys
                stream.write(dump(entry) + '\n')
                if key not in available_keys:
                    counts['vilegalexperts_missing_context_pairs'] += 1
                    issue({'type': 'missing_context_document', 'law_id': key[1],
                           'context_file': key[0], 'location': entry['example_location']})
    coverage = []
    for number in sorted(ids):
        if department_counts[number] or expert_counts[number]:
            status = 'document_found'
        elif metadata_counts[number]:
            status = 'metadata_only'
        else:
            status = 'not_found'
        coverage.append({
            'law_id': number, 'department_records': department_counts[number],
            'vilegalexperts_documents': expert_counts[number],
            'vilegalexperts_metadata_pairs': metadata_counts[number],
            'status': status,
        })
    fields = list(coverage[0])
    write_csv(directory / 'coverage.csv', fields, coverage)
    missing = [row for row in coverage if row['status'] != 'document_found']
    write_csv(directory / 'missing_law_ids.csv', fields, missing)
    counts.update(
        law_ids_with_documents=len(ids) - len(missing),
        law_ids_without_documents=len(missing),
        department_law_ids=len(department_counts),
        vilegalexperts_document_law_ids=len(expert_counts),
        vilegalexperts_metadata_law_ids=len(metadata_counts),
    )
    validation = validate(directory, ids, counts)
    summary = {
        'status': 'complete',
        'counts': dict(counts),
        'validation': validation,
        'inputs': {
            'corpus': str(args.corpus),
            'departments': str(args.departments),
            'ViLegalExperts': str(args.experts),
        },
        'rule': (
            'Case-sensitive exact number equality; no fuzzy, case, accent, or internal '
            'whitespace normalization. Header extraction strips surrounding whitespace only.'
        ),
    }
    (directory / 'summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus', type=Path, default=DATA / 'vlsp' / 'corpus.csv')
    parser.add_argument(
        '--departments', type=Path, required=True, help='raw department CSV directory'
    )
    parser.add_argument('--experts', type=Path, required=True, help='raw ViLegalExperts directory')
    parser.add_argument('--output', type=Path, required=True, help='directory for filtered outputs')
    args = parser.parse_args()
    for name in ('corpus', 'departments', 'experts', 'output'):
        setattr(args, name, getattr(args, name).resolve())
    args.output.mkdir(parents=True, exist_ok=True)
    generated = ['law_ids.csv', 'departments', 'ViLegalExperts', 'matches.jsonl',
                 'issues.jsonl', 'coverage.csv', 'missing_law_ids.csv', 'summary.json']
    if any((args.output / name).exists() for name in generated):
        parser.error('Output already contains generated data; use --output with a new directory.')
    with tempfile.TemporaryDirectory(prefix='.build-', dir=args.output) as temporary:
        stage = Path(temporary)
        summary = build(args, stage)
        for name in generated:
            if (stage / name).exists():
                (stage / name).rename(args.output / name)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
