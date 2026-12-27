# Nguồn dữ liệu và giao thức đánh giá Simple Legal GraphRAG

Project dùng **toàn văn từ `vbpl.vn` và ViLegalExperts** để dựng chỉ mục và đồ thị. **DRiLL tại VLSP 2025**, phát triển từ VLQA, cung cấp phạm vi số hiệu, câu hỏi và nhãn điều luật. Sau khi lọc, project giữ **2.051 bản ghi toàn văn** cho **1.869 số hiệu**. Snapshot thực nghiệm ngày 19/11/2026 có **55.898 điều, 91.405 chunk và 19.757 cạnh**. Hai tập câu hỏi VLSP trong project gồm **100 câu chẩn đoán** và **400 câu kiểm tra truy hồi**. [Đặc tả DRiLL](https://vlsp.org.vn/vlsp2025/eval/drill) · [Bài báo DRiLL](https://aclanthology.org/2025.vlsp-1.16/)

## 1. Nguồn dữ liệu

### 1.1. Toàn văn theo ngành từ VBPL.vn

VBPL.vn là cổng tra cứu Cơ sở dữ liệu quốc gia về pháp luật. Trong workspace, `crawl_vbpl/crawl_vbpl_new_Long/crawl_detail.py` đọc danh sách ID, hỗ trợ đầu vào Excel hoặc văn bản, rồi lấy hai tab `toan-van` và `thuoc-tinh` của trang chi tiết từng văn bản. CSV lưu `ID`, `Title`, `Toàn văn`, `Số hiệu`, `Ngành` và các trường như ngày ban hành, tình trạng hiệu lực, cơ quan ban hành. Dữ liệu gộp từ hai CSV theo phạm vi **trung ương** và **địa phương**. [Giới thiệu Cơ sở dữ liệu quốc gia về pháp luật](https://baochinhphu.vn/pho-thu-tuong-le-tien-chau-bam-nut-khai-truong-co-so-du-lieu-quoc-gia-ve-phap-luat-phien-ban-moi-102260423085301149.htm)

| Phạm vi | Dòng crawler xuất | Dòng sau làm sạch |
| --- | ---: | ---: |
| Trung ương | 45.388 | 41.117 |
| Địa phương | 112.577 | 103.989 |
| **Tổng** | **157.965** | **145.106** |

Chuỗi dữ liệu được kiểm tra từ các file còn trên máy. Hai file `*_crawl.csv` trong thư mục đầu ra của crawler trùng từng byte với `GraphRAG-Legal-VBPL/data/raw/`. Áp dụng quy tắc trong `scripts/clean_raw_csv.py` tái tạo đúng toàn bộ dòng trong `data/clean/`. Lần đối chiếu này ghi nhận **12.859 dòng thiếu tiêu đề hoặc toàn văn** bị loại. Toàn bộ **145.106 dòng** sau làm sạch khớp với các dòng trong **1.053 CSV theo `Ngành`**, kể cả số lần mỗi dòng xuất hiện. Cả 1.053 file trùng từng byte với thư mục đầu vào `data_for_legal_rag/data_departments/departments/`. `Ngành` là trường dùng để gom file. `ID` nhận diện bản ghi, còn `Số hiệu` là trường dùng để lọc theo VLSP.

Các hiện vật còn lưu xác định được nguồn và nội dung lần xuất. Thời điểm crawl chính xác và cách tạo hai danh sách ID đầu vào chưa được xác minh.

### 1.2. VLSP DRiLL 2025 và VLQA

Vuong và cộng sự mô tả DRiLL 2025 là bài thi truy hồi điều luật tiếng Việt xây từ **VLQA**, bộ dữ liệu lấy các câu hỏi của người dân trên nền tảng tư vấn pháp luật và rà soát căn cứ ở cấp điều. Bài báo DRiLL ghi ba tập chính thức gồm **2.190 câu huấn luyện, 312 câu kiểm tra công khai và 627 câu kiểm tra riêng**. Ban tổ chức công bố quy cách dữ liệu và hướng dẫn đăng ký qua trang VLSP và Codabench. [Bài báo DRiLL, mục 2](https://aclanthology.org/2025.vlsp-1.16.pdf#page=2) · [Bài báo VLQA](https://arxiv.org/abs/2507.19995) · [Codabench](https://www.codabench.org/competitions/9722/)

Trong project, `corpus.csv` có **2.157 dòng, 2.157 số hiệu phân biệt và 59.636 mã điều `aid`**. `train.csv` có **2.190 câu**. Tên cột `relevant_laws` trong file câu hỏi chỉ danh sách **mã điều `aid`**. `corpus.csv`, `train.csv` và `eval.csv` trong repo khớp SHA-256 với các bản trong `data_for_legal_rag/VLSP_legal_data/`. Quy cách dữ liệu, số dòng train và mẫu mở đầu của corpus khớp tài liệu DRiLL. Chưa xác định được file tải ban đầu và công đoạn xuất sang CSV. Con số **2.162 văn bản** trong bài VLQA mô tả corpus của bài báo đó. **2.157** là số dòng và số hiệu kiểm đếm trong file CSV project dùng. [Quy cách dữ liệu của ban tổ chức](https://vlsp.org.vn/vlsp2025/eval/drill) · [Bài báo VLQA, mục 3.1.1](https://arxiv.org/pdf/2507.19995#page=5) · [Kiểm kê đầu vào VLSP](../data/README.md#vlsp-inputs)

Project lấy **100 câu chẩn đoán và 400 câu kiểm tra nội bộ** từ tập train DRiLL. Hai tập test chính thức của cuộc thi có quy mô và giao thức riêng. Các điểm trong báo cáo này thuộc thí nghiệm của Simple Legal GraphRAG. [Giao thức và các tập DRiLL](https://aclanthology.org/2025.vlsp-1.16.pdf#page=2)

### 1.3. ViLegalExpert và kho ViLegalExperts

Nguyen và cộng sự giới thiệu ViLegalExpert năm 2026, một benchmark tư vấn pháp luật tiếng Việt có câu hỏi thực tế, câu trả lời và căn cứ được rà soát, phục vụ truy hồi và hỏi đáp. Kho dữ liệu phát hành dưới tên **`DatNguyenAIML/ViLegalExperts`** trên Hugging Face. Bản clone cục bộ và API của kho cùng ghi revision `0bb255d8016b3bb8829d5b4b55e8719fd847e034`. [Bài báo ViLegalExpert](https://arxiv.org/abs/2609.39189) · [Kho dữ liệu ViLegalExperts](https://huggingface.co/datasets/DatNguyenAIML/ViLegalExperts) · [API kho dữ liệu](https://huggingface.co/api/datasets/DatNguyenAIML/ViLegalExperts)

Bản đầu vào cục bộ có **9.996 JSON context** và **12 JSON metadata**, gồm tám file trong hai nhóm QA và IR của kho, cùng bốn file bổ sung cục bộ trong `data_to_prepare/`. Project đọc `passage` làm toàn văn và dùng metadata QA/IR để nối số hiệu với tên file hoặc URL. Các câu hỏi và nhãn chấm truy hồi tự nhiên của project lấy từ VLSP.

Tất cả **9.996 context** trong bản clone cục bộ, gồm cả **82 context được giữ**, có trường `link` trỏ tới `thuvienphapluat.vn`. Cả 82 file được giữ trùng từng byte với bản clone. Đây là URL được ghi trong các bản context. Bài báo mô tả quy trình thu thập corpus của nhóm tác giả ở mức tổng quát. [Bài báo ViLegalExpert, mục 3.1](https://arxiv.org/pdf/2609.39189#page=4) · [Ví dụ URL trong context được giữ](https://thuvienphapluat.vn/van-ban/Linh-vuc-khac/Quyet-dinh-569-QD-TTg-2022-Chien-luoc-phat-trien-khoa-hoc-cong-nghe-va-doi-moi-sang-tao-512896.aspx)

## 2. Lọc toàn văn theo số hiệu

1. `data/build.py` lấy toàn bộ **2.157 `law_id`** từ `data/vlsp/corpus.csv`.
2. Với CSV theo ngành, chương trình so toàn bộ giá trị cột `Số hiệu` với danh sách đó. Với ViLegalExperts, chương trình dùng số hiệu từ metadata đã nối theo tên file hoặc URL. Nó cũng kiểm tra dòng số hiệu ở phần mở đầu của `passage`.
3. Quy tắc so khớp phân biệt hoa thường, dấu và khoảng trắng bên trong số hiệu. Nếu cả hai nguồn có bản ghi khớp, cả hai được giữ với ID nguồn riêng. Đối chiếu lại toàn bộ CSV theo ngành bằng quy tắc này thu được đúng **1.969 dòng** đang lưu trong repo.

| Nguồn toàn văn | Bản ghi giữ lại | Số hiệu phân biệt |
| --- | ---: | ---: |
| CSV theo ngành | 1.969 dòng trong 74 CSV | 1.857 |
| ViLegalExperts | 82 file JSON | 80 |
| **Hợp hai nguồn** | **2.051 bản ghi** | **1.869** |

Có **68 số hiệu** xuất hiện ở cả hai nguồn. ViLegalExperts bổ sung **12 số hiệu** chưa có toàn văn từ CSV theo ngành. Trong **288 số hiệu** thiếu toàn văn, **220** có metadata và **68** chưa tìm thấy qua bộ lọc. Độ phủ toàn văn là **86,65%** trên danh sách 2.157 số hiệu. [Thống kê lần lọc](../data/summary.json) · [Kiểm kê độ phủ](../data/README.md#matching-rule)

`summary.json` lưu số tổng hợp và kết quả kiểm tra đầu ra. `coverage.csv` lưu độ phủ từng số hiệu. `matches.jsonl` ghi mỗi dòng CSV hoặc cặp context–số hiệu đã khớp, đường dẫn đầu ra và checksum. Với ViLegalExperts, `evidence` ghi metadata hoặc dòng tiêu đề đã cung cấp số hiệu. `issues.jsonl` lưu các trường hợp như metadata nhắc tới context thiếu tại máy hoặc số hiệu metadata lệch với tiêu đề. [Danh mục đầu ra](../data/README.md#tệp-sinh-ra-và-cách-đọc-độ-phủ)

## 3. Dựng chỉ mục và đồ thị

1. **Phân tích toàn văn.** Bộ nạp giữ ID của bản ghi gốc. Parser nhận diện cấu trúc điều và chia từng điều thành chunk với cấu hình **1.800 ký tự** và độ chồng lấp đến **250 ký tự** trong snapshot này. Bộ chia điều chỉnh điểm cắt theo ranh giới văn bản. SQLite lưu văn bản, điều, chunk và quan hệ. Qdrant lập chỉ mục chunk bằng embedding dense **BGE-M3** và vector sparse **BM25**.
2. **Nối nhãn VLSP.** `repair_coverage.py` chuẩn hóa Unicode, dấu ngoặc và khoảng trắng. Trong cùng số hiệu, chương trình yêu cầu nội dung điều VLSP đã chuẩn hóa dài ít nhất 30 ký tự và xuất hiện trong đúng một điều nguồn. Ánh xạ nhiều `aid` về cùng một điều nội bộ cũng bị loại. Kết quả có **36.107/59.636 `aid`** được ánh xạ, tương đương **60,55%**. Các bản cùng số hiệu có thể sinh nhiều ứng viên cho một `aid`, kể cả khi nội dung điều trùng nhau.
3. **Trích xuất cạnh theo quy tắc.** `explicit_article_relations()` đọc dẫn chiếu có số điều và số hiệu, hoặc cụm tự dẫn chiếu như “Điều … của Nghị định này”. Khi xác định được điều đích duy nhất trong snapshot, chương trình tạo cạnh có hướng `CITES` kèm đoạn chứng cứ. Bước này tạo **19.674 cạnh**.
4. **Làm giàu cạnh bằng LLM.** Lần chạy ngày 19/11 lấy **1.000 điều nguồn** theo hash ID và phân loại **1.000 cặp ứng viên** lấy từ dẫn chiếu hoặc tìm kiếm tương đồng BGE-M3/BM25. Bộ chọn cặp đọc dữ liệu nguồn. GPT-6-Luna qua OpenRouter đề xuất loại, chiều và trích đoạn hai đầu. Code kiểm tra trích đoạn, định danh và phạm vi dẫn chiếu trước khi gọi xác minh lần hai. **285 lượt quan hệ** qua các bước kiểm tra. Sau khi gộp cạnh trùng, SQLite lưu **19.757 cạnh**. [Mã dựng snapshot](../scripts/repair_coverage.py#L73) · [Mã trích xuất dẫn chiếu](../src/legal_graphrag/semantic.py#L373) · [Báo cáo xây graph](openrouter_experiment_20261119.md#rebuilt-relations)

| Loại cạnh trong snapshot ngày 19/11 | Số cạnh |
| --- | ---: |
| `CITES` | 19.678 |
| `SPECIFIES` | 69 |
| `SETS_CONDITION_FOR` | 7 |
| `REPEALS` | 2 |
| `PENALTY_FOR` | 1 |
| **Tổng** | **19.757** |

Runner dùng cho **400 câu tự nhiên** còn nối các điều lân cận cùng văn bản và phân giải thêm dẫn chiếu liên văn bản ngay khi nạp snapshot. Lần chạy tìm thấy **1.145 đoạn dẫn chiếu** qua bước bổ sung, trong đó có các cặp điều đã nối trước đó. Số đoạn này được báo riêng với số cạnh lưu trong SQLite. [Giao thức truy hồi tự nhiên](natural_graph_20261121.md#benchmark-and-scoring)

## 4. Dữ liệu đánh giá và cách chấm

| Phép đánh giá | Quy mô | Cách tạo và chấm |
| --- | ---: | --- |
| Chẩn đoán truy hồi | **100 câu** | `eval.csv` lấy từ train DRiLL, cân bằng 50 câu có một chunk chuẩn và 50 câu có nhiều chunk chuẩn theo chỉ mục cũ. Project hiện chấm theo `relevant_aids`. Snapshot có đủ ánh xạ ở **59/100 câu**. |
| Kiểm tra truy hồi tự nhiên | **400 câu** | `natural_test_400.csv` trùng danh sách `held_out` trong `benchmark.json` của lần chạy 21/11. Chọn từ train DRiLL, yêu cầu mọi `aid` chuẩn đều đã ánh xạ. Bỏ câu trùng, loại số hiệu chuẩn đã dùng ở các tập trước và ưu tiên câu có nhiều điều chuẩn. Có **343 câu một điều**, **57 câu nhiều điều**. Hiệu chỉnh xếp hạng trên **130 câu phát triển** gồm 100 câu chẩn đoán và 30 câu phát triển cũ. |
| Theo dẫn chiếu liên văn bản | **107 bài kiểm tra** | Rút từ dẫn chiếu tường minh trong toàn văn. Mỗi bài có hai điều chuẩn gồm điều nguồn và điều được dẫn. Một tập **25 bài phát triển** dùng riêng. |
| Trích xuất quan hệ | **165 cặp kiểm tra** | Gồm 55 cặp dương và 110 đối chứng đảo chiều hoặc thay sai điều đích. So Gemma 4 với GPT-6-Luna bằng F1 theo loại, kiểm tra cả hướng và đoạn trích. Có **24 cặp phát triển**. |

Các phân tích bổ sung dùng **30 câu dự trữ cũ** và **29 bài truy hồi có sẵn điều nguồn**, trích từ các cặp quan hệ ngoài `CITES`. Hai kết quả này có giao thức riêng và được báo riêng theo tập. [Kết quả tập dự trữ](natural_graph_20261121.md#results) · [Truy hồi có sẵn điều nguồn](relation_model_comparison_20261121.md#kết-quả-truy-hồi)

**Chấm truy hồi.** Các cấu hình dùng cùng chỉ mục và kết quả Hybrid ban đầu. GraphRAG mở rộng từ các điều ứng viên rồi xếp hạng lại. Bộ chấm gộp chunk theo điều nội bộ, đổi sang `aid` và so tối đa 10 điều với nhãn chuẩn. **Recall@10** là số điều chuẩn tìm thấy chia cho số điều chuẩn của từng câu, rồi lấy trung bình giữa các câu. **Đủ căn cứ @10** yêu cầu tìm đủ mọi điều chuẩn. Ví dụ, tìm được một trong hai điều chuẩn cho Recall@10 bằng 50% ở câu đó. Trên 100 câu chẩn đoán, điều thiếu dữ liệu hoặc thiếu ánh xạ vẫn nằm trong mẫu số. [Mã chấm theo điều](../src/legal_graphrag/evaluation.py#L23)

**Kết quả trên 400 câu.** Recall@10 là **89,96%** với Hybrid mặc định, **91,27%** với Hybrid đã hiệu chỉnh và **92,46%** với GraphRAG. Chênh lệch GraphRAG so với Hybrid đã hiệu chỉnh là **+1,19 điểm phần trăm**, với khoảng tin cậy bootstrap 95% **[−0,19 đến +2,56]**. Đây là kết quả trên các câu đã đủ ánh xạ. Tập này được giữ riêng cho bước chấm sau hiệu chỉnh xếp hạng, còn mức độ mô hình đã tiếp xúc với train DRiLL trước đó chưa xác định. [Bảng kết quả](natural_graph_20261121.md#results)

**Kết quả trên 107 bài dẫn chiếu.** GraphRAG tìm đủ hai điều ở **105/107** bài. Hybrid được cấp cùng cụm dẫn chiếu và lọc theo số hiệu đích đạt **83/107**. Tra cứu trực tiếp bằng khóa số hiệu và số điều đạt **107/107**. Nhãn của phép thử được tạo từ dẫn chiếu và kiểm với định danh trong snapshot. [Bảng kết quả](reference_follow_20261121.md#held-out-results)

**Chấm câu trả lời.** Lần chạy OpenRouter còn chấm câu trả lời trên 100 câu chẩn đoán và 30 câu phát triển bằng nội dung điều chuẩn, các đoạn truy hồi và câu trả lời sinh ra. Chỉ số gồm độ đúng và mức hỗ trợ của trích dẫn. GPT-6-Luna thực hiện cả bước sinh và bước chấm, nên kết quả là đánh giá tự động. [Giao thức chấm câu trả lời](openrouter_experiment_20261119.md#answer-quality-all-100-diagnostic-questions)

## 5. Tệp dùng để kiểm tra lại

| Cần kiểm tra | Tệp trong workspace |
| --- | --- |
| Cách crawler lấy văn bản và thuộc tính | `crawl_vbpl/crawl_vbpl_new_Long/crawl_detail.py` |
| Làm sạch và gom CSV theo ngành | `GraphRAG-Legal-VBPL/scripts/clean_raw_csv.py`, `scripts/group_departments.py` trong cùng repo |
| Quy tắc lọc, số lượng và dấu vết khớp | `simple_legal_graphrag/data/build.py`, `data/README.md`, `data/summary.json`, `data/coverage.csv`, `data/matches.jsonl` |
| CSV chẩn đoán được tạo ra sao | `data_for_legal_rag/VLSP_legal_data/evaluate_retrieval.py` |
| Điều, chunk, ánh xạ và cạnh trong snapshot | `scripts/repair_coverage.py`, `scripts/build_openrouter_graph.py`, `reports/runs/openrouter_20261119/graph_build.json` và thư mục `snapshot/` |
| Cách tạo tập và kết quả từng phép đánh giá | `reports/natural_graph_20261121.md`, `reports/reference_follow_20261121.md`, `reports/relation_model_comparison_20261121.md` |

Các đường dẫn ở trên tính từ `~/Projects/` nếu có tên repo ở đầu và tính từ `simple_legal_graphrag/` nếu bắt đầu bằng `data/`, `scripts/` hoặc `reports/`. Tệp dữ liệu và snapshot trong `data/` và `reports/runs/` được lưu cục bộ theo quy tắc Git của project.
