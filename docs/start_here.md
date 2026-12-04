# Cách bắt đầu đọc repo GraphRAG pháp luật

Mình sẽ học repo này bằng **hai câu hỏi thật**. Câu `4852` giúp lần từ dữ liệu VLSP đến kết quả BM25, dense và hybrid. Câu `08d732f5cfe2578681e4` giúp thấy một cạnh dẫn chiếu thay đổi kết quả thế nào. Mình đã chạy cả hai trên máy hiện tại. Sau khi theo được hai câu này, bạn sẽ có chỗ để gắn từng file, từng cấu hình và từng thí nghiệm vào cùng một bức tranh.

## 1. Hiểu bài toán và dữ liệu trước

Bài toán chính của repo là **cho một câu hỏi tiếng Việt, tìm đủ các điều luật làm căn cứ**. Câu `4852` hỏi về xử phạt khi sử dụng bao bì đựng chất thải nguy hại không đáp ứng yêu cầu kỹ thuật. Bộ chấm có hai điều chuẩn cho câu này. Ở snapshot đang dùng, `aid=18207` ánh xạ sang `159513:article:6`, còn `aid=18230` ánh xạ sang `159513:article:29`. Tìm được một trong hai thì Recall@10 của câu đó là 50%. Sau truy hồi, một công đoạn riêng mới dùng các đoạn tìm được để sinh câu trả lời có trích nguồn. [Đề bài DRiLL của VLSP](https://aclanthology.org/2025.vlsp-1.16/) · [Câu hỏi và nhãn chuẩn](/home/minhnhat/Projects/simple_legal_graphrag/data/vlsp/eval.csv:2) · [Ánh xạ của snapshot](/home/minhnhat/Projects/simple_legal_graphrag/reports/runs/openrouter_20261119/snapshot/coverage.json) · [Code chấm điểm](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/evaluation.py:23)

| Thứ cần phân biệt | Nó trả lời câu hỏi gì? | Đọc ở đâu |
| --- | --- | --- |
| **Văn bản** | Đoạn này thuộc văn bản nào, số hiệu và cơ quan ban hành là gì? `document_id` nhận diện bản ghi nguồn. Cùng một số hiệu có thể xuất hiện ở nhiều bản ghi. | [Dữ liệu nguồn và quy tắc lọc](/home/minhnhat/Projects/simple_legal_graphrag/data/README.md:29) |
| **Điều** | Đây là điều nào trong văn bản? `article_id` là ID nội bộ, ví dụ `159513:article:29`. Đồ thị cấp điều dùng ID này. | [Định danh và cấu trúc điều](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/structure.py:26) |
| **Chunk** | Đoạn chữ nào được mã hóa và trả về làm bằng chứng? Một điều dài có thể có nhiều chunk. | [Hàm chia đoạn](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/chunking.py:83) |
| **Gold `aid`** | Bộ VLSP chấm điều nào là đúng? `corpus.csv` có nội dung và ID gốc, `eval.csv` có câu hỏi và `relevant_aids`, `train.csv` là nguồn chọn câu cho một số thí nghiệm sau. | [Kiểm kê dữ liệu VLSP](/home/minhnhat/Projects/simple_legal_graphrag/data/README.md:8) |

Hai bộ dữ liệu gặp nhau ở **ánh xạ ID**. Hệ thống lập chỉ mục văn bản đã lọc từ `data/departments/` và `data/ViLegalExperts/`. Bộ chấm dùng ID điều gốc của VLSP. Muốn biết hệ thống tìm đúng chưa, phải nối được **chunk → điều nội bộ → `aid` của VLSP**. Đây là phần nên đọc kỹ ngay từ đầu. Trong pilot, 36 trên 43 lượt điều chuẩn bị hụt là những điều chưa có trong chỉ mục. [Bộ đọc dữ liệu](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/csv_loader.py:103) · [Script đối chiếu ánh xạ](/home/minhnhat/Projects/simple_legal_graphrag/scripts/repair_coverage.py:73) · [Phân tích lỗi pilot](/home/minhnhat/Projects/simple_legal_graphrag/reports/failure_analysis_20261107.md:30)

## 2. Từ tra cứu truyền thống đến hybrid và graph

| Cách tìm | Tín hiệu dùng để tìm | Khi đọc kết quả, hãy để ý |
| --- | --- | --- |
| **Tra theo khóa hoặc metadata** | Số hiệu, số điều, cơ quan ban hành hoặc các trường đã biết. | Khi định danh đủ và duy nhất, có thể đi thẳng tới điều đích. |
| **BM25** | Từ trong câu hỏi xuất hiện trong văn bản, có xét độ hiếm của từ và độ dài văn bản. | Hữu ích với cụm pháp lý đặc thù. Một đoạn nhắc lại số điều cũng có thể lên cao. |
| **Dense** | BGE-M3 mã hóa câu hỏi và chunk thành vector để so độ tương đồng. | Có thể tìm được cách diễn đạt khác, nhưng các điều cùng chủ đề dễ đứng gần nhau. |
| **Hybrid** | Qdrant lấy một danh sách BM25 và một danh sách dense, rồi hợp nhất theo thứ hạng bằng RRF. | Một chunk đứng cao ở cả hai danh sách được hưởng tín hiệu từ cả hai. |
| **Hybrid + graph** | Lấy một số điều từ hybrid làm điểm xuất phát, rồi theo cạnh để đề xuất điều liên quan. | Kiểm tra xem graph đưa **điều mới** vào tập ứng viên hay giúp một điều **đã có** lên top 10. |

BM25, dense và reranking đã được dùng trong các hệ thống dự thi DRiLL 2025. Một hệ thống của FPT.AI dùng BM25 + BGE-M3, sau đó dùng cross-encoder để xếp hạng lại. Trong lịch sử **riêng của repo**, prototype tháng 9 dùng dense và graph cấp văn bản. Tháng 10 mới có baseline Qdrant độc lập để chạy BM25, dense và hybrid. Vì vậy, khi thấy tên lớp `HybridRetriever`, hãy xem đang gọi `retrieve()` hay `retrieve_articles()`. Hai hàm đi qua hai luồng khác nhau. [Bài báo hệ thống FPT.AI](https://aclanthology.org/2025.vlsp-1.20/) · [Bài báo RRF](https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf) · [Lịch sử repo](/home/minhnhat/Projects/simple_legal_graphrag/docs/RESEARCH_EXPERIMENT_JOURNEY.md:19) · [Hai luồng truy hồi trong code](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/retrieval.py:27)

```mermaid
flowchart TD
    A["CSV và JSON văn bản"] --> B["csv_loader → chunking → structure"]
    B --> C["Qdrant: chunk, dense, BM25"]
    B --> D["Neo4j: cấu trúc điều và liên kết"]
    E["Câu hỏi"] --> F["Qdrant: hợp nhất BM25 và dense bằng RRF"]
    C --> F
    F --> G["Gộp chunk theo article_id"]
    G --> H["Chọn và xếp hạng bằng chứng"]
    G --> I["Mở rộng từ các điều hạt giống"]
    D --> I
    I --> J["Xác nhận chunk và trích đoạn trong Qdrant"]
    J --> H
    H --> K["Chấm top-K bằng gold aid"]
    H --> L["Sinh câu trả lời có nguồn"]
```

Khi đọc graph, tách **lúc xây cạnh** và **lúc dùng cạnh**. Lúc xây, `extraction.py` tìm cụm tham chiếu, `semantic.py` phân giải dẫn chiếu rõ ràng và xác thực đề xuất quan hệ từ mô hình. Một cạnh có hướng, loại quan hệ, ID chunk và trích đoạn làm bằng chứng. Lúc truy vấn trong ứng dụng, `expand_articles()` giới hạn độ sâu và số ứng viên. `retrieve_articles()` kiểm tra lại chunk và trích đoạn qua Qdrant trước khi dùng đường đi để xếp hạng. `M0` là hybrid cấp điều, `M1` thêm cấu trúc, `M2` thêm quan hệ tường minh, `M3` thêm quan hệ ngữ nghĩa và `M4` kết hợp. [Trích dẫn chiếu](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/extraction.py:79) · [Xây cạnh cấp điều](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/semantic.py:373) · [Cấu hình M0–M4](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/ontology.py:28) · [Duyệt graph](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/graph_store.py:677)

## 3. Graph tốt hơn hybrid ở đâu?

**Ca dễ thấy nhất là dẫn chiếu liên văn bản.** Trong câu `08d732f5cfe2578681e4`, điều nguồn là Điều 8 của `19/2016/TT-BXD`. Đoạn nguồn dẫn tới điểm a khoản 1 Điều 18 của `99/2015/NĐ-CP`. Khi mình chạy lại ca này, hybrid thường và hybrid có lọc đúng số hiệu đều thiếu Điều 18 trong top 10. Theo cạnh graph đưa Điều 18 lên **hạng 3**. Tra đúng khóa đưa điều này lên **hạng 2**. Mở `ReferenceRetriever.retrieve()` và lần theo `anchor`, `scoped`, `matching`, `route`, `exact_target` để thấy từng kết quả được tạo ra. [Câu hỏi và đoạn dẫn chiếu](/home/minhnhat/Projects/simple_legal_graphrag/reports/runs/reference_follow_20261121/benchmark.json) · [Kết quả từng nhánh](/home/minhnhat/Projects/simple_legal_graphrag/reports/runs/reference_follow_20261121/held_out/08d732f5cfe2578681e4.json) · [Hàm truy hồi](/home/minhnhat/Projects/simple_legal_graphrag/scripts/run_reference_experiment.py:249)

| Thí nghiệm | Kết quả cần nhớ | Câu hỏi khi đọc |
| --- | --- | --- |
| **Pilot 07/11, 100 câu** | Cả M0–M4 cùng Recall@10 **63,83%**. | Điều chuẩn có trong chỉ mục, có vào tập ứng viên, rồi có lọt top 10 không? [Báo cáo pilot](/home/minhnhat/Projects/simple_legal_graphrag/reports/semantic_graphrag_20261107.md:31) |
| **Chẩn đoán 19/11, 100 câu** | Hybrid đạt **52,00%** trên toàn tập và **86,44%** trên 59 câu đủ ánh xạ. Hybrid và graph dùng cùng công thức chấm `shared` đều đạt **50,50%** trên toàn tập. | Khi giữ cố định cách xếp hạng, các cạnh bổ sung có đưa được điều đúng tới ứng viên không? [Báo cáo OpenRouter](/home/minhnhat/Projects/simple_legal_graphrag/reports/openrouter_experiment_20261119.md:39) |
| **107 bài dẫn chiếu held-out** | Đủ cả hai điều ở **42/107** với hybrid mặc định, **83/107** với hybrid được cung cấp cụm dẫn chiếu và lọc số hiệu, **105/107** với graph và **107/107** với tra khóa. | Phép thử đo khả năng theo dẫn chiếu có định danh rõ. Nhánh đảo đích cạnh giúp kiểm tra giá trị của việc nối đúng. [Báo cáo dẫn chiếu](/home/minhnhat/Projects/simple_legal_graphrag/reports/reference_follow_20261121.md:26) |
| **400 câu VLSP tự nhiên held-out, đủ ánh xạ** | Recall@10 **89,96%** với hybrid mặc định, **91,27%** với hybrid đã hiệu chỉnh và **92,46%** với graph. Chênh graph so với hybrid đã hiệu chỉnh là **+1,19 điểm**, với khoảng tin cậy 95% **[−0,19 đến +2,56]**. | Trong 19 lượt tìm thêm điều đúng so với hybrid mặc định, **2** đến từ ngoài tập ứng viên ban đầu, **17** đến từ xếp hạng lại. [Báo cáo câu hỏi tự nhiên](/home/minhnhat/Projects/simple_legal_graphrag/reports/natural_graph_20261121.md:15) |

Một điểm quan trọng khi lần code là **hai kết quả ngày 21/11 đến từ runner riêng đọc snapshot SQLite và dùng Qdrant**. Runner dẫn chiếu theo cạnh đi ra từ điều nguồn. Runner câu hỏi tự nhiên mở rộng từ 20 điều hybrid đầu tiên và có hàm xếp hạng riêng. Muốn tái hiện các số trên, đọc hai runner đó. Muốn hiểu API đang làm gì, đi từ `service.py` sang `retrieve_articles()` và `graph_store.py`. Chất lượng trích xuất cạnh, Recall@10 cấp điều và độ đúng của câu trả lời lần lượt có bộ đo riêng. [Runner dẫn chiếu](/home/minhnhat/Projects/simple_legal_graphrag/scripts/run_reference_experiment.py:232) · [Runner câu hỏi tự nhiên](/home/minhnhat/Projects/simple_legal_graphrag/scripts/run_natural_graph_experiment.py:175) · [So sánh mô hình trích xuất cạnh](/home/minhnhat/Projects/simple_legal_graphrag/reports/relation_model_comparison_20261121.md:15) · [Đánh giá câu trả lời](/home/minhnhat/Projects/simple_legal_graphrag/scripts/run_answer_experiment.py:92)

## 4. Thứ tự đọc code và làm bài thực hành

| Buổi | Đọc theo thứ tự | Tự kiểm tra bằng một việc cụ thể |
| --- | --- | --- |
| **1. Python và dữ liệu** | [Môi trường](/home/minhnhat/Projects/simple_legal_graphrag/README.md:222) → [config.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/config.py:38) → [models.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/models.py:9) → [csv_loader.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/csv_loader.py:61) → [test_chunking.py](/home/minhnhat/Projects/simple_legal_graphrag/tests/test_chunking.py:30) | Xem một `LegalDocument` biến thành các chunk nào, rồi dùng `map_chunks()` tìm `article_id` của từng chunk. |
| **2. Ingest và tìm kiếm** | [ingest.py](/home/minhnhat/Projects/simple_legal_graphrag/ingest.py:26) → [qdrant.py](/home/minhnhat/Projects/simple_legal_graphrag/qdrant.py:28) → [QdrantStore.hybrid_query()](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/qdrant_store.py:377) → [pipeline.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/pipeline.py:74) | Chạy cùng câu `4852` ở ba chế độ. Ghi cả `chunk_id` lẫn `article_id`, rồi đếm số **điều khác nhau** trong kết quả. |
| **3. Xây graph** | [structure.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/structure.py:37) → [extraction.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/extraction.py:79) → [semantic.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/semantic.py:171) → [graph_store.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/graph_store.py:572) | Trỏ được từ một cạnh `CITES` tới điều nguồn, điều đích và đoạn chữ chứng minh cạnh. Sau đó đọc [test xác thực quan hệ](/home/minhnhat/Projects/simple_legal_graphrag/tests/test_extraction.py:160) để xem điều kiện một cạnh bị loại. |
| **4. Theo một request** | [cli.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/cli.py:80) hoặc [api.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/api.py:72) → [retrieval.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/retrieval.py:149) → [service.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/service.py:56) | Đặt breakpoint ở `hybrid_query()`, `expand_articles()` và `last_trace`. Giải thích một điều đến từ đâu, điểm của nó thay đổi thế nào và chunk nào cuối cùng thành `[S1]`. |
| **5. Đọc thí nghiệm** | [evaluation.py](/home/minhnhat/Projects/simple_legal_graphrag/src/legal_graphrag/evaluation.py:23) → [phân tích thất bại](/home/minhnhat/Projects/simple_legal_graphrag/reports/failure_analysis_20261107.md) → [hành trình thực nghiệm](/home/minhnhat/Projects/simple_legal_graphrag/docs/RESEARCH_EXPERIMENT_JOURNEY.md) | Lấy một câu và tự tính Recall@10. Với mỗi điều hụt, xác định bước đầu tiên làm mất nó: nguồn, lập chỉ mục hoặc ánh xạ, tạo ứng viên, hay xếp hạng. |

### Bắt đầu ngay trên máy này

Môi trường `.venv-linux` đang dùng được. Python chạy code, Qdrant giữ chunk và vector, Neo4j giữ cấu trúc và cạnh, Ollama chạy mô hình embedding và mô hình chat cục bộ. `requirements.txt` cài thư viện, `pyproject.toml` khai báo lệnh `legal-graphrag`, còn `.env.example` cho biết các biến kết nối. Dữ liệu và kết quả chạy trong `reports/runs/` được Git bỏ qua, nên khi chuyển máy cần mang theo chúng. [requirements.txt](/home/minhnhat/Projects/simple_legal_graphrag/requirements.txt) · [pyproject.toml](/home/minhnhat/Projects/simple_legal_graphrag/pyproject.toml) · [docker-compose.yml](/home/minhnhat/Projects/simple_legal_graphrag/docker-compose.yml) · [.env.example](/home/minhnhat/Projects/simple_legal_graphrag/.env.example) · [Kiểm kê dữ liệu](/home/minhnhat/Projects/simple_legal_graphrag/data/README.md)

Chạy từ thư mục gốc của repo. Lệnh đầu chạy được độc lập với các dịch vụ. Vòng lặp sau dùng collection thí nghiệm đã có.

```bash
PYTHONPATH=src .venv-linux/bin/python -m unittest discover -s tests -p 'test_chunking.py'

q='Sử dụng bao bì đựng chất thải nguy hại không đáp ứng yêu cầu kỹ thuật có bị xử phạt không?'
for mode in bm25 dense hybrid; do
  OLLAMA_EMBED_MODEL=bge-m3:latest .venv-linux/bin/python qdrant.py \
    --collection legal_openrouter_20261119_v1 --mode "$mode" --query "$q" --limit 10
done
```

Khi mình chạy câu `4852`, **ba chunk đầu của hybrid đều thuộc Điều 29**. Đây là ví dụ cụ thể để hỏi vì sao repo phải gộp chunk theo điều trước khi chấm. Bài đầu tiên mình chọn cho bạn là mở đúng câu này, ghi hai `aid` chuẩn, nối chúng với `article_id`, rồi đánh dấu điều nào xuất hiện trong từng danh sách. Sau đó mở trace của câu dẫn chiếu để thấy graph thay đổi danh sách ở đúng bước nào.

Mình đã kiểm tra bộ test của repo với **68 test đạt và 2 test Neo4j cần cấu hình riêng được bỏ qua**. Các số tổng hợp trong bảng lấy từ báo cáo đã lưu. Phần chạy trực tiếp trong phiên này gồm hai câu minh họa trên.