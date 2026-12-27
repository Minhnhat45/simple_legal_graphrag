# Dữ liệu, Hybrid và GraphRAG trong Simple Legal GraphRAG

Kho dùng trong thí nghiệm chính có **2.051 bản ghi toàn văn, 55.898 điều và 91.405 chunk**. Trên 400 câu tự nhiên đã đủ ánh xạ, lần chạy ngày 21/11/2026 ghi **92,46% Recall@10 với Graph**, **91,27% với Hybrid có rerank** và **89,96% với Hybrid mặc định**. Phần chênh quan sát được tập trung ở câu có nhiều điều chuẩn cùng số hiệu. Lần kiểm tra bổ sung ngày 27/12 trên chính 400 câu này cho thấy nới Hybrid lên 240 chunk tăng độ phủ ứng viên, còn tăng Graph từ một lên ba hop giữ nguyên Recall@10 trong cấu hình đã thử. [Kiểm kê dữ liệu](../data/README.md) · [Báo cáo 400 câu](../reports/natural_graph_20261121.md) · [Kết quả kiểm tra bổ sung](../reports/runs/diagnostics_20261227/summary.json)

## 1. Vì sao ingest khoảng 2.000 bản ghi?

**VLSP DRiLL 2025 xác định phạm vi và nhãn chấm.** File `corpus.csv` của project có **2.157 số hiệu văn bản** và **59.636 mã điều `aid`**. Bộ lọc lấy toàn bộ 2.157 số hiệu, vì vậy chỉ mục có cả những văn bản ngoài nhóm điều chuẩn của các câu đem chấm. Trong file câu hỏi của VLSP, trường `relevant_laws` chứa mã **điều** `aid`. Khi bộ chấm gọi một điều là *gold*, đó là điều có `aid` nằm trong nhãn chuẩn của câu. [Đặc tả DRiLL](https://vlsp.org.vn/vlsp2025/eval/drill) · [Kho dữ liệu trong repo](../data/README.md#vlsp-inputs)

**VBPL và ViLegalExperts bổ sung toàn văn và thuộc tính cho phạm vi đó.** Với VBPL, project lấy dòng CSV có cột `Số hiệu` khớp toàn bộ giá trị với `law_id`. Với ViLegalExperts, project lấy `passage` của file JSON có số hiệu khớp qua metadata nối theo tên tệp hoặc URL, hoặc qua dòng số hiệu ở đầu toàn văn. Số hiệu phải khớp cả chữ hoa, dấu và khoảng trắng bên trong. Các bản ghi trùng số hiệu vẫn có ID nguồn riêng. Vì vậy một số hiệu có thể đóng góp nhiều bản ghi, chẳng hạn các bản do cơ quan khác nhau ban hành. [Mã lọc theo số hiệu](../data/build.py#L90) · [Dấu vết nguồn VBPL](../reports/data_provenance.md#11-toàn-văn-theo-ngành-từ-vbplvn) · [Bài báo ViLegalExpert](https://arxiv.org/abs/2609.39189)

CSV VBPL cung cấp cả tiêu đề, loại văn bản, ngành, lĩnh vực, cơ quan ban hành, người ký và các mốc hiệu lực. JSON ViLegalExperts cung cấp `name`, `passage` và số hiệu xác nhận qua manifest. Metadata đi kèm có thể bổ sung loại văn bản, ngày ban hành, ngày hiệu lực, tình trạng, nơi ban hành và người ký. Các trường thiếu như ngành hoặc ngày hết hiệu lực được để trống trong bộ nạp ViLegalExperts. [Trường dữ liệu từ VBPL](../src/legal_graphrag/csv_loader.py#L82) · [Trường dữ liệu từ ViLegalExperts](../src/legal_graphrag/csv_loader.py#L130)

| Nguồn | Phạm vi đã quét | Bản ghi toàn văn giữ lại | Số hiệu có toàn văn |
| --- | ---: | ---: | ---: |
| CSV theo ngành từ VBPL | 145.106 dòng trong 1.053 CSV | 1.969 | 1.857 |
| ViLegalExperts | 9.996 JSON toàn văn cùng metadata | 82 | 80 |
| Hợp hai nguồn | Phạm vi 2.157 số hiệu VLSP | **2.051** | **1.869** |

ViLegalExperts trùng với VBPL ở 68 số hiệu và bổ sung **12 số hiệu** có toàn văn. Tổng độ phủ là **1.869/2.157 (86,65%)**. Trong 288 số hiệu thiếu toàn văn, 220 có metadata và 68 chưa tìm thấy bằng bộ lọc. Sau khi tách 2.051 bản ghi, snapshot ngày 19/11 lập chỉ mục 91.405 chunk thuộc 55.898 điều nội bộ. **36.107/59.636 `aid` VLSP (60,55%)** khớp duy nhất với một điều nội bộ theo quy tắc so nội dung. Các mức đếm này đo những thứ khác nhau. Một số hiệu có toàn văn vẫn có thể thiếu ánh xạ gold vì phiên bản, cách tách điều hoặc nhiều bản cùng khớp. [Thống kê lọc](../data/summary.json) · [Kiểm tra độ phủ cấp điều](../reports/runs/openrouter_20261119/snapshot/coverage.json)

## 2. Tập 100 câu ban đầu cho thấy gì?

`eval.csv` lấy từ VLSP `train.csv` bằng seed 42, cân bằng **50 câu có một chunk chuẩn và 50 câu có nhiều chunk chuẩn** trong chỉ mục cũ. Một điều dài có thể sinh nhiều chunk. Khi đổi sang chấm cấp điều, chỉ **10/100 câu có nhiều điều chuẩn** và chỉ **một câu liên văn bản có đủ độ phủ** trong pilot. Recall@10 chia số điều chuẩn xuất hiện trong top 10 cho số điều chuẩn của từng câu, rồi lấy trung bình 100 câu. Chỉ số *đủ gold* đếm số câu lấy được toàn bộ điều chuẩn. [Mã tạo `eval.csv`](../../data_for_legal_rag/VLSP_legal_data/evaluate_retrieval.py#L23) · [Chấm theo mã điều](../src/legal_graphrag/evaluation.py#L23) · [Pilot 07/11](../reports/semantic_graphrag_20261107.md)

| Lần chạy trên 100 câu | Hybrid | Graph | Cách đọc |
| --- | ---: | ---: | --- |
| Pilot 07/11, 6.707 chunk được lập chỉ mục | 63,83% | 63,83% ở mọi chế độ M1–M4 | Trên 68 câu đủ độ phủ theo tiêu chí pilot, hai bên cùng **92,65%**. Graph đưa một gold đã có từ hạng 7 lên 5 nhưng giữ nguyên tập gold trong top 10. |
| Snapshot mở rộng, chạy 19/11 | 52,00% mặc định, 50,50% với scorer chung | 50,50% với scorer chung, 52,50% với scorer legacy | Với ánh xạ toàn văn chặt hơn, chỉ **59/100 câu** đủ ánh xạ và trần Recall@10 toàn tập là **60,50%**. Hybrid tăng pool từ 60 lên 120 vẫn đạt 52,00%. |

Các hàng dùng những bản chỉ mục và quy tắc ánh xạ khác nhau. Trong **43 lượt điều chuẩn bị bỏ sót** ở pilot, 36 lượt vắng khỏi chỉ mục, năm lượt có trong chỉ mục nhưng vắng khỏi pool ứng viên, và hai lượt có trong pool nhưng trượt top 10. Ở lần Linux sau đó, Graph đi hai hop tới `aid=56079` của câu `9882` và đưa điều này vào pool. Điều đích chỉ đứng hạng **53 / 44 / 49** tùy scorer. Khi phân tích lỗi từng câu, cần kiểm tra theo thứ tự độ phủ dữ liệu, tạo ứng viên và xếp hạng. [Phân tích lỗi pilot](../reports/failure_analysis_20261107.md) · [Trace và đối chứng Linux](../reports/fixing_failure_linux_20261118.md#controlled-retrieval-results) · [Đối chứng 19/11](../reports/openrouter_experiment_20261119.md#diagnostic-retrieval-100-questions)

**Kho nhỏ có thể giảm số điều dễ nhầm, nhưng dữ liệu trên chỉ xác nhận lỗi độ phủ chiếm phần lớn trong pilot.** Tập 100 câu cũng ít cơ hội kiểm tra lợi ích của cạnh liên văn bản. Để kiểm tra giả thuyết nhiễu do độ lớn corpus, có thể giữ nguyên câu hỏi, gold, các tài liệu chứa gold và tham số truy hồi, rồi thêm theo từng mức các điều gần nghĩa hoặc có cùng cụm thuật ngữ đã rà là không liên quan. So sánh thứ hạng gold, Candidate Recall và Recall@10 trước và sau khi thêm. Việc nới pool trên một chỉ mục cố định, như ở mục 4, kiểm tra một biến khác là ngân sách tìm kiếm.

## 3. Tập test được mở rộng theo quy tắc nào?

### 400 câu tự nhiên

1. Lấy câu có sẵn từ **2.190 câu trong VLSP `train.csv`**, giữ nguyên câu hỏi và `aid` chuẩn. Giữ câu có đủ ánh xạ cho mọi `aid` trong snapshot ngày 19/11.
2. Loại `qid`, câu trùng sau chuẩn hóa và số hiệu gold đã xuất hiện trong **100 câu chẩn đoán** hoặc **60 câu quan hệ** đã chia trước đó. Còn **743** ứng viên trước bước khử trùng trong tập mới.
3. Duyệt câu nhiều gold trước, sau đó theo hash `SHA-256(20261121:<qid>)`. Mỗi lần giữ một câu, đánh dấu câu và toàn bộ số hiệu gold của nó là đã dùng. Kết quả là **343 câu một điều** và **57 câu nhiều điều**. Các bước chọn mẫu đọc dữ liệu nguồn và bảng ánh xạ.
4. Khóa tham số xếp hạng trên **130 câu development** gồm 100 câu chẩn đoán và 30 câu phát triển cũ, rồi mới chấm 400 câu. Ba mươi câu dự trữ cũ được báo riêng. Đây là tập giữ lại cho thí nghiệm nội bộ, lấy từ tập train DRiLL. Cuộc thi có tập test công khai và riêng theo giao thức của ban tổ chức. [Mã chọn mẫu](../scripts/run_natural_graph_experiment.py#L54) · [Danh sách 400 câu](../data/vlsp/natural_test_400.csv) · [Giao thức cuộc thi DRiLL](https://aclanthology.org/2025.vlsp-1.16.pdf#page=2)

| Cấu hình lần chạy 21/11 | Candidate Recall | Recall@10 | Đủ gold |
| --- | ---: | ---: | ---: |
| Hybrid mặc định | 96,44% | 89,96% | 341/400 |
| Hybrid có rerank | 96,44% | 91,27% | 348/400 |
| Hybrid tìm thêm trong văn bản seed | 96,81% | 91,27% | 348/400 |
| Graph xáo đầu đích | 95,81% | 91,27% | 348/400 |
| Graph | **97,25%** | **92,46%** | **358/400** |

So với Hybrid mặc định, Graph cải thiện 19 câu và hòa ở 381 câu. Trong 19 lượt gold lấy thêm, **17 đã ở trong pool Hybrid** và **hai vắng khỏi pool**. So với Hybrid có rerank, chênh Recall@10 là **+1,19 điểm phần trăm**, khoảng bootstrap ghép cặp 95% **[−0,19 đến +2,56]**. Trong phân tích theo nhóm, 53 câu có nhiều gold cùng số hiệu đạt 78,93% với Graph và 68,08% với Hybrid có rerank. Bốn câu có gold thuộc nhiều số hiệu cùng đạt 75,00% ở cả hai cấu hình. Tập 400 câu đo truy hồi trên các câu đã đủ ánh xạ. Nhãn nhiều điều cho biết số căn cứ chuẩn, còn việc phải nối các căn cứ để suy luận chưa được gán nhãn riêng. [Kết quả 21/11](../reports/natural_graph_20261121.md#results) · [Tách nhóm theo số hiệu](RESEARCH_EXPERIMENT_JOURNEY.md#48-đồ-thị-và-reranking-trên-câu-vlsp-tự-nhiên-2111)

### 107 bài theo dẫn chiếu liên văn bản

Bộ tạo đọc toàn văn để tìm đoạn có dẫn chiếu sang văn bản khác và phân giải được điều đích trong chỉ mục. Trong **745 đoạn đủ điều kiện**, chọn theo hash 132 bài sao cho mỗi số hiệu chỉ xuất hiện một lần ở vai nguồn hoặc đích, rồi chia **25 development và 107 held-out**. Câu hỏi cho biết điều nguồn và một cụm ngay trước dẫn chiếu. Nhãn là điều nguồn và điều được dẫn. Bộ tạo xác lập nhãn từ toàn văn và bảng định danh trước khi đọc bảng cạnh. Graph lấy đủ hai điều ở **105/107**, Hybrid dùng cùng cụm dẫn chiếu và lọc theo luật đích đạt **83/107**, Hybrid mặc định đạt **42/107**, tra đúng khóa `(số hiệu, số điều)` đạt **107/107**. Phép thử này cho thấy hiệu quả của **một bước theo cạnh dẫn chiếu tường minh** với đích có định danh. [Cách tạo tập và kết quả 107 bài](../reports/reference_follow_20261121.md)

## 4. Hybrid bỏ lỡ điều đích ở hạng nào? Nới pool và rerank có giúp không?

Trong kết quả bên dưới, **hạng Hybrid** là vị trí cấp điều sau khi gộp các chunk trùng điều. **Hạng Graph** là vị trí xuất hiện ở đầu ra sau rerank. Qdrant chạy BGE-M3 dense và BM25 sparse rồi gộp thứ hạng bằng RRF. Tham số 60/120/240 là số chunk yêu cầu ở mỗi nhánh prefetch và giới hạn kết quả RRF trước khi gộp theo điều. Nếu một điều vắng khỏi pool, log chỉ cho biết nó chưa được truy hồi trong ngân sách đó. Giá trị `rank=61` trong trace Graph là giá trị quy ước để chấm ứng viên mới. [Mã truy vấn Hybrid](../src/legal_graphrag/qdrant_store.py#L377) · [Mã rerank](../scripts/run_natural_graph_experiment.py#L200)

| Câu và điều đích | Kết quả đóng băng ngày 21/11 | Lượt kiểm tra bổ sung, pool Hybrid 120 / 240 | Sau rerank Hybrid 240 |
| --- | --- | --- | --- |
| `4000` · Điều 3 Thông tư `24/2022/TT-BLĐTBXH`, `aid=10641`. Câu hỏi về bồi dưỡng bằng hiện vật. | Hybrid hạng **11**, rerank lên **8**, Graph lên **5**. Điều chuẩn còn lại là Điều 5 ở hạng 2. | Hạng **9 / 9**. | Hạng **8**. |
| `1618` · Điều 117 Bộ luật `101/2015/QH13`, `aid=51547`. Câu hỏi về tạm giữ và thời hạn. | Hybrid hạng **31**, Graph lên **5** nhờ vị trí lân cận Điều 118, vốn ở hạng 1. | Hạng **25 / 25**. | Vắng top 10. Graph lên **6** ở lượt mới. |
| `15433` · Điều 25 Nghị định `47/2020/NĐ-CP`, `aid=44208`. Câu hỏi về cung cấp dữ liệu số. | Vắng khỏi 51 điều của Hybrid. Điều 33 ở hạng 1 có cạnh `CITES` tới Điều 25, Graph đưa đích lên **8**. | Hạng **98 / 108**. | Vắng top 10. Trong lượt đo 400 câu, Điều 25 vẫn vào pool Graph. Thứ tự seed và điểm hỗ trợ thay đổi, và Điều 25 trượt top 10. |
| `8987` · Điều 35 Luật `68/2020/QH14`, `aid=3363`. Câu hỏi về xóa đăng ký tạm trú. | Vắng khỏi 49 điều của Hybrid. Điều 29 ở hạng 1 dẫn tới Điều 35, Graph đưa đích lên **6**. | Vắng khỏi cả hai pool, trong đó pool 240 có 184 điều. | Vắng top 10. Graph giữ hạng **6** ở lượt mới. |

[Trace 4000](../reports/runs/natural_graph_20261121/held_out/4000.json) · [Trace 1618](../reports/runs/natural_graph_20261121/held_out/1618.json) · [Trace 15433](../reports/runs/natural_graph_20261121/held_out/15433.json) · [Trace 8987](../reports/runs/natural_graph_20261121/held_out/8987.json) · [Đối chiếu từng ca ở lượt mới](../reports/runs/diagnostics_20261227/validation.json)

| Chunk yêu cầu | Số điều trong pool trung bình | Candidate Recall | Recall@10 mặc định | Recall@10 có rerank | Đủ gold sau rerank |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 60 | 47,65 | 96,44% | 89,83% | **91,27%** | **348/400** |
| 120 | 92,60 | 97,38% | 89,96% | 91,21% | **348/400** |
| 240 | 180,37 | 98,25% | 89,83% | 91,21% | **348/400** |

Nới từ 60 lên 240 giúp pool bao phủ thêm **1,81 điểm phần trăm** gold, còn reranker đã khóa vẫn giữ đủ gold ở 348 câu. Reranker giữ ba hạng đầu và chấm phần còn lại bằng cosine BGE-M3 cộng ưu tiên theo hạng RRF. Kết quả trả về vẫn tối đa 10 điều và 18.000 ký tự. Một cross-encoder có thể xếp lại các ca như `1618` hoặc `15433` nếu đích đã vào pool. Mức cải thiện với cross-encoder cần phép đo riêng. Đối với `8987`, rerank trên ba pool đã thử đều thiếu ứng viên Điều 35. [Kết quả nới pool](../reports/runs/diagnostics_20261227/summary.json) · [Trọng số đã khóa](../reports/runs/natural_graph_20261121/ranking.json)

## 5. Graph dừng ở đâu và thay đổi tham số có tác động gì?

| Luồng | Seed hoặc điều nguồn | Độ sâu và điều kiện dừng |
| --- | --- | --- |
| Runner 400 câu tự nhiên | Tối đa **20 điều Hybrid** đầu tiên | **Một hop** từ seed, tối đa **24 điều mới** trong pool cuối tối đa **60 điều**. Điều lân cận cách tới bốn vị trí mỗi phía trong cùng văn bản vẫn là hàng xóm trực tiếp. Trả tối đa **10 điều** trong ngân sách **18.000 ký tự**, bỏ qua đoạn vượt ngân sách. |
| Luồng cấp điều Neo4j, cấu hình `M4` | Tối đa **5 seed** mặc định | BFS tối đa **2 hop** mặc định, chỉnh **1–4**. Giới hạn **12 hàng xóm mỗi nút cho từng nhóm truy vấn cạnh**, pool **60**, confidence **0,8** và suy giảm **0,65** từ hop thứ hai. Dừng sớm nếu hết frontier hoặc đủ ngân sách. |
| Runner 107 bài dẫn chiếu | Điều nguồn được xác định từ câu hỏi | **Một cạnh `CITES` đi ra** khớp đoạn dẫn chiếu, tối đa **12 ứng viên** cho bước tìm bổ sung, gồm cả Hybrid backfill. |

Giá trị mặc định của API `/v1/query` là `legacy`. Luồng này lấy tối đa năm **văn bản** seed từ tìm kiếm dense và mặc định mở rộng tới tối đa 12 văn bản láng giềng. Các thông số M4 ở bảng áp dụng khi chọn luồng truy hồi cấp điều. Điểm 92,46% thuộc runner 400 câu đọc adjacency cấp điều trong bộ nhớ từ SQLite. [Cấu hình M4](../src/legal_graphrag/ontology.py#L27) · [Vòng BFS Neo4j](../src/legal_graphrag/graph_store.py#L677) · [Graph của runner 400 câu](../scripts/run_natural_graph_experiment.py#L120) · [API](../src/legal_graphrag/api.py#L23) · [Luồng legacy](../src/legal_graphrag/retrieval.py#L27)

Trong runner 400 câu, mỗi liên kết có trọng số và seed ở hạng thấp hơn đóng góp ít điểm hơn. Nếu nhiều seed tới cùng điều, runner lấy mức hỗ trợ lớn nhất. Cấu hình thắng giữ ba hạng Hybrid đầu, rồi xếp các điều còn lại bằng `cosine + 0,12/√hạng_Hybrid + 0,12 × hỗ_trợ_đường`. Điều ứng viên mới được xác nhận bằng cosine trên tối đa ba chunk đại diện. [Tính hỗ trợ và chọn chunk](../scripts/run_natural_graph_experiment.py#L162) · [Hàm xếp hạng](../scripts/run_natural_graph_experiment.py#L259)

Lượt kiểm tra bổ sung giữ pool Hybrid 60, cap 24 điều mới và trọng số đã khóa. Các biến thể hai và ba hop mở rộng tối đa 60 nút frontier, xét tối đa 12 hàng xóm mỗi nút ở các hop thêm, nhân trọng số cạnh và suy giảm 0,65. Đây là biến thể thử trên adjacency của runner tự nhiên. Mỗi dòng dùng cùng 400 câu và cùng chỉ mục Qdrant. [Giao thức lượt mới](../reports/runs/diagnostics_20261227/protocol.json) · [Mã chạy](../reports/runs/diagnostics_20261227/run.py)

| Seed tối đa | Hop tối đa | Số điều nhận hỗ trợ trung bình trước cap 24 | Candidate Recall | Recall@10 | Đủ gold |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 5 | 1 | 25,81 | 97,13% | 91,65% | 357/400 |
| 10 | 1 | 45,88 | 97,00% | **92,08%** | 357/400 |
| 20 | 1 | 84,92 | 97,25% | **92,08%** | 356/400 |
| 40 | 1 | 166,48 | 97,25% | 91,96% | 355/400 |
| 20 | 2 | 138,56 | 97,25% | **92,08%** | 356/400 |
| 20 | 3 | 202,17 | 97,25% | **92,08%** | 356/400 |

Với 20 seed, duyệt đến ba hop đưa số điều được xem xét từ khoảng 85 lên 202. Cả ba mức sâu giữ nguyên Recall@10 **trên từng câu** trong phép thử này. Tăng số seed từ 20 lên 40 cũng tăng số đầu đích, còn Recall@10 giảm nhẹ. Pool cuối và thứ hạng quyết định điều nào lọt top 10. So với Hybrid rerank 240 ở cùng lượt đo, Graph 20 seed, một hop hơn **0,88 điểm phần trăm** Recall@10, khoảng bootstrap 95% **[−0,44 đến +2,13]**. Hai câu đổi tập gold trong top 10 so với kết quả Graph đóng băng, nên dùng **92,08%** để so các biến thể trong lượt mới, và **92,46%** để đọc kết quả gốc. [Tổng hợp lượt mới](../reports/runs/diagnostics_20261227/summary.json) · [Kiểm tra và so sánh ghép cặp](../reports/runs/diagnostics_20261227/validation.json)

## 6. Graph tốn tài nguyên ở đâu và LLM mạnh hơn giúp gì?

**Khi truy vấn.** Hai nhánh đều cần embedding câu hỏi và tìm BGE-M3/BM25 trong Qdrant. Graph làm thêm bước lấy hàng xóm, xác nhận chunk ứng viên và tính lại thứ hạng. Với Neo4j, mỗi frontier được truy vấn theo lô bằng Cypher. BFS lọc kiểu cạnh, confidence, hash nội dung và ngày nếu có `as_of`. Qdrant kiểm lại chunk hai đầu và đoạn trích của các cạnh trên đường. Số seed, bậc nút, số hop và số chunk phải xác nhận là các biến chi phí chính. Runner tự nhiên nạp adjacency vào RAM. Nhánh Graph xác nhận tối đa **24 × 3 = 72 chunk** đề xuất mới mỗi câu, rồi runner lấy cosine cho các chunk trong pool để rerank. Các bước này dùng thao tác trên cơ sở dữ liệu và vector. LLM sinh văn bản được gọi riêng nếu yêu cầu hệ thống soạn câu trả lời. [Xác nhận bằng chứng Neo4j/Qdrant](../src/legal_graphrag/retrieval.py#L199) · [Xác nhận ứng viên trong runner tự nhiên](../scripts/run_natural_graph_experiment.py#L187)

**Số đo độ trễ.** Pilot đo p50/p95 truy hồi là **13,3/14,8 ms** với Hybrid và **23,5/31,4 ms** với M4, embedding đo riêng. Trong lượt đo mới, Hybrid rerank 60 mất **16,1/23,3 ms**, Hybrid rerank 240 mất **33,6/45,0 ms**, Graph 20 seed một hop mất **20,4/27,6 ms**. Phần mở rộng, xác nhận và xếp hạng Graph thêm khoảng **4,3 ms ở trung vị** sau bước Hybrid dùng chung, hoặc **4,6 ms** với ba hop. Embedding riêng có trung vị **80,4 ms**. Đây là số đo tuần tự trên máy dự án sau warm-up, dừng ở bước trả bằng chứng. [Độ trễ pilot](../reports/semantic_graphrag_20261107.md) · [Độ trễ lượt mới](../reports/runs/diagnostics_20261227/summary.json)

**Khi dựng chỉ mục và đồ thị.** Lần Linux mất **71,50 giây** để dựng snapshot, trong đó **26,50 giây** trích dẫn chiếu bằng quy tắc, và khoảng **19,7 phút** cho embedding cùng ingest Qdrant. Lần dựng Graph qua OpenRouter dùng bản sao vector có sẵn. Lượt build cuối mất **2.293,89 giây** với resume và cache. Cả thí nghiệm, gồm cả sinh và chấm câu trả lời, ghi **2.553 yêu cầu API**, khoảng **6,25 triệu input token** và **1,40 triệu output token**, chi phí lưu **1,47 USD**. Khi mở rộng khâu LLM, số cặp ứng viên, độ dài đoạn trích và số lượt xác minh quyết định chi phí. [Thời gian và phần cứng Linux](../reports/fixing_failure_linux_20261118.md#cost-reproducibility-and-limits) · [Chi phí OpenRouter](../reports/openrouter_experiment_20261119.md#cost-validation-and-reproduction)

**LLM giúp chính ở bước hiểu và kiểm chứng quan hệ.** Với cùng đoạn A/B, mô hình cần xác định điều nào làm thay đổi điều nào, phân biệt một dẫn chiếu thông thường với sửa đổi hay bãi bỏ, trả đúng ID và trích được span gốc. Trên **165 cặp test** gồm 55 cặp dương và 110 cặp sai hướng hoặc sai điều đích, cấu hình GPT-6-Luna qua OpenRouter có **100,00% macro-F1** cho `ADDS_TO`, `AMENDS`, `REPEALS` với tiêu chí quote chứa span gold, so với **33,87%** của `gemma4:e4b` chạy cục bộ qua Ollama. Khi chỉ chấm nhãn, hai điểm lần lượt là **100,00% và 45,92%**. Một lỗi của Gemma là dùng cụm “Điều khoản được bãi bỏ” ở văn bản bị tác động làm bằng chứng cho hướng bãi bỏ ngược. Đổi riêng mô hình đề xuất trong khi giữ verifier Gemma tăng **55,56 điểm**. Đổi riêng verifier khi giữ proposer Gemma tăng **12,28 điểm**. Mẫu chủ yếu có dấu hiệu quan hệ tường minh và hai cấu hình khác cả mô hình, lượng tử hóa và thiết lập suy luận. Số đo phản ánh hai lựa chọn triển khai đã thử. [Thử nghiệm trên cùng cặp điều và xác minh chéo](../reports/relation_model_comparison_20261121.md)

Chất lượng cạnh và chất lượng top 10 có thể tăng khác nhau. Trong 29 bài truy hồi được cấp điều nguồn, hai graph làm giàu cùng tìm đủ **29/29** ở top 10, so với **27/29** của graph quy tắc. Luna đưa đích vào top 3 ở **29/29**, Gemma ở **27/29**, và tra theo khóa đạt **29/29**. Trên 100 câu chẩn đoán ngày 19/11, runner xác nhận **0 cạnh phi `CITES`** trong mở rộng và hai nhánh graph chỉ dẫn chiếu hoặc có làm giàu cùng đạt **50,50%** với scorer chung. Chênh lệch F1 trích xuất chỉ có thể chuyển thành lợi ích truy hồi khi Graph đi tới đúng cạnh và điều đích được xếp đủ cao. [Truy hồi với cạnh LLM](../reports/relation_model_comparison_20261121.md#kết-quả-truy-hồi) · [Đối chứng graph quy tắc và graph làm giàu](../reports/openrouter_experiment_20261119.md#diagnostic-retrieval-100-questions)

## 7. Từ toàn văn tới cơ sở dữ liệu đồ thị

```mermaid
flowchart LR
    A["CSV VBPL và JSON ViLegalExperts"] --> B["Văn bản, cấu trúc điều khoản, chunk"]
    B --> C["Qdrant lập chỉ mục chunk bằng BGE-M3 và BM25"]
    B --> D["Quy tắc phân giải dẫn chiếu"]
    B --> E["Chọn cặp, LLM đề xuất và kiểm chứng"]
    D --> F["Đồ thị cấp điều và bằng chứng hai đầu"]
    E --> F
    C --> G["Hybrid, mở rộng Graph, xác nhận và rerank"]
    F --> G
    G --> H["Gộp theo điều và chấm bằng aid VLSP"]
```

1. **Nạp và tách văn bản.** Bộ nạp giữ ID bản ghi và metadata như số hiệu, cơ quan ban hành, ngày và lĩnh vực. Parser nhận diện cấp **Văn bản → Chương → Điều → Khoản → Điểm** khi tiêu đề có đủ dấu hiệu. Snapshot chia riêng từng điều với cấu hình **1.800 ký tự** và độ chồng lấp **250 ký tự**. Điều nội bộ có ID dạng `<document_id>:article:<số>`, chunk giữ ID của điều sở hữu. Qdrant lưu văn bản, ID, metadata, embedding dense và biểu diễn BM25. Để chấm, toàn bộ nội dung điều VLSP sau chuẩn hóa, dài ít nhất 30 ký tự, phải nằm trong đúng một điều nguồn cùng số hiệu. Các ánh xạ nhiều `aid` về một điều cũng bị loại. [Bộ nạp](../src/legal_graphrag/csv_loader.py) · [Parser](../src/legal_graphrag/structure.py) · [Mã dựng snapshot và ánh xạ](../scripts/repair_coverage.py#L73)
2. **Trích cạnh dẫn chiếu.** `explicit_article_relations()` quét thân chunk, tìm số điều và số hiệu đích hoặc dấu hiệu tự dẫn chiếu như “Điều … của Nghị định này”. Nếu phân giải được đích có chunk trong chỉ mục, chương trình tạo `CITES` có hướng, giữ câu trích ở nguồn và đoạn xác nhận ở đích. Câu có nhiều số hiệu và số hiệu có nhiều chủ sở hữu thường bị bỏ qua ở bước quy tắc chính. Chẳng hạn trong `15433`, đoạn Điều 33 ghi “Công khai các dịch vụ chia sẻ dữ liệu theo quy định tại Điều 25 của Nghị định này”, đủ để nối Điều 33 → Điều 25 bằng quy tắc. [Mã trích dẫn chiếu](../src/legal_graphrag/semantic.py#L373) · [Snapshot và sản phẩm dựng cạnh](../reports/runs/openrouter_20261119/graph_build.json)
3. **Chọn cặp để LLM phân loại.** Với 55.898 điều có khoảng **1,56 tỷ cặp** nếu ghép mọi điều theo cặp không thứ tự. Lần chạy OpenRouter lấy 1.000 điều nguồn theo hash ID, chọn 1.000 cặp ứng viên từ dẫn chiếu và tìm tương đồng dense/BM25. Luồng `build-semantic` của Neo4j còn có tín hiệu TF-IDF/n-gram và khái niệm đã có bằng chứng. Các tín hiệu tương đồng chỉ đưa cặp vào danh sách xem xét. LLM trả cấu trúc JSON với loại, chiều, ID hai đầu và đoạn chứng minh, hoặc để trống khi bằng chứng chưa đủ. Mã kiểm tra ID, trích đoạn nguyên văn ở cả hai đầu, dấu hiệu hành vi pháp lý và phạm vi khoản trước khi yêu cầu lượt xác minh riêng về chủ thể, hành vi và phạm vi. [Chọn cặp và kiểm chứng trong lần OpenRouter](../scripts/build_openrouter_graph.py#L150) · [Luồng xây cạnh cục bộ](../src/legal_graphrag/semantic.py#L437)
4. **Ghi đồ thị và liên kết bằng chứng.** Trong Neo4j, `CONTAINS` biểu diễn cấu trúc và `HAS_CHUNK` nối điều với chunk. `PROVISION_RELATION` ghi kiểu cạnh, hướng, ID chunk hai đầu, quote, confidence, nguồn kiểm chứng, hash nội dung và khoảng thời gian nếu xác định được. Khóa `MERGE` gồm điều nguồn, điều đích, kiểu và hai chunk bằng chứng. Ghi lại cùng khóa sẽ cập nhật cạnh. Các cặp chunk khác nhau có thể biểu diễn cùng quan hệ ở cấp điều. Luồng này còn có nút `LegalConcept` và `LegalFact` cho khái niệm và nghĩa vụ có đoạn chứng minh. [Schema Neo4j](../src/legal_graphrag/graph_store.py#L572) · [Cách định danh và ghi cạnh](../src/legal_graphrag/graph_store.py#L626)
5. **Đóng băng dữ liệu cho benchmark.** Snapshot SQLite lưu các bảng `documents`, `articles`, `chunks` và `relations`. Mốc 19/11 trích **19.674 cạnh `CITES` theo quy tắc**. LLM có **285 lượt quan hệ** qua kiểm tra. Sau khi gộp những cạnh trùng khóa, snapshot lưu **19.757 cạnh**, gồm **19.678 `CITES`**, **69 `SPECIFIES`**, **7 `SETS_CONDITION_FOR`**, **2 `REPEALS`** và **1 `PENALTY_FOR`**. Runner 400 câu dựng adjacency trong RAM từ snapshot, thêm hàng xóm cùng văn bản và quét bổ sung **1.145 đoạn dẫn chiếu** liên văn bản. Một số đoạn nối cặp đã có cạnh. Vì vậy số đoạn tìm thêm được ghi riêng với số cạnh lưu trong SQLite. [Schema SQLite](../scripts/repair_coverage.py#L126) · [Tổng kết dựng graph 19/11](../reports/openrouter_experiment_20261119.md#rebuilt-relations) · [Cách runner dựng adjacency](../scripts/run_natural_graph_experiment.py#L120)
