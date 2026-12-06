# Dữ liệu của dự án

Dự án dùng **nhãn điều luật của VLSP** để chấm truy hồi và **toàn văn từ CSV theo ngành và ViLegalExperts** để xây chỉ mục. Số hiệu văn bản nối hai nguồn ở bước lọc. Sau khi tách điều và đoạn, hệ thống đối chiếu nội dung để nối điều nội bộ về đúng mã điều chuẩn của VLSP.

Các lệnh dưới đây chạy từ thư mục gốc của repo. Git bỏ qua các tệp dữ liệu trong `data/` và hiện vật trong `reports/runs/`. Khi chuyển máy, cần sao chép các đầu vào và hiện vật của phép thử cần lặp lại. [Quy tắc Git](../.gitignore)

<a name="vlsp-inputs"></a>
## 1. Dữ liệu VLSP và các nguồn toàn văn

Bài thi DRiLL tại VLSP 2025 đánh giá khả năng tìm **điều luật** liên quan đến câu hỏi tiếng Việt. Các câu hỏi DRiLL bắt nguồn từ VLQA, tập hợp các tình huống trên nền tảng tư vấn pháp luật công khai. Repo dùng nhãn điều gốc để có chuẩn chung khi so các cấu hình truy hồi. [Đặc tả DRiLL](https://vlsp.org.vn/vlsp2025/eval/drill) · [Bài báo DRiLL, mục 2](https://aclanthology.org/2025.vlsp-1.16.pdf#page=2)

| Đầu vào | Nội dung và cách dùng |
| --- | --- |
| [`vlsp/corpus.csv`](vlsp/corpus.csv) | **2.157 văn bản, 59.636 điều**. Mỗi dòng có `id` và `law_id` (số hiệu văn bản). Cột `content` chứa các mục `aid` và `content_Article`. `build.py` lấy số hiệu để lọc toàn văn. Khi tạo bản chụp, chương trình đọc nội dung điều để xác minh ánh xạ. Các phép chấm câu trả lời cũng có thể đọc lại nội dung điều chuẩn từ tệp này. |
| [`vlsp/train.csv`](vlsp/train.csv) | **2.190 câu** thuộc tập huấn luyện DRiLL, với `qid`, `question` và `relevant_laws`. Trong tệp này, `relevant_laws` là danh sách **mã điều `aid`**. Repo lấy câu hỏi và nhãn từ đây để dựng các tập đánh giá nội bộ. |
| [`vlsp/eval.csv`](vlsp/eval.csv) | **100 câu chẩn đoán** đã lấy từ `train.csv` ở dự án nguồn. Tập cân bằng theo số đoạn chuẩn của chỉ mục cũ, với 50 câu có một UUID đoạn chuẩn trong `relevant_chunk_ids` và 50 câu có nhiều UUID. Repo hiện chấm ở cấp điều bằng `relevant_aids` và dùng `group` để phân tích. Một điều dài có thể tạo nhiều đoạn, nên nhóm nhiều đoạn có thể chỉ có một điều chuẩn. |
| CSV gốc theo ngành | Nguồn toàn văn chính. Các trường dùng khi nạp gồm `ID`, `Title`, `Toàn văn`, `Số hiệu` và siêu dữ liệu như cơ quan, ngày ban hành, loại văn bản, tình trạng và người ký. `ID` nhận diện bản ghi nguồn, còn `Số hiệu` là khóa dùng để lọc. |
| ViLegalExperts gốc | Bổ sung toàn văn từ `contexts/*.json`. Từ các JSON hỏi đáp và truy hồi của bộ nguồn, mã đọc mục `contexts` để lấy số hiệu, tên tệp, URL và siêu dữ liệu. ViLegalExperts cung cấp văn bản để lập chỉ mục, còn các câu hỏi tự nhiên dùng để chấm lấy từ VLSP. |

Các tệp trong `data/vlsp/` là bản sao từng byte của đầu vào dùng trong các lần chạy đã lưu. Đối chiếu bằng `sha256sum data/vlsp/{corpus,eval,train}.csv`. [Mã đọc và ánh xạ corpus](../scripts/repair_coverage.py#L39) · [Mã đọc nhãn đánh giá](../src/legal_graphrag/evaluation.py) · [Bài báo ViLegalExpert](https://arxiv.org/abs/2609.39189)

| Tệp | SHA-256 |
| --- | --- |
| `corpus.csv` | `79bf936ef8de4208beaf13e932075b12e6b9d67043311d602bf386b66ffe2edc` |
| `eval.csv` | `5768fcf9760582426862b1f35df3160c682f55b7a96ed8da269dc07de4c8cab7` |
| `train.csv` | `33826d891cde9e992be2e67d4c7d10fba309464ce138dfae54791a1235020554` |

<a name="matching-rule"></a>
## 2. Lọc toàn văn theo số hiệu

[**`data/build.py`**](build.py) đọc CSV bằng bộ phân tích có hỗ trợ trường nhiều dòng, từ chối dòng sai định dạng hoặc `law_id` trống, rồi lập danh sách số hiệu phân biệt. Danh sách này lấy từ **toàn bộ** `corpus.csv`, kể cả số hiệu chưa xuất hiện trong các câu được chọn để chấm. Nhờ vậy, các cấu hình truy hồi tìm trong cùng một phạm vi văn bản và vẫn phải phân biệt điều chuẩn với những điều khác cùng chủ đề. Toàn văn có cấu trúc điều và có thể chứa dẫn chiếu liên văn bản, nên còn cung cấp đầu vào để tạo cạnh đồ thị.

### CSV theo ngành

Chương trình quét đệ quy các tệp CSV, so toàn bộ giá trị cột `Số hiệu` với `law_id` và giữ mọi dòng khớp. Đường dẫn tương đối của từng CSV, thứ tự dòng được chọn, toàn bộ cột và giá trị trường được giữ lại. Tệp CSV được ghi lại bằng trình ghi CSV, nên mã hóa, cách đặt dấu ngoặc hoặc xuống dòng có thể khác ở cấp byte. Mỗi dòng được so SHA-256 trên JSON UTF‑8 có khóa sắp xếp để kiểm tra giá trị sau khi ghi. [Mã lọc và ghi CSV](build.py#L141) · [Mã kiểm tra kết quả](build.py#L55)

### ViLegalExperts

1. **Đọc siêu dữ liệu.** Với mỗi ngữ cảnh trong các JSON ngoài `contexts/`, lấy `content` làm tham chiếu tới tệp và `Số hiệu:` làm số hiệu. Gộp theo cặp tham chiếu và số hiệu. Lưu số lượt xuất hiện, tệp metadata và một ví dụ có vị trí gốc.
2. **Nối về toàn văn cục bộ.** Với mỗi tệp trong `contexts/`, tìm metadata bằng tên tệp hoặc URL `link` trùng chính xác. Giữ những số hiệu tìm được có trong danh sách VLSP. Bộ lọc đồng thời kiểm tra dòng đầu tiên bắt đầu bằng `Số:`, `Luật số:` hoặc `Pháp lệnh số:` trong 2.000 ký tự đầu của `passage`. Tên trường ở đầu dòng chấp nhận khác kiểu chữ. Khoảng trắng hai đầu giá trị trích từ tiêu đề được bỏ trước khi đối chiếu số hiệu.
3. **Lưu tài liệu và dấu vết.** Khi có ít nhất một số hiệu khớp, sao chép tệp ngữ cảnh một lần theo từng byte. Mỗi cặp tệp và số hiệu khớp có một bản ghi bằng chứng trong `matches.jsonl`. Metadata nhắc tới tệp không có ở máy hoặc mâu thuẫn giữa số hiệu ở tiêu đề và metadata được ghi vào `issues.jsonl`. Khi nạp, code yêu cầu mỗi tệp ngữ cảnh có đúng một số hiệu xác định trong manifest. [Đọc metadata và nối toàn văn](build.py#L100) · [Lưu kết quả đối chiếu](build.py#L173) · [Bộ nạp ngữ cảnh](../src/legal_graphrag/csv_loader.py#L130)

**Lý do so khớp chính xác.** Mã so toàn bộ số hiệu, phân biệt chữ hoa, dấu, dấu câu, số 0 đầu và khoảng trắng bên trong. Tên gần giống hoặc một số hiệu xuất hiện trong phần dẫn chiếu dễ làm gán nhầm văn bản. Điều kiện nghiêm giữ được dấu vết đối chiếu, đồng thời bỏ sót một số nguồn có cách ghi khác hoặc tiêu đề nằm ngoài cửa sổ quét. Các bản ghi cùng số hiệu vẫn được giữ để bảo toàn những khác biệt có thể có về cơ quan ban hành, ngày hoặc phiên bản. Việc xác minh đúng **điều** diễn ra sau, bằng nội dung trong cùng số hiệu. [Quy tắc so khớp](build.py#L266) · [Mã ánh xạ điều](../scripts/repair_coverage.py#L99)

### Tệp sinh ra và cách đọc độ phủ

| Tệp hoặc thư mục | Vai trò |
| --- | --- |
| [`law_ids.csv`](law_ids.csv) | Danh sách số hiệu trong VLSP và số dòng corpus của mỗi số hiệu. |
| [`departments/`](departments/) | CSV đã lọc, dùng trực tiếp để tạo `LegalDocument`. |
| [`ViLegalExperts/contexts/`](ViLegalExperts/contexts/) | Toàn văn JSON đã lọc. Bộ nạp lấy `name` và `passage`. |
| [`ViLegalExperts/metadata_matches.jsonl`](ViLegalExperts/metadata_matches.jsonl) | Cặp tham chiếu và số hiệu, tệp nguồn, số lượt xuất hiện, metadata mẫu và cờ `local_document_available`. Bộ nạp có thể dùng metadata mẫu để bổ sung thuộc tính cho ngữ cảnh có sẵn. |
| [`matches.jsonl`](matches.jsonl) | Vết đối chiếu theo dòng CSV hoặc cặp tệp ngữ cảnh và số hiệu. Ghi đường dẫn nguồn, đầu ra, bằng chứng khớp và SHA-256. Chỉ số dòng CSV tính từ 1, bỏ hàng tiêu đề. Bộ nạp đọc manifest này để lấy số hiệu cho các tệp ngữ cảnh. |
| [`coverage.csv`](coverage.csv) | Số bản ghi CSV, số tài liệu ViLegalExperts và số cặp metadata theo từng số hiệu. `document_found` nghĩa là có bản toàn văn cục bộ đã lọc. `metadata_only` nghĩa là tìm được siêu dữ liệu nhưng thiếu toàn văn cục bộ. `not_found` nghĩa là chưa tìm thấy qua các quy tắc đã dùng. |
| [`missing_law_ids.csv`](missing_law_ids.csv) | Các dòng thiếu toàn văn, gồm cả `metadata_only` và `not_found`. |
| [`issues.jsonl`](issues.jsonl), [`summary.json`](summary.json) | Các trường hợp cần đối chiếu và thống kê nguồn, độ phủ, kết quả xác thực. `summary.json` được chuyển ra sau cùng khi hoàn tất. |

Lần lọc đã lưu quét **145.106 dòng trong 1.053 CSV** và giữ **1.969 dòng trong 74 CSV**, phủ **1.857 số hiệu**. ViLegalExperts cung cấp **82 tệp toàn văn**, phủ **80 số hiệu**, trong đó **12 số hiệu** chỉ tìm được toàn văn từ nguồn này. Hợp hai nguồn có **2.051 bản ghi** cho **1.869/2.157 số hiệu**. Trong **288 số hiệu còn thiếu toàn văn**, 220 có metadata và 68 chưa tìm thấy. Số bản ghi và số hiệu là hai đơn vị đếm khác nhau. [Thống kê lần lọc](summary.json) · [Danh sách thiếu toàn văn](missing_law_ids.csv)

<a name="rebuild-the-source-filter"></a>
## 3. Chạy lại bộ lọc từ dữ liệu gốc

Cần Python **3.11 trở lên** và hai thư mục nguồn thô. Bước này chạy ngoại tuyến bằng thư viện chuẩn, không cần Qdrant, Neo4j, Ollama hay OpenRouter. Trên máy dự án, nguồn nằm trong `$HOME/Projects/data_for_legal_rag`. Khi chạy ở máy khác, đổi biến `raw_root` hoặc chỉ định từng đường dẫn. `--departments` trỏ tới thư mục **`data_departments/departments`** chứa 1.053 CSV gốc. `--experts` trỏ tới thư mục **`ViLegalExperts`** chứa `contexts/` và các JSON metadata. [Định nghĩa tham số](build.py#L277)

Bản ViLegalExperts đã kiểm chứng có 9.996 JSON ngữ cảnh và 12 JSON metadata, gồm các phần `QA_single_context/`, `structured-single-hop-IR_single_context/` và bốn JSON cục bộ trong `data_to_prepare/`. Bốn JSON này nằm ngoài các tệp theo dõi của bản Git nguồn tại máy dự án. Giữ cả chúng khi sao chép đầu vào để tái tạo thống kê và dấu vết. [Kho ViLegalExperts](https://huggingface.co/datasets/DatNguyenAIML/ViLegalExperts)

```bash
raw_root="$HOME/Projects/data_for_legal_rag"
run_dir=$(mktemp -d /tmp/graphrag-data.XXXXXXXX)

python3 data/build.py \
  --corpus data/vlsp/corpus.csv \
  --departments "$raw_root/data_departments/departments" \
  --experts "$raw_root/ViLegalExperts" \
  --output "$run_dir/filtered"
```

`data/departments/` và `data/ViLegalExperts/` trong repo là **đầu ra đã lọc**. Để chạy lại từ đầu, dùng đường dẫn nguồn ở trên. Chương trình từ chối thư mục đầu ra đã chứa các tệp sinh sẵn. Nó ghi vào thư mục tạm, đọc lại dữ liệu, kiểm tra số hiệu và checksum rồi chuyển đầu ra sang thư mục đích. [Mã kiểm tra](build.py#L55) · [Mã ghi đầu ra](build.py#L285)

So sánh độ phủ, số liệu và SHA-256 của từng bản ghi với dữ liệu đã lưu. So sánh theo bản ghi giúp bỏ qua khác biệt đường dẫn tuyệt đối của nguồn trong manifest.

```bash
python3 - "$run_dir/filtered" <<'PY'
import json
import sys
from collections import Counter
from pathlib import Path

reference, rebuilt = Path("data"), Path(sys.argv[1])

for name in ("law_ids.csv", "coverage.csv", "missing_law_ids.csv"):
    assert (rebuilt / name).read_bytes() == (reference / name).read_bytes(), name

def fingerprints(root):
    with (root / "matches.jsonl").open(encoding="utf-8") as stream:
        rows = map(json.loads, stream)
        return Counter(
            (row["source"], row["law_id"], row["output_file"], row["sha256"])
            for row in rows
        )

for field in ("counts", "validation"):
    expected = json.loads((reference / "summary.json").read_text())[field]
    actual = json.loads((rebuilt / "summary.json").read_text())[field]
    assert actual == expected, field
assert fingerprints(rebuilt) == fingerprints(reference), "matches.jsonl"
print("Khớp độ phủ, thống kê và SHA-256 của 2.051 bản ghi đã lọc.")
PY
```

## 4. Từ toàn văn đã lọc đến chỉ mục và nhãn chấm

1. **Nạp và giữ định danh nguồn.** `stream_dataset()` đọc các CSV theo ngành rồi đến các ngữ cảnh ViLegalExperts. CSV dùng `ID` làm `document_id`. Ngữ cảnh dùng `vilegal:<tên-tệp-không-đuôi>`. Bộ nạp chuẩn hóa khoảng trắng, đọc ngày theo định dạng hỗ trợ và đặt giá trị tùy chọn bị thiếu thành chuỗi rỗng. Tập đã lọc được dùng khi nạp lại corpus hoặc xây lại bản chụp. [Bộ nạp](../src/legal_graphrag/csv_loader.py#L61) · [Luồng ingest](../src/legal_graphrag/pipeline.py#L74)
2. **Tách cấu trúc và chia đoạn.** Bộ phân tích nhận diện chương, điều, khoản và điểm khi tiêu đề đủ rõ. `repair_coverage.py` chia riêng từng điều nhận diện được với cấu hình **1.800 ký tự mỗi đoạn** và **250 ký tự chồng lấp**. Mỗi đoạn có tiêu đề, số hiệu và mục. Điểm cắt được điều chỉnh theo ranh giới văn bản khi có thể. Chương trình ghi khóa `<mã-điều-nội-bộ>:chunk:<i>` cùng mã điều sở hữu. Điều dài có thể sinh nhiều đoạn để tìm kiếm, còn khi chấm chỉ tính một lần cho mỗi điều. [Bộ phân tích](../src/legal_graphrag/structure.py) · [Bộ chia đoạn](../src/legal_graphrag/chunking.py) · [Mã tạo đoạn cấp điều](../scripts/repair_coverage.py#L73)
3. **Đối chiếu nội dung điều với VLSP.** `load_corpus()` lấy `aid` và nội dung điều từ cột `content`, kiểm tra phần dữ liệu chưa phân tích và `aid` trùng. Hai phía được đưa về Unicode NFC, quy về cách ghi dấu ngoặc và khoảng trắng nhất quán, gồm khoảng trắng sau dấu câu trước chữ hoa. Toàn bộ nội dung điều VLSP sau chuẩn hóa phải dài ít nhất **30 ký tự** và xuất hiện trong **đúng một** điều nguồn cùng số hiệu. Chương trình cũng loại trường hợp nhiều `aid` cùng trỏ vào một điều nội bộ. Nhờ vậy, một trùng khớp về số hiệu hoặc tiêu đề điều chưa đủ để được tính là tìm đúng nhãn. [Mã chuẩn hóa và đối chiếu](../scripts/repair_coverage.py#L39)
4. **Đóng băng đầu vào truy hồi.** `snapshot.sqlite` lưu văn bản, điều, đoạn, quan hệ dẫn chiếu và chỉ mục toàn văn SQLite FTS5. `coverage.json` lưu ánh xạ `original_ids` theo chiều **điều nội bộ → `aid`**, mã băm và dữ liệu chẩn đoán. `mapping_gaps.json` ghi các trường hợp thiếu hoặc mơ hồ. Bước lập chỉ mục Hybrid tiếp theo mã hóa đoạn bằng BGE‑M3 và đưa biểu diễn dense, BM25 cùng payload vào Qdrant. Lần chạy ngày 19/11 kế thừa văn bản và ánh xạ từ bản chụp Linux, sao chép vector sang bộ sưu tập Qdrant mới và lưu đồ thị làm giàu trong SQLite. [Mã tạo bản chụp](../scripts/repair_coverage.py#L123) · [Mã lập chỉ mục Hybrid](../scripts/run_repaired_experiment.py#L158) · [Báo cáo OpenRouter](../reports/openrouter_experiment_20261119.md)

**Độ phủ ở cấp điều.** Bản chụp ngày 19/11 có **2.051 văn bản, 55.898 điều nội bộ và 91.405 đoạn**. Trong **59.636 `aid`** của corpus VLSP, **36.107** có ánh xạ xác minh được. Chỉ **59/100** câu chẩn đoán có ánh xạ cho mọi điều chuẩn. Khi báo cáo điểm trên toàn bộ 100 câu, thiếu điều trong chỉ mục hoặc thiếu ánh xạ đều có thể làm giảm Recall. [Ánh xạ và số liệu](../reports/runs/openrouter_20261119/snapshot/coverage.json) · [Phân tích độ phủ](../reports/fixing_failure_linux_20261118.md)

**Dựng bản chụp mới từ tập vừa lọc.** Dùng môi trường Python dự án đã cài theo [README ở thư mục gốc](../README.md). Lệnh đọc báo cáo chẩn đoán lịch sử để đối chiếu corpus và mang theo các câu hỏi M0. Có thể chạy bước này ngoại tuyến với SQLite có FTS5. Đầu ra dùng để kiểm tra độ phủ hoặc chuẩn bị một thực nghiệm mới. Để lặp lại lần chấm lịch sử, dùng bản chụp và bộ sưu tập đã được lưu cho lần đó. [Lệnh theo từng giai đoạn](../docs/THESIS_AND_EXPERIMENT_GUIDE_VNE.md#L355)

```bash
py=.venv-linux/bin/python
"$py" scripts/repair_coverage.py \
  --dataset "$run_dir/filtered" \
  --corpus data/vlsp/corpus.csv \
  --analysis reports/failure_analysis_20261107.json \
  --output "$run_dir/coverage"
```

## 5. Dữ liệu dùng trong từng phép thử

| Tập và mục đích | Nguồn, cách tạo và nơi lưu |
| --- | --- |
| **100 câu chẩn đoán** để phân tích độ phủ và lỗi truy hồi qua các giai đoạn | Lấy từ `eval.csv`. Tập chẩn đoán, nhãn chuẩn và ánh xạ được lưu trong [`coverage_v2/coverage.json` ngày 18/11](../reports/runs/linux_20261118/coverage_v2/coverage.json) và [`snapshot/coverage.json` ngày 19/11](../reports/runs/openrouter_20261119/snapshot/coverage.json). |
| **30 câu phát triển và 30 câu dự trữ cũ** để xem xét câu hỏi có nhiều điều chuẩn | [`prepare_linux_review.py`](../scripts/prepare_linux_review.py#L118) lấy câu từ `train.csv`, nhóm số hiệu theo đồng xuất hiện trong nhãn và dẫn chiếu đã lưu, bỏ họ văn bản đã gặp ở chẩn đoán và chia theo hash của họ. Ánh xạ đầy đủ không phải tiêu chí chọn. Tập dự trữ mới có 12/30 câu ánh xạ đủ và là tập thăm dò. [Danh sách đã khóa](../reports/runs/linux_20261118/review/relational_candidates.json) · [Báo cáo rà soát](../reports/fixing_failure_linux_20261118.md#relationship-review-and-relational-benchmark) |
| **400 câu tự nhiên** để so sánh cấu hình truy hồi | `held_out` trong [benchmark ngày 21/11](../reports/runs/natural_graph_20261121/benchmark.json). Lấy từ `train.csv` theo quy tắc ở phần dưới. |
| **107 bài dẫn chiếu liên văn bản** để kiểm tra truy hồi điều đích có số điều và số hiệu xác định | [`run_reference_experiment.py`](../scripts/run_reference_experiment.py#L114) lấy dẫn chiếu trực tiếp từ văn bản. Nhãn là điều nguồn và điều đích phân giải được từ chính văn bản và chỉ mục. Chọn 132 bài theo hash, mỗi số hiệu chỉ xuất hiện một lần ở cả hai vai trò nguồn và đích, rồi dành 25 bài phát triển và 107 bài kiểm tra. [Benchmark](../reports/runs/reference_follow_20261121/benchmark.json) · [Báo cáo dẫn chiếu](../reports/reference_follow_20261121.md#benchmark) |
| **165 cặp điều kiểm tra** để so trích xuất quan hệ giữa Gemma 4 và GPT‑6‑Luna | [`run_relation_model_comparison.py`](../scripts/run_relation_model_comparison.py#L199) lấy từ các đoạn dẫn chiếu đã rà soát. Mỗi nhóm có một cặp thật, một cặp đảo hướng và một cặp sai điều trong cùng văn bản đích. Có 24 cặp phát triển và 165 cặp kiểm tra, tách theo số hiệu. Từ tập này, 29 cặp quan hệ ngoài `CITES` được dùng cho phép truy hồi riêng có cấp sẵn điều nguồn. [Benchmark đối chiếu](../reports/runs/relation_model_comparison_20261121_v2/benchmark.json) · [Báo cáo mô hình](../reports/relation_model_comparison_20261121.md#dữ-liệu-và-đối-chứng) |

### Tập 400 câu tự nhiên được chọn ra sao

1. Đọc câu hỏi, `qid` và các mã điều trong `relevant_laws` từ `train.csv`. Số hiệu của từng điều đến từ `corpus.csv`. Chuẩn hóa khoảng trắng của câu hỏi và số hiệu khi kiểm tra trùng.
2. Giữ các câu có ít nhất một nhãn chuẩn và **mọi `aid` đều có ánh xạ** trong bản chụp ngày 19/11. Bỏ câu trùng mã, trùng nội dung sau chuẩn hóa hoặc dùng lại số hiệu của 100 câu chẩn đoán và 60 câu quan hệ đã chia trước. Còn **743 bản ghi ứng viên** trước bước khử trùng giữa các ứng viên và áp dụng giới hạn số hiệu trong tập mới.
3. Ưu tiên câu có nhiều điều chuẩn rồi duyệt theo thứ tự SHA-256 của `20261121:<qid>`. Khi giữ một câu, đánh dấu các số hiệu chuẩn và nội dung câu đó là đã dùng. Tập cuối có **400 câu**, gồm **343 câu một điều chuẩn** và **57 câu nhiều điều chuẩn**. Trong 57 câu đó, 53 câu có các điều chuẩn cùng số hiệu, còn 4 câu cần các điều thuộc nhiều số hiệu. [Mã chọn mẫu](../scripts/run_natural_graph_experiment.py#L54) · [Benchmark đã lưu](../reports/runs/natural_graph_20261121/benchmark.json#L1230) · [Phân tích các nhóm câu](../docs/THESIS_AND_EXPERIMENT_GUIDE_VNE.md#L192)

Tập `known_development` gồm **100 câu chẩn đoán và 30 câu phát triển cũ**, dùng để chọn tham số xếp hạng. `held_out` dành cho chấm sau hiệu chỉnh, còn `legacy_reserved` giữ 30 câu dự trữ cũ để phân tích riêng. Tệp `benchmark.json` chứa ba tập và mã băm đầu vào. Trong `held_out/`, tệp `<qid>.json` lưu các nhóm ứng viên truy hồi từng câu và `summary.json` lưu chỉ số cùng kết quả theo cấu hình. [Mã chấm và ghi đầu ra](../scripts/run_natural_graph_experiment.py#L407) · [Kết quả 400 câu](../reports/runs/natural_graph_20261121/held_out/summary.json)

Ví dụ, câu `14230` có nhãn chuẩn `aid=38276` thuộc số hiệu `91/2017/TT-BTC`. Bản chụp nối nhãn đó với điều nội bộ `vilegal:context_108279:article:22`. Khi truy hồi đoạn `vilegal:context_108279:article:22:chunk:0`, bộ chấm lấy điều sở hữu rồi quy về `38276`. Điều này minh họa cách toàn văn từ ViLegalExperts tham gia truy hồi bằng nhãn của VLSP. [Câu hỏi và nhãn chuẩn](../reports/runs/natural_graph_20261121/benchmark.json#L3098) · [Tệp toàn văn](ViLegalExperts/contexts/context_108279.json) · [Ánh xạ của bản chụp](../reports/runs/openrouter_20261119/snapshot/coverage.json)

### Tạo lại danh sách 400 câu và chạy phép thử

`prepare` chạy ngoại tuyến. Cần `data/vlsp/train.csv`, `data/vlsp/corpus.csv`, [`coverage.json` ngày 19/11](../reports/runs/openrouter_20261119/snapshot/coverage.json) và [`relational_candidates.json` đã khóa](../reports/runs/linux_20261118/review/relational_candidates.json) tại đường dẫn mặc định trong code. Tạo lại danh sách câu hỏi không cần chạy bước lọc toàn văn hoặc có Qdrant đang hoạt động. Lệnh `cmp` dưới đây kiểm tra nội dung khớp từng byte khi giữ đúng tệp và đường dẫn đầu vào.

```bash
natural="$run_dir/natural"
PYTHONPATH=src "$py" scripts/run_natural_graph_experiment.py prepare \
  --train data/vlsp/train.csv \
  --corpus data/vlsp/corpus.csv \
  --snapshot reports/runs/openrouter_20261119/snapshot \
  --output "$natural"
cmp "$natural/benchmark.json" reports/runs/natural_graph_20261121/benchmark.json
```

Nếu cần **một tệp chỉ gồm 400 câu và nhãn** để đọc hoặc phân tích, xuất mảng `held_out` từ benchmark đã lưu. Tệp xuất là bản trích để sử dụng riêng. Runner cần cấu trúc đầy đủ của `benchmark.json`.

```bash
python3 - "$run_dir/vlsp_natural_400.json" <<'PY'
import json
import sys
from pathlib import Path

source = Path("reports/runs/natural_graph_20261121/benchmark.json")
held_out = json.loads(source.read_text(encoding="utf-8"))["held_out"]
assert len(held_out) == 400
Path(sys.argv[1]).write_text(
    json.dumps(held_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
PY
```

Khi **lặp lại truy hồi**, cần thêm `snapshot.sqlite` của lần chạy 19/11, bộ sưu tập Qdrant **`legal_openrouter_20261119_v1`** và Ollama phục vụ **`bge-m3:latest`** tương ứng. Chạy `known_development` tạo `ranking.json` trước khi chấm `held_out`. Cả hai dùng cùng bản chụp và bộ sưu tập. Runner mã hóa câu hỏi bằng Ollama, đọc các cạnh đã lưu và dựng thêm liên kết từ toàn văn trong bản chụp. `legacy_reserved` là bước bổ sung nếu cần chấm tập dự trữ. [Khôi phục hiện vật và tái lập thực nghiệm](../docs/THESIS_AND_EXPERIMENT_GUIDE_VNE.md#L407)

```bash
PYTHONPATH=src "$py" scripts/run_natural_graph_experiment.py known_development \
  --output "$natural"
PYTHONPATH=src "$py" scripts/run_natural_graph_experiment.py held_out \
  --output "$natural"
```

## 6. Cách trình bày trong luận văn

Có thể mô tả quy trình như sau.

> Nghiên cứu sử dụng câu hỏi và nhãn liên quan ở cấp điều từ DRiLL tại VLSP 2025. Để lập chỉ mục, nghiên cứu lấy số hiệu từ toàn bộ corpus VLSP và đối chiếu chính xác với toàn văn trong CSV theo ngành và ViLegalExperts. Hai nguồn cung cấp 2.051 bản ghi cho 1.869 trong 2.157 số hiệu. Các bản ghi trùng số hiệu được giữ riêng để bảo toàn thông tin nguồn. Sau khi tách văn bản theo điều và chia đoạn, nghiên cứu chỉ chấp nhận ánh xạ về một mã điều VLSP khi nội dung đã chuẩn hóa khớp duy nhất trong cùng số hiệu. Các cấu hình truy hồi sử dụng cùng bản chụp và được chấm theo mã điều VLSP.

Khi mô tả tập 400 câu, ghi rõ đây là **tập kiểm tra của nghiên cứu lấy từ phần huấn luyện DRiLL và được giữ riêng trong bước hiệu chỉnh xếp hạng**. Điều kiện đủ ánh xạ giúp phép so sánh tập trung vào khả năng tìm điều đã có trong chỉ mục. Điều kiện này cũng làm mẫu nghiêng về phần corpus có thể ánh xạ. Việc ưu tiên câu nhiều điều và giới hạn mỗi số hiệu trong một câu khiến tỷ lệ câu nhiều điều của mẫu phụ thuộc vào quy tắc chọn. Tách theo số hiệu giảm trùng trực tiếp với tập hiệu chỉnh. Mức độ chồng lặp theo họ văn bản và lịch sử mô hình tiếp xúc với câu hỏi VLSP vẫn chưa được xác định. [Giao thức và giới hạn của tập 400 câu](../reports/natural_graph_20261121.md#benchmark-and-scoring)

Khi trình bày kết quả, ghi cùng lúc **đơn vị chấm, tập và chỉ số**. Tập 400 câu đo Recall@10 ở cấp điều. Tập 107 bài đo khả năng tìm điều dẫn chiếu khi tác vụ có neo rõ ràng. Kết quả macro‑F1 của Luna và Gemma đến từ **165 cặp điều** trong phép trích xuất quan hệ. Các phép thử đo trên tập văn bản cố định. Đánh giá hiệu lực pháp lý theo thời điểm hoặc độ đúng của câu trả lời cần dữ liệu và giao thức chấm tương ứng. [Hướng dẫn viết luận văn](../docs/THESIS_AND_EXPERIMENT_GUIDE_VNE.md) · [Đối chiếu mô hình](../reports/relation_model_comparison_20261121.md)
