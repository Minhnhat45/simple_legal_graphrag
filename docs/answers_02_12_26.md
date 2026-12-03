# Câu hỏi và trả lời bảo vệ luận văn GraphRAG pháp luật

Nhóm 1 · Bài toán và cách biểu diễn đồ thị
1. Vì sao luận văn chọn điều luật làm đơn vị truy hồi và đánh giá? Bạn hãy lấy một ví dụ mà hệ thống tìm đúng văn bản nhưng vẫn thiếu căn cứ để trả lời.
2. Trong hệ thống của bạn, văn bản, điều luật và đoạn văn (chunk) có vai trò gì? Nếu top 10 đoạn truy hồi có ba đoạn cùng thuộc một điều, bạn sẽ tính kết quả thế nào khi chấm ở cấp điều?
Nhóm 2 · Xây dựng mối quan hệ
3. Hai điều luật có điểm tương đồng ngữ nghĩa rất cao. Từ tín hiệu đó, hệ thống có thể làm gì ngay? Muốn ghi một cạnh AMENDS giữa hai điều thì cần thêm bằng chứng nào?
4. Giả sử có câu “Bổ sung khoản 2 vào Điều 5 của Nghị định X”. Bạn sẽ xác định nguồn, đích, loại cạnh, hướng cạnh và phạm vi tác động như thế nào? Thông tin nào còn thiếu nếu bạn chỉ nhìn thấy riêng câu này?
5. Nếu phải dựng đồ thị cho hàng chục nghìn điều luật, bạn sẽ chọn những cặp nào để đưa cho LLM xem xét? Dẫn chiếu tường minh, TF-IDF/n-gram và embedding đóng góp gì ở bước này?
6. Khi nào một dẫn chiếu có thể được phân giải bằng quy tắc? Nếu văn bản chỉ ghi “theo khoản 2 Điều 5”, hệ thống cần biết thêm ngữ cảnh gì để xác định duy nhất điều đích?
7. LLM trả về một cạnh đúng định dạng JSON và có trích nguyên văn. Bạn sẽ kiểm tra những gì trước khi chấp nhận cạnh đó? Hãy lấy một ví dụ trích đúng câu chữ nhưng gán sai quan hệ.
Nhóm 3 · Truy hồi và đọc kết quả thực nghiệm
8. Sau khi Hybrid tìm được một số điều ban đầu, đồ thị tham gia vào bước nào? Hãy phân biệt hai trường hợp: đồ thị tìm thêm một điều mới và đồ thị giúp đưa một điều đã có vào top 10.
9. Trên 107 bài dẫn chiếu, Hybrid có lọc số hiệu tìm đủ hai điều ở 83/107 trường hợp, đồ thị đạt 105/107, còn tra cứu theo khóa đạt 107/107. Nếu hội đồng hỏi “Đã tra theo khóa được, tại sao còn cần đồ thị?”, bạn sẽ trả lời thế nào?
10. Trên 400 câu hỏi tự nhiên, Recall@10 tăng từ 91,27% với Hybrid đã tinh chỉnh lên 92,46% với đồ thị. Khoảng tin cậy 95% của chênh lệch là [−0,19; +2,56] điểm phần trăm. Bạn sẽ viết câu kết luận nào lên slide?
11. Luna đạt macro-F1 100% trên ba nhãn quan hệ chính, trong khi cả đồ thị làm giàu bằng Luna và bằng Gemma đều tìm đủ hai điều ở 29/29 bài truy hồi. Hai phép đo này cho bạn biết điều gì về chất lượng cạnh và chất lượng truy hồi?
12. Nếu muốn chứng minh riêng rằng các cạnh AMENDS, ADDS_TO hoặc REPEALS giúp trả lời câu hỏi tự nhiên, bạn sẽ thiết kế tập câu hỏi và các cấu hình đối chứng như thế nào?


## Nhóm 1 · Bài toán và cách biểu diễn đồ thị

### 1. Vì sao chọn điều luật làm đơn vị truy hồi và đánh giá?

**Điều luật đủ cụ thể để xác định căn cứ và khớp với đơn vị gán nhãn của VLSP.** Một văn bản có thể chứa nhiều quy định về đối tượng, điều kiện và thủ tục khác nhau. Nếu chấm theo số hiệu, hệ thống vẫn có thể được tính đúng dù bỏ sót điều cần dẫn. Một điều cũng có thể chứa nhiều khoản, điểm. Khi câu hỏi nhắm tới một khoản cụ thể, điểm truy hồi cấp điều chỉ xác nhận hệ thống tìm được điều chứa khoản đó. Cần kiểm tra thêm đoạn bằng chứng thực tế. [Hướng dẫn luận văn](THESIS_AND_EXPERIMENT_GUIDE_VNE.md#21-chuẩn-bị-dữ-liệu-và-định-danh-bằng-chứng) · [Mã đánh giá](../src/legal_graphrag/evaluation.py#L23-L37)

Ví dụ trong tập dẫn chiếu, **Điều 8 Thông tư 19/2016/TT-BXD** dẫn tới **điểm a khoản 1 Điều 18 Nghị định 99/2015/NĐ-CP**. Hybrid có bộ lọc trả về điều nguồn và các điều 16, 27 cùng một số điều khác của đúng nghị định. Top 10 vẫn thiếu Điều 18, nên phần bằng chứng được trả về thiếu quy định được dẫn chiếu. Đồ thị đưa Điều 18 lên hạng 3. [Vết truy hồi `08d732f5cfe2578681e4`](../reports/runs/reference_follow_20261121/held_out/08d732f5cfe2578681e4.json)

### 2. Văn bản, điều luật và chunk có vai trò gì? Chấm ba chunk cùng điều thế nào?

| Đơn vị | Vai trò |
| --- | --- |
| Văn bản | Giữ số hiệu, tiêu đề và siêu dữ liệu như cơ quan ban hành, phiên bản và ngày tháng. ID bản ghi nguồn phân biệt các bản ghi có thể trùng số hiệu. |
| Điều luật | Là nút trong đồ thị và đầu mút của các cạnh giữa điều. Khi đánh giá trên VLSP, ánh xạ ID điều nội bộ về `aid` gốc để so với tập điều chuẩn. |
| Chunk | Là đoạn văn bản dùng để lập chỉ mục Dense/BM25, truy hồi và trích bằng chứng. Một điều dài có thể sinh nhiều chunk có phần chồng lấn. |

Chuyển mỗi chunk về điều sở hữu, giữ vị trí xuất hiện đầu tiên của mỗi điều, rồi lấy tối đa **10 điều phân biệt**. Ba chunk cùng điều chiếm **một vị trí** và đóng góp tối đa **một hit** nếu điều đó thuộc tập chuẩn. Nếu chỉ có đúng 10 chunk và bảy chunk còn lại thuộc bảy điều khác nhau, danh sách có tám điều. Muốn trả đủ 10 điều thì xét tiếp các chunk bên dưới nếu còn ứng viên và ngân sách. `Recall@10` lấy số điều chuẩn phân biệt trong danh sách chia cho tổng số điều chuẩn của câu hỏi. [Mã gom kết quả](../scripts/run_reference_experiment.py#L194-L210) · [Mã chấm theo ID gốc](../src/legal_graphrag/evaluation.py#L85-L99)

## Nhóm 2 · Xây dựng mối quan hệ

### 3. Hai điều rất giống nhau về ngữ nghĩa. Khi nào có thể ghi `AMENDS`?

Điểm embedding cao đủ để **đề xuất cặp ứng viên** và chọn các chunk liên quan cho bước kiểm chứng. Ví dụ, hai điều ở hai nghị định có thể mô tả thủ tục tương tự vì cùng điều chỉnh một hoạt động. Để ghi `A → B` với nhãn `AMENDS`, cần câu chữ cho thấy **chính điều A trực tiếp sửa nội dung hiện có của B**, cùng số hiệu, số điều và khoản hoặc điểm bị sửa nếu có. Cần kiểm tra cả đoạn bao quanh để phân biệt lời sửa đổi với đề xuất, câu phủ định hoặc lời kể lại việc sửa đổi do điều khác thực hiện. [Lời nhắc và kiểm tra cạnh cấp điều](../src/legal_graphrag/semantic.py#L21-L55) · [Quy ước nhãn đối chiếu](../scripts/run_relation_model_comparison.py#L34-L57)

### 4. Phân tích câu “Bổ sung khoản 2 vào Điều 5 của Nghị định X”

| Thành phần | Cách xác định |
| --- | --- |
| Nguồn | Điều của văn bản ban hành việc bổ sung, chứa chính câu này. Nếu câu nằm trong một khoản hoặc điểm của điều nguồn thì ghi vị trí đó cùng bằng chứng. |
| Đích | Điều 5 của đúng bản ghi Nghị định X, sau khi phân giải số hiệu và xác định duy nhất điều. |
| Loại cạnh và hướng | `Điều nguồn → Điều 5 của Nghị định X`, với `kind = ADDS_TO`. Động từ “bổ sung” cho biết điều nguồn đưa nội dung mới vào điều đích. |
| Phạm vi tác động | Bổ sung **khoản 2 vào Điều 5**. Cạnh trong mô hình hiện tại nối hai nút điều. Có thể ghi phạm vi khoản bằng trích đoạn và vị trí bằng chứng. |

Nếu chỉ có riêng câu này, ta chưa biết số hiệu và số điều của văn bản nguồn, số hiệu đầy đủ nếu `X` là ký hiệu thay thế, nội dung khoản 2 được thêm và thời điểm áp dụng. Cũng cần kiểm tra câu nằm trong phần trực tiếp ban hành việc bổ sung hay trong đoạn trích lại. Khi đối chiếu bản gốc, căn cứ ở phía đích là Điều 5 chứa vị trí được bổ sung. Nội dung mới của khoản 2 cần lấy từ điều nguồn hoặc bản cập nhật đã đối chiếu. Trong mã hiện tại, thời điểm hiệu lực của cạnh tác động được để `unknown` khi thiếu căn cứ đã xác minh. [Mô hình `ProvisionRelation`](../src/legal_graphrag/models.py#L181-L195) · [Xử lý thời gian của cạnh](../src/legal_graphrag/semantic.py#L237-L274)

Khi kiểm chứng tự động, cần lưu ý `referenced_scope_matches` dò số khoản đứng trước “Điều 5” rồi tìm khoản đó ở phía đích. Nếu khoản 2 mới được thêm và bản đích là bản trước bổ sung, kiểm tra này có thể loại một đề xuất `ADDS_TO` hợp lệ. [Mã kiểm tra phạm vi khoản](../src/legal_graphrag/semantic.py#L277-L297)

### 5. Chọn cặp nào cho LLM khi kho có hàng chục nghìn điều?

Tạo một danh sách ngắn từ các tín hiệu dưới đây cho mỗi điều nguồn, gộp cặp trùng rồi áp ngân sách LLM. Gửi kèm đoạn có dấu hiệu quan hệ, đoạn đích phù hợp và định danh hai đầu. Cách này tránh phải đưa mọi cặp có thể có vào LLM.

- **Dẫn chiếu tường minh** cho biết nên xem cặp điều nào và kiểm tra câu nào. Dẫn chiếu phân giải duy nhất có thể được tạo thành `CITES` bằng quy tắc. Cặp có dấu hiệu tác động, như “sửa đổi” hoặc “bãi bỏ”, là ứng viên ưu tiên để xác minh nhãn cụ thể.
- **TF-IDF với n-gram 1–4 từ** tìm các cặp dùng chung cụm từ đặc trưng, kể cả khi thiếu dẫn chiếu trực tiếp. Nó cũng giúp chọn hai chunk khớp nhau nhất về câu chữ.
- **Embedding** bổ sung láng giềng có nội dung gần nghĩa dù cách diễn đạt khác. Mã truy vấn các vector chunk đã lưu, rồi gom các kết quả về cấp điều. Cả TF-IDF lẫn embedding chỉ đưa cặp vào diện xem xét. [TF-IDF trong mã dựng cặp](../src/legal_graphrag/relation_builder.py#L359-L421) · [Tạo ứng viên cấp điều](../src/legal_graphrag/semantic.py#L474-L528)

Trong bộ dựng cấp điều, mã xếp riêng nhóm có dẫn chiếu và nhóm khám phá theo độ tương đồng, rồi lấy xen kẽ hai nhóm trong giới hạn tổng số cặp. Một cặp được gửi một lần và LLM có thể đề xuất cạnh theo hướng mà bằng chứng hỗ trợ. Bước tạo `CITES` theo quy tắc chạy riêng. [Mã chọn cặp và ngân sách](../src/legal_graphrag/semantic.py#L529-L574)

### 6. Khi nào quy tắc phân giải được dẫn chiếu? “Theo khoản 2 Điều 5” còn thiếu gì?

Quy tắc dùng được khi văn bản và số điều đích **xác định duy nhất** trong chỉ mục. Hai mẫu mà bộ tạo cạnh hiện tại xử lý là `Điều 5 của Nghị định số …` với số hiệu duy nhất và `Điều 5 của Nghị định này` với đích nằm trong chính bản ghi nguồn. Bộ tạo cạnh bỏ qua câu chứa nhiều số hiệu khác nhau và các đích không tìm được. [Mã phân giải `CITES`](../src/legal_graphrag/semantic.py#L373-L428)

“Khoản 2 Điều 5” cho biết vị trí trong điều đích nhưng còn thiếu **văn bản mà Điều 5 thuộc về**. Cần đọc câu, đoạn hoặc lời dẫn của điều đang xét. Chẳng hạn, “Nghị định này” xác lập phạm vi nội bộ, còn lời dẫn “Sửa đổi Nghị định X như sau” có thể xác lập phạm vi cho phần văn bản theo sau. Mẫu ngắn đứng riêng chưa đủ để bộ tạo cạnh hiện tại tự gán đích. Nếu ngữ cảnh vẫn cho nhiều cách hiểu, hoặc chỉ mục có nhiều bản ghi cùng số hiệu chưa phân biệt được, để dẫn chiếu ở trạng thái chưa phân giải. [Quy tắc cấp điều](../src/legal_graphrag/semantic.py#L385-L406) · [Chỉ mục tra cứu điều](../scripts/run_reference_experiment.py#L69-L92)

### 7. Kiểm tra gì trước khi chấp nhận một cạnh LLM đề xuất?

1. **Định danh và bằng chứng.** Kiểm tra schema, nhãn trong ontology, ID hai điều có thật và khác nhau, chunk thuộc đúng điều ở mỗi đầu, trích đoạn xuất hiện trong phần thân chunk, và điểm tin cậy đạt ngưỡng cấu hình.
2. **Nội dung pháp lý.** Kiểm tra câu trích có xác lập đúng loại quan hệ, đúng hướng, đúng văn bản, điều, khoản và điểm liên quan. Đọc phần bao quanh để xác định ai thực hiện tác động và phát hiện lời kể lại, phủ định hoặc dự thảo. Đối với quan hệ ngữ nghĩa, đối chiếu cả hai đoạn về chủ thể, hành vi và phạm vi áp dụng.
3. **Kiểm chứng trước khi ghi.** Bộ dựng cấp điều dùng kiểm tra tất định rồi gọi mô hình kiểm chứng riêng cho đề xuất đã qua lọc. Nếu cần kết luận về hiệu lực tại một thời điểm, phải có căn cứ thời gian tương ứng. [Kiểm tra cạnh và phạm vi khoản](../src/legal_graphrag/semantic.py#L171-L311) · [Luồng kiểm chứng](../src/legal_graphrag/semantic.py#L640-L696)

Ví dụ thực tế, ở cặp `5ed3a136587d`, Gemma trích đúng cụm **“Điều khoản được bãi bỏ”** trong Điều 63 Nghị định 126/2014/NĐ-CP rồi gán cạnh `REPEALS` từ điều này sang Điều 45 Nghị định 123/2015/NĐ-CP. Cụm đó mô tả tình trạng của điều khoản nằm trong văn bản bị tác động. Nó không cho thấy Điều 63 thực hiện việc bãi bỏ Điều 45. Cặp theo hướng đề xuất có nhãn chuẩn `NONE`. Lỗi này qua được bước kiểm tra trích đoạn của phép đối chiếu. [Dự đoán và phân tích lỗi](../reports/relation_model_comparison_20261121.md#kết-quả-trích-xuất-trên-165-cặp-test)

## Nhóm 3 · Truy hồi và đọc kết quả thực nghiệm

### 8. Sau Hybrid, đồ thị tham gia ở bước nào?

Trong thực nghiệm 400 câu, Hybrid chạy trước. Hệ thống lấy **20 điều phân biệt đầu tiên** làm điểm xuất phát để duyệt liên kết. Đồ thị có thể đề xuất tối đa 24 điều mới trong giới hạn chung 60 ứng viên. Khi xếp hạng lại, hệ thống kết hợp độ liên quan với câu hỏi, thứ hạng Hybrid và điểm hỗ trợ từ liên kết. Đầu ra giới hạn 10 điều và 18.000 ký tự bằng chứng. [Mã mở rộng và xếp hạng](../scripts/run_natural_graph_experiment.py#L175-L285) · [Giao thức thực nghiệm](../reports/natural_graph_20261121.md#benchmark-and-scoring)

- **Mở rộng tập ứng viên.** Nếu điều B nằm ngoài tập Hybrid ban đầu và được tìm qua liên kết, nó có thể làm tăng độ phủ ứng viên. Recall@10 chỉ tăng khi B là điều chuẩn và vào được danh sách cuối.
- **Đưa ứng viên sẵn có vào top 10.** Nếu B đã có trong tập Hybrid nhưng đứng sau top 10, đồ thị có thể hỗ trợ đưa B lên. Điều này tăng Recall@10 khi B là điều chuẩn, dù B đã được Hybrid tìm thấy ở bước đầu.

So với **Hybrid mặc định**, trong 19 lượt điều chuẩn được truy hồi thêm ở top 10, **2** lượt đến từ ngoài tập ứng viên ban đầu và **17** lượt đã có trong tập đó. Đây là so sánh giữa hai cấu hình hoàn chỉnh. Muốn quy riêng phần tăng do điểm đường dẫn thì cần giữ nguyên tập ứng viên và các thành phần xếp hạng khác. [Kết quả 400 câu](../reports/natural_graph_20261121.md#results)

### 9. Tra theo khóa đạt 107/107, vì sao vẫn xét đồ thị?

**Khi đã có khóa duy nhất `(số hiệu, số điều)`, tôi sẽ tra thẳng theo khóa.** Trong tập 107 bài, câu hỏi cho biết điều nguồn và cụm từ ngay trước dẫn chiếu. Đọc tiếp văn bản nguồn có thể lấy khóa đích. Với cùng thông tin đầu vào này, Hybrid có lọc số hiệu tìm đủ hai điều ở **83/107** bài, duyệt cạnh `CITES` có Hybrid bổ sung đạt **105/107**, còn tra khóa đạt **107/107**. Hai ca đồ thị hụt đều thiếu cạnh khớp và được tra khóa giải quyết. [Thiết kế và kết quả dẫn chiếu](../reports/reference_follow_20261121.md) · [Mã tra khóa và duyệt cạnh](../scripts/run_reference_experiment.py#L248-L317)

Trên tập này, giá trị đo được của đồ thị là **giúp tìm đúng điều liên văn bản so với tìm kiếm theo độ liên quan**, thêm 22 ca đủ bằng chứng so với Hybrid có lọc. Với câu hỏi tự nhiên, người hỏi có thể chưa cung cấp khóa đích, hoặc câu trả lời cần nhiều điều liên quan. Khi đó có thể bắt đầu từ các điều Hybrid tìm được, duyệt liên kết đã xác minh để phát hiện ứng viên và truy lại trích đoạn nối hai điều. Mức độ hữu ích trong tình huống đó cần được đo trên câu hỏi tự nhiên. [Kết quả dẫn chiếu](../reports/reference_follow_20261121.md#held-out-results) · [Thực nghiệm câu hỏi tự nhiên](../reports/natural_graph_20261121.md)

### 10. Viết kết luận nào lên slide cho kết quả 400 câu tự nhiên?

> Trên 400 câu hỏi tự nhiên, Recall@10 đạt **92,46% với đồ thị** và **91,27% với Hybrid đã tinh chỉnh**. Chênh lệch quan sát là **+1,19 điểm phần trăm** (KTC 95% ghép cặp **[−0,19; +2,56]**). Khoảng này chứa 0, nên chưa đủ bằng chứng để kết luận đồ thị cải thiện Recall@10 so với Hybrid đã tinh chỉnh.

[Báo cáo 400 câu](../reports/natural_graph_20261121.md#results)

### 11. Macro-F1 100% và truy hồi 29/29 cho biết điều gì?

- **Chất lượng trích xuất cạnh.** Trên 165 cặp test lấy từ đoạn văn nguồn, sau bước kiểm tra trích đoạn, Luna đạt macro-F1 **100,00%** và Gemma đạt **33,87%** trên ba nhãn chính. Ba nhãn có 26 cặp dương tính, gồm 4 `ADDS_TO`, 6 `AMENDS` và 16 `REPEALS`. Trên cả năm nhãn ngoài `CITES`, macro-F1 của Luna là **93,33%**. Các nhãn chuẩn được xây dựng từ câu chữ nguồn và chưa qua gán nhãn pháp lý độc lập. [Kết quả trích xuất](../reports/relation_model_comparison_20261121.md#kết-quả-trích-xuất-trên-165-cặp-test)
- **Chất lượng truy hồi.** Trên 29 bài lấy từ các cặp dương ngoài `CITES` của cùng tập test, hệ thống được cho điều nguồn và cụm dẫn chiếu. Cả hai đồ thị làm giàu đều trả đủ hai điều trong top 10 ở **29/29** bài. Đồ thị theo quy tắc có Hybrid bổ sung đạt **27/29**, còn tra khóa cũng đạt **29/29**. Vì các đường dẫn theo quy tắc và Hybrid có thể bù cho cạnh LLM bị thiếu, chỉ số đủ hai điều ở top 10 đã chạm trần ở cả hai cấu hình. Ở chỉ số phụ điều đích vào top 3, Luna đạt **29/29**, Gemma **27/29**. [Kết quả truy hồi](../reports/relation_model_comparison_20261121.md#kết-quả-truy-hồi)

### 12. Thiết kế thí nghiệm nào để đo đóng góp riêng của `AMENDS`, `ADDS_TO` và `REPEALS`?

**Tập câu hỏi.** Viết câu theo tình huống thực tế, không đưa sẵn điều nguồn, số điều đích hay nguyên văn dẫn chiếu. Lập nhóm riêng cho mỗi loại cạnh. Ví dụ, hỏi người thuộc một diện cụ thể phải đáp ứng điều kiện gì sau một mốc thời gian (`AMENDS`), có thể nộp thêm loại giấy tờ nào (`ADDS_TO`), hoặc một yêu cầu hồ sơ còn áp dụng tại mốc được hỏi hay không (`REPEALS`). Tạo cả câu đối chứng mà một điều là đủ hoặc hai điều chỉ dẫn chiếu nhau. Chuyên gia gán đáp án, các tập bằng chứng đủ ở cấp điều và khoản/điểm, điều tạo tác động, hướng quan hệ và thời điểm áp dụng. Giữ các trường hợp có căn cứ thay thế hợp lệ, chẳng hạn văn bản hợp nhất, và ghi rõ chúng khi chấm. Tách tập phát triển và tập kiểm tra theo số hiệu ở cả hai đầu cạnh, rồi khóa tập kiểm tra trước khi chạy.

**Cấu hình đối chứng.** Dùng chung chỉ mục, đầu ra Hybrid ban đầu, cách xếp hạng, ngân sách ứng viên và ngữ cảnh, cùng mô hình sinh và lời nhắc. Chạy các cấu hình sau trên cùng câu hỏi.

| Cấu hình | Mục đích |
| --- | --- |
| Hybrid đã tinh chỉnh | Đo chất lượng khi chỉ truy hồi và xếp hạng bằng Hybrid. |
| Cấu hình đồ thị nền giữ `CITES` và liên kết cấu trúc | Đo chất lượng khi vẫn có khả năng duyệt đồ thị nhưng chưa có ba loại cạnh đang xét. |
| Đồ thị nền cộng riêng `AMENDS`, riêng `ADDS_TO` hoặc riêng `REPEALS` | Đo mức tăng của từng loại cạnh so với cùng một đồ thị nền. |
| Đồ thị có cả ba loại cạnh, sau đó bỏ từng loại một | Đo phần đóng góp của mỗi loại khi hai loại còn lại vẫn có mặt. |
| Đồ thị nền cộng các cạnh bị hoán vị đích, giữ ngân sách và số cạnh theo loại | Kiểm tra hiệu quả đến từ việc nối đúng đích hay chỉ từ việc xét thêm ứng viên. |

**Chấm kết quả.** Dùng tỷ lệ câu trả lời đúng tại thời điểm được hỏi và dẫn đủ căn cứ làm chỉ số chính. Đo thêm tỷ lệ lấy đủ điều chuẩn trong top 10, độ đúng của đoạn trích cấp khoản/điểm, và ghi vết xem cạnh nào đưa điều chuẩn vào tập ứng viên hay đẩy nó lên top 10. Báo cáo chênh lệch ghép cặp và khoảng tin cậy 95% theo từng loại. Nếu một cấu hình tăng truy hồi nhưng câu trả lời không cải thiện, kết luận chỉ giới hạn ở truy hồi. Đây là thiết kế đề xuất. Phép thử 29 bài đã chạy cấp sẵn điều nguồn, còn thực nghiệm 400 câu tự nhiên chưa loại bỏ riêng từng họ cạnh. [Thực nghiệm 29 bài](../reports/relation_model_comparison_20261121.md#kết-quả-truy-hồi) · [Giới hạn của thực nghiệm câu tự nhiên](THESIS_AND_EXPERIMENT_GUIDE_VNE.md#47-ngày-2111--câu-hỏi-tự-nhiên-và-hiệu-chỉnh-mở-rộng-qua-đồ-thị)



Bộ câu hỏi thứ 2:

Mình chọn **8 câu hỏi đọc code và phản biện thiết kế** từ repo `Minhnhat45/simple_legal_graphrag`. Mỗi câu có một tình huống cụ thể để bạn dự đoán hệ thống sẽ làm gì, chỉ ra đoạn mã quyết định hành vi đó và nghĩ cách kiểm chứng.

## Dựng và lưu cạnh

**1. Cùng một quan hệ pháp lý, Neo4j sẽ lưu bao nhiêu cạnh?**  
Giả sử `upsert_provision_relations()` nhận lần lượt ba bản ghi dưới đây. Hai điều đều sẵn sàng trong chỉ mục và các chunk đều thuộc đúng điều.

| Lần ghi | Điều nguồn → đích | Nhãn | Chunk nguồn → đích | Confidence |
|---|---|---|---|---:|
| 1 | A → B | `AMENDS` | `c1` → `c2` | 0,90 |
| 2 | A → B | `AMENDS` | `c1` → `c2` | 0,95 |
| 3 | A → B | `AMENDS` | `c3` → `c2` | 0,95 |

Sau ba lần ghi, giữa A và B có bao nhiêu cạnh? Cạnh nào được cập nhật? Nếu dùng `count(r)` để báo cáo “số quan hệ sửa đổi”, con số ấy đang đếm **cặp điều**, **quan hệ có kiểu** hay **quan hệ gắn với bằng chứng**? [Mã tạo khóa và `MERGE`](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L626-L655)

**2. Khử trùng lặp cặp A–B có làm mất hướng pháp lý không?**  
Trong `ProvisionRelationBuilder.build()`, bước gom ứng viên dùng khóa `(src, dst)`, nhưng bước chọn cặp gửi LLM lại dùng `tuple(sorted((pair.source_id, pair.target_id)))`. Giả sử dẫn chiếu đề xuất A → B, còn tìm kiếm dense đề xuất B → A. Cặp nào được gửi? Hướng của cạnh cuối cùng được quyết định ở đâu? Nếu hai chiều mang theo **hai đoạn bằng chứng khác nhau**, cách khử trùng này có thể làm mất thông tin gì? [Mã tạo và chọn cặp](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/semantic.py#L474-L574)

**3. Vì sao một cạnh `ADDS_TO` đúng vẫn có thể bị loại?**  
Điều A ghi *“Bổ sung khoản 2 vào Điều 5 của Nghị định X”*. Bản Điều 5 đang lưu là bản trước khi bổ sung, chỉ có khoản 1. Hãy lần theo `referenced_scope_matches()` và dự đoán kết quả. Nếu sửa hàm này, bạn sẽ viết **hai ca kiểm thử** nào để vừa chấp nhận việc thêm khoản mới, vừa tiếp tục loại trường hợp LLM trích nhầm khoản đối với `AMENDS`? [Mã kiểm tra phạm vi khoản](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/semantic.py#L277-L297)

## Duyệt đồ thị và xác nhận bằng chứng

**4. BFS có luôn giữ đường dẫn có điểm cao nhất đến một điều không?**  
Giả sử bắt đầu từ A, có đường trực tiếp A → D đạt **0,40** và đường A → B → D đạt **0,70** sau khi tính cả hệ số suy giảm. Cả hai đều vượt các điều kiện lọc và đủ ngân sách duyệt. `GraphStore.expand_articles()` sẽ lưu đường nào cho D? Hãy giải thích bằng thời điểm cập nhật `visited`. Nếu hai đường cùng đến D ở **cùng độ sâu**, kết quả được quyết định như thế nào? [Vòng lặp BFS và chọn đường dẫn](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L677-L771)

**5. Duyệt ngược cạnh `REPEALS` thì phải giải thích kết quả thế nào?**  
Neo4j lưu `A —REPEALS→ B`, nhưng người dùng hỏi về B và Hybrid tìm được B trước. Trong truy vấn Cypher, mẫu `MATCH (seed)-[r:PROVISION_RELATION]-(a:Article)` cho phép đi từ B sang A. Khi dựng phần giải thích, trường nào cho biết **điều thực hiện việc bãi bỏ**? Bạn sẽ viết một assertion thế nào để bắt lỗi hệ thống nói nhầm “B bãi bỏ A”? [Mã duyệt cạnh](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L677-L771) · [Kiểm thử hướng khi duyệt ngược](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/tests/test_graph_store.py#L136-L224)

**6. Neo4j tìm thấy đích, Qdrant cũng trả về chunk đích. Vì sao điều đó vẫn có thể bị loại?**  
Trong `retrieve_articles()`, giả sử đồ thị trả đường A → B → C. Chunk của C khớp truy vấn, nhưng một trích đoạn dùng làm bằng chứng trên cạnh A → B đã thay đổi. Điều gì xảy ra với C **nếu C chỉ được tìm thấy qua đường này**? Kết quả có thể khác thế nào **nếu C vốn đã nằm trong danh sách Hybrid**? Hãy chỉ ra vai trò riêng của `hit_map`, phép kiểm tra `item.path` và `by_article`. [Mã xác nhận đường dẫn](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/retrieval.py#L199-L254) · [Kiểm thử xác nhận bằng chứng](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/tests/test_retrieval.py#L134-L173)

## Phản biện thiết kế thực nghiệm

**7. Ba điều khởi đầu cùng ủng hộ một điều đích có mạnh hơn một điều khởi đầu không?**  
Trong thực nghiệm 400 câu, `ArticleGraph.candidates()` cập nhật `support[target]` bằng `max(...)`. Giả sử B nhận ba mức hỗ trợ **0,60**, **0,55**, **0,50**, còn C nhận một mức **0,65**. Nếu các đặc trưng xếp hạng khác bằng nhau và hai điều đều nằm ngoài nhóm được giữ nguyên thứ hạng, điều nào được ưu tiên? Nếu thay `max` bằng `sum`, điều gì có thể xảy ra với những điều được rất nhiều văn bản dẫn chiếu? [Mã tính mức hỗ trợ](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/scripts/run_natural_graph_experiment.py#L162-L173) · [Hàm xếp hạng](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/scripts/run_natural_graph_experiment.py#L259-L282)

**8. Kết quả 92,46% Recall@10 có chứng minh BFS hai bước trong Neo4j hiệu quả không?**  
Hãy lần theo hai điểm vào là `GraphStore.expand_articles()` và `NaturalRetriever.retrieve()`. Với từng luồng, hãy xác định **đồ thị được đọc từ đâu, mở rộng qua bao nhiêu bước và điểm đường dẫn tham gia vào xếp hạng thế nào**. Sau đó, thử trả lời hội đồng trong hai câu: con số 92,46% thuộc luồng nào, và muốn đo riêng lợi ích của bước duyệt thứ hai thì cần đối chứng gì? [Luồng Neo4j](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L677-L771) · [Luồng chạy trên 400 câu](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/scripts/run_natural_graph_experiment.py#L120-L231)


Có ba quyết định trong code mà bạn nên phân biệt khi đọc cả 8 câu: **điều nào được ghép thành cặp để xét**, **bằng chứng nào đủ để ghi cạnh**, và **cạnh đã ghi được dùng thế nào khi trả lời một truy vấn**. Một cặp có thể qua bước đầu rồi bị loại ở bước sau. Ngay cả một cạnh đã có trong Neo4j cũng có thể bị loại khỏi kết quả của một truy vấn cụ thể.

Mình đã đối chiếu mã nguồn, các ca kiểm thử và báo cáo trên nhánh `main` của repo. Các ví dụ dưới đây được giải bằng cách lần theo code. Số liệu ở câu 8 là kết quả thực nghiệm đã công bố trong repo.

## Câu 1. Ghi ba lần vào Neo4j thì cuối cùng có bao nhiêu cạnh?

**Có hai cạnh `AMENDS` từ A đến B. Cả hai đều có `confidence = 0,95`.** Một cạnh gắn với cặp chunk `(c1, c2)`, cạnh còn lại gắn với `(c3, c2)`.

### Neo4j nhận diện “cùng một cạnh” thế nào?

Trong `upsert_provision_relations()`, Python tạo khóa bằng cách ghép **năm trường theo đúng thứ tự**, sau đó băm bằng SHA-256. Có thể viết gọn logic ấy như sau:

```python
edge_identity = (
    source_id,
    target_id,
    kind,
    source_chunk_id,
    target_chunk_id,
)
```

Cypher dùng khóa này khi `MERGE`, sau đó ghi các thuộc tính từ bản ghi đầu vào lên cạnh:

```cypher
MERGE (s)-[r:PROVISION_RELATION {key: row.key}]->(t)
SET r += row
```

Trong Neo4j, kiểu cạnh thực tế là `PROVISION_RELATION`. `AMENDS` là giá trị của thuộc tính `r.kind`. Điều này quan trọng khi bạn viết Cypher để thống kê hoặc vẽ đồ thị.

| Lần ghi | Khóa theo năm trường | Neo4j thực hiện | Trạng thái sau lần ghi |
|---|---|---|---|
| 1 | `(A, B, AMENDS, c1, c2)` | Tạo cạnh thứ nhất | Cạnh 1 có confidence 0,90 |
| 2 | `(A, B, AMENDS, c1, c2)` | Tìm lại cạnh thứ nhất và cập nhật thuộc tính | Cạnh 1 có confidence 0,95 |
| 3 | `(A, B, AMENDS, c3, c2)` | Tạo cạnh thứ hai vì chunk nguồn đã đổi | Cạnh 1 và cạnh 2 đều có confidence 0,95 |

Một chi tiết dễ bị hỏi sâu: **confidence nhận giá trị của lần ghi sau**. Nếu lần 2 truyền `0,85`, cạnh thứ nhất sẽ mang `0,85`. Code hiện tại không lấy `max` giữa confidence cũ và mới. Tương tự, nếu hai lần trích hai câu khác nhau nhưng cả năm trường trong khóa giống nhau, lần ghi sau cập nhật thuộc tính trích đoạn trên cùng cạnh.

### Vậy `count(r)` đo cái gì?

Trong ví dụ, có **một bộ `(điều nguồn, nhãn, điều đích)`** và **hai cạnh lưu trong Neo4j**. Hai cạnh mang hai cặp chunk làm bằng chứng. Với chunk có phần chồng lấn, hai chunk thậm chí có thể chứa cùng một câu sửa đổi. Vì vậy, khi viết báo cáo, bạn cần ghi rõ đơn vị thống kê.

Bạn có thể lấy cả hai số bằng một truy vấn:

```cypher
MATCH (a:Article)-[r:PROVISION_RELATION]->(b:Article)
WHERE r.kind = 'AMENDS'
RETURN count(r) AS so_canh_luu,
       count(DISTINCT [a.id, r.kind, b.id]) AS so_quan_he_giua_cac_dieu
```

**Cách nói khi bảo vệ:** “Hệ thống định danh cạnh đến cấp cặp chunk bằng chứng. Ghi lại cùng khóa sẽ cập nhật cạnh. Khi thống kê số quan hệ giữa các điều, em khử trùng theo điều nguồn, loại quan hệ và điều đích.” [Mã tạo khóa và ghi cạnh](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L626-L655)

## Câu 2. Khử trùng A–B và B–A có làm mất hướng pháp lý không?

**Hướng pháp lý vẫn được xác định ở bước trích xuất và kiểm chứng. Rủi ro thực tế là bằng chứng thu được từ chiều bị bỏ có thể không đến được LLM.**

Có ba thời điểm khác nhau trong `ProvisionRelationBuilder.build()`.

**Bước 1 — Thu thập ứng viên có hướng.** Khi đang xét A và phát hiện B, code lưu ứng viên dưới khóa `(A, B)`. Khi đang xét B và phát hiện A, khóa là `(B, A)`. Hai đối tượng này có thể giữ tín hiệu và chunk khác nhau. Ví dụ:

| Ứng viên | Cách phát hiện | Bằng chứng mà bước phát hiện chọn |
|---|---|---|
| `(A, B)` | Dẫn chiếu tường minh | Chunk `a1` nhắc đến Điều B |
| `(B, A)` | Tìm láng giềng bằng embedding | Chunk `b4` và `a3` gần nghĩa nhất |

**Bước 2 — Chọn cặp để dùng ngân sách LLM.** Code xếp hạng riêng nhóm có tín hiệu dẫn chiếu và nhóm khám phá theo độ tương đồng, rồi lấy xen kẽ. Sau đó mới khử trùng:

```python
key = tuple(sorted((pair.source_id, pair.target_id)))
if key not in seen:
    seen.add(key)
    selected.append(pair)
```

Với cả `(A, B)` và `(B, A)`, `key` đều bằng `(A, B)` sau khi sắp xếp. **Ứng viên xuất hiện trước trong danh sách xen kẽ được giữ.** Nếu ví dụ chỉ có hai ứng viên trên, `(A, B)` ở nhóm dẫn chiếu được xét trước. Trong tập lớn, thứ tự còn phụ thuộc vào vị trí của từng ứng viên trong nhóm tương ứng. `sorted()` ở đây phục vụ việc nhận diện cặp trùng. Code vẫn đưa đối tượng `pair` ban đầu vào `selected`.

**Bước 3 — Xác định hướng của quan hệ.** Prompt cho phép LLM đề xuất theo cả hai hướng. Nếu đoạn văn cho thấy B trực tiếp sửa A, mô hình có thể trả `B → A` kể cả khi ứng viên được giữ ban đầu là `(A, B)`. Khi ấy `source_chunk_id` và `evidence` phải thuộc B, còn `target_chunk_id` và `target_evidence` phải thuộc A. Hàm xác thực kiểm tra chunk có thật sự thuộc điều đã khai báo hay không.

**Điểm đáng phản biện:** bước khử trùng giữ `pair` đầu tiên và không hợp nhất toàn bộ chunk của `pair` còn lại. Trong ví dụ, nếu câu quyết định nằm ở `b4` mà các tín hiệu của cặp được giữ chỉ cung cấp `b1`, LLM thiếu chính đoạn cần để nhận diện quan hệ. Một cải tiến có thể kiểm thử là gộp bằng chứng của cả hai chiều trước, sau đó mới chọn số chunk giới hạn cho mỗi điều. [Mã chọn cặp và chuẩn bị chunk](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/semantic.py#L474-L589) · [Prompt và kiểm tra hướng bằng chứng](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/semantic.py#L21-L45)

## Câu 3. Vì sao một cạnh `ADDS_TO` đúng vẫn bị loại?

Giả sử A ghi *“Bổ sung khoản 2 vào Điều 5 của Nghị định X”*. Trong bản X trước khi bổ sung, Điều 5 chỉ có khoản 1. Giả sử số hiệu thật của X đã được phân giải, các ID đúng và các trích đoạn đều qua bước kiểm tra ban đầu.

**Hàm `referenced_scope_matches()` sẽ trả `False` trong tình huống này.** Nguyên nhân nằm ở cách hàm hiểu cụm *“khoản 2”*.

| Bước | Code làm gì? | Kết quả trong ví dụ |
|---|---|---|
| 1 | Lấy số điều từ `target_id` và tìm cụm tương ứng trong bằng chứng nguồn | Tìm thấy “Điều 5” |
| 2 | Đọc tối đa 80 ký tự đứng trước cụm đó, tìm các mẫu `khoản <số>` | Thu được `2` |
| 3 | Phân tích cấu trúc văn bản đích, tìm nút `Clause` thuộc Điều 5 có nhãn `2` | Danh sách rỗng vì bản cũ chỉ có khoản 1 |
| 4 | Kiểm tra xem trích đoạn đích có nằm trong ít nhất một khoản vừa tìm được hay không | `any(...)` trên danh sách rỗng trả `False` |

Đây là một **âm tính giả**. Quy tắc hiện tại phù hợp với câu *“Sửa đổi khoản 2 Điều 5”*, vì người viết đang chỉ tới một khoản hiện hữu. Với câu *“Bổ sung khoản 2 vào Điều 5”*, khoản 2 là **thành phần sẽ được tạo**, còn Điều 5 là **điều tiếp nhận phần bổ sung**. Hàm đang dùng cùng một phép kiểm tra cho cả hai trường hợp.

### Sửa thế nào để vẫn giữ được độ chặt?

Mình sẽ phân biệt **đơn vị tiếp nhận tác động** và **đơn vị được tạo mới**. Với mẫu rõ ràng *“bổ sung khoản K vào Điều D”*, kiểm tra đoạn nguồn có xác lập hành vi bổ sung, đích có đúng văn bản và Điều D, và bằng chứng đích có thuộc Điều D. Với mẫu *“bổ sung điểm b vào khoản 2 Điều 5”*, khoản 2 lại là đơn vị tiếp nhận đang được nhắc tới. Vì vậy, bỏ toàn bộ kiểm tra khoản cho mọi cạnh `ADDS_TO` sẽ làm mất một lớp kiểm chứng có ích.

Hai ca kiểm thử tối thiểu cho thay đổi đề xuất:

| Ca kiểm thử | Dữ liệu | Kỳ vọng |
|---|---|---|
| Thêm một khoản mới | A bổ sung khoản 2 vào Điều 5. Bản đích có đúng Điều 5 nhưng chỉ có khoản 1. | Cạnh `ADDS_TO` qua bước kiểm tra phạm vi khi bằng chứng nguồn và điều tiếp nhận đã khớp. |
| Trích nhầm khoản đang được sửa | A sửa khoản 2 Điều 5. Bản đích có khoản 1 và khoản 2. `target_evidence` chỉ xuất hiện trong khoản 1. | Cạnh `AMENDS` bị loại. |

**Đây là phương án sửa đề xuất.** Hành vi của mã hiện tại là từ chối ví dụ thêm khoản mới ở trên. [Hàm kiểm tra phạm vi](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/semantic.py#L277-L297) · [Nơi kết quả kiểm tra được dùng để loại cạnh](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/semantic.py#L640-L659)

## Câu 4. BFS có luôn giữ đường dẫn có điểm cao nhất không?

**Với hai đường đến D trong đề bài, code giữ `A → D`, tức đường đến ở lớp đầu tiên.** Một đường có điểm cao hơn ở lớp sau vẫn có thể bị bỏ.

Trước hết, mình chỉnh một chi tiết trong câu hỏi trước: điểm **0,70 sau hai bước** là ví dụ giả định và vượt trần của cấu hình mặc định. Mặc định `decay = 0,65`, còn trọng số cạnh và confidence đều tối đa 1. Một ví dụ thực sự phù hợp với cấu hình mặc định ở chế độ M4 là:

| Đường đi | Phép tính | Điểm |
|---|---|---:|
| A → D qua `CITES` | `0,35 × 0,90` | 0,315 |
| A → B → D qua hai cạnh `SETS_CONDITION_FOR` | `1,00 × 0,95 × 1,00 × 0,95 × 0,65` | 0,586625 |

Để lần theo thuật toán, hãy hiểu `frontier` là **các điều được mở rộng trong vòng hiện tại**, còn `visited` là **các điều đã được nhận ở những vòng trước**. Giả sử ngân sách cho phép nhận cả B và D:

1. **Khởi đầu:** `frontier = {A}`, `visited = {A}`.
2. **Vòng thứ nhất:** từ A, hệ thống đề xuất B và D. Cả hai được nhận. Cuối vòng, `visited` đã chứa `{A, B, D}`.
3. **Vòng thứ hai:** từ B, hệ thống nhìn thấy cạnh tới D. Dòng `if aid in visited: continue` bỏ D ngay tại đây. Đường `A → B → D` không có dịp cạnh tranh với đường đang lưu.
4. **Kết quả:** D giữ đường trực tiếp, điểm `0,315`.

**Nếu hai đường đến D ở cùng độ sâu thì sao?** Giả sử cùng một vòng có `A → B → D` và `A → C → D`. Code thu các đề xuất của cả vòng, sắp theo điểm giảm dần rồi mới điền `next_frontier`. Khi đề xuất thứ hai cho D được xét, D đã có trong `next_frontier`. Vì vậy, **trong các đề xuất đã qua bộ lọc và được xét ở cùng lớp, đường có điểm cao hơn được giữ**.

Lý do thiết kế này đáng nhớ là `visited` vừa giúp tránh vòng lặp và giảm chi phí, vừa quyết định đường giải thích nào còn tồn tại. Nếu muốn tối ưu điểm trên mọi đường trong giới hạn độ sâu, cần cho phép cập nhật một điều khi tìm được đường tốt hơn và xử lý cả việc mở rộng lại các nút chịu ảnh hưởng. [Vòng lặp BFS](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L677-L771) · [Trọng số và cấu hình mặc định](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/ontology.py#L26-L62)

## Câu 5. Duyệt ngược cạnh `REPEALS` thì giải thích thế nào?

Giả sử cạnh lưu trong Neo4j là:

```text
source_id = A
kind      = REPEALS
target_id = B
```

**Ý nghĩa của bản ghi là “A bãi bỏ B”.** Nếu truy vấn bắt đầu từ B, hệ thống có thể tìm thấy A và giải thích: *“Khi tra cứu điều B, hệ thống tìm thấy điều A. Bằng chứng lưu trên cạnh xác định A là điều thực hiện việc bãi bỏ B.”*

Trong mã có hai thông tin khác nhau:

| Thông tin | Ví dụ | Dùng để trả lời |
|---|---|---|
| Thứ tự duyệt | B rồi đến A | Từ điều đang tra cứu, hệ thống đi đâu để tìm bằng chứng? |
| Hướng của quan hệ | `source_id=A`, `target_id=B` | Điều nào thực hiện tác động và điều nào chịu tác động? |

Mẫu Cypher `MATCH (seed)-[r:PROVISION_RELATION]-(a:Article)` cho phép gặp cạnh từ hai đầu. Khi tạo lại `ProvisionRelation`, Python đọc `properties(r)` và giữ các trường gốc của cạnh. `path` vì thế vẫn chứa quan hệ A bãi bỏ B, dù `seed` của lượt duyệt là B.

Một ca kiểm thử cho tình huống này có thể viết như sau, với fixture đã ghi cạnh A bãi bỏ B và hai chunk bằng chứng:

```python
results = graph.expand_articles(["B"], config=ExpansionConfig(mode="M2"))
found_a = next(item for item in results if item.article_id == "A")
edge = found_a.path[0]

assert (edge.source_id, edge.kind, edge.target_id) == ("A", "REPEALS", "B")
assert edge.source_chunk_id == chunk_cua_A
assert edge.target_chunk_id == chunk_cua_B
```

Ở đây, `found_a.article_id` kiểm tra **đã tìm được điều gì**. Ba thuộc tính trên `edge` kiểm tra **quan hệ có nghĩa gì**. Repo đã có kiểm thử tích hợp cho việc duyệt ngược và giữ nguyên `source_id`. Nếu có hàm sinh câu giải thích từ đường đi, kiểm thử tiếp chính đầu ra của hàm đó sẽ bắt được lỗi đảo chủ thể ở tầng hiển thị. [Mã duyệt và giữ hướng](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L697-L759) · [Kiểm thử tích hợp](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/tests/test_graph_store.py#L202-L224)

## Câu 6. Qdrant tìm được chunk C, vì sao đường dẫn tới C vẫn bị loại?

**Chunk của C xác nhận rằng hệ thống tìm được nội dung ở đích. Để dùng đường `A → B → C` làm căn cứ, code còn yêu cầu các trích đoạn ở hai đầu của từng cạnh đều khớp.**

Ví dụ, cạnh `A → B` lưu câu trích `q1` trong chunk A. Sau một lần cập nhật nội dung, Qdrant vẫn trả chunk A với cùng ID nhưng phần văn bản trong đó đã thay đổi và không còn chứa `q1`. Chunk C vẫn tồn tại, có thể rất gần nghĩa với câu hỏi. Khi chạy `retrieve_articles()`, ba cấu trúc quyết định kết quả:

| Thành phần | Vai trò trong ví dụ |
|---|---|
| `by_article` | Ban đầu lưu các điều đã tìm được qua Hybrid. Điều C có thể đã nằm ở đây trước khi duyệt đồ thị. |
| `hit_map` | Ánh xạ `chunk_id` sang chunk mà Qdrant thực sự trả về khi xác nhận với bộ lọc của truy vấn. Code dùng nội dung hiện tại của các chunk này để đối chiếu. |
| `item.path` | Chứa các cạnh của đường dẫn tới C, gồm ID hai chunk và hai trích đoạn trên mỗi cạnh. |

Code duyệt `item.path`. Chỉ cần **một** cạnh thiếu chunk nguồn, thiếu chunk đích hoặc có trích đoạn không còn xuất hiện trong chunk tương ứng, `any(...)` trả `True` và vòng lặp thực hiện `continue`. Lệnh này xảy ra **trước** khi code ghi C vào `by_article` qua nhánh đồ thị và trước khi ghi `graph_scores[C]`.

Do đó, có hai kết quả:

- **Nếu C chỉ xuất hiện qua đường này:** C không được thêm vào tập ứng viên từ đồ thị. Việc Qdrant trả được chunk C chưa đủ để cứu đường dẫn.
- **Nếu Hybrid đã tìm được C:** bản ghi Hybrid của C vẫn còn trong `by_article`. C có thể được đưa vào kết quả theo bằng chứng Hybrid của chính nó, nhưng không nhận điểm cộng hoặc đường giải thích từ đề xuất đã thất bại. C vẫn phải qua giới hạn ứng viên, bước xác nhận cuối, xếp hạng và giới hạn ngữ cảnh.

Kiểm thử hiện có thay đổi việc Qdrant có trả chunk đích hay không. Một ca bổ sung sát với câu hỏi này hơn là giữ **đầy đủ mọi ID**, chỉ thay nội dung của một chunk ở cạnh đầu. Ca đó kiểm tra được hệ thống có phát hiện **bằng chứng đã thay đổi dù định danh vẫn còn** hay không. [Logic đối chiếu từng cạnh](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/retrieval.py#L199-L274) · [Kiểm thử hiện có](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/tests/test_retrieval.py#L134-L173)

## Câu 7. Ba seed cùng ủng hộ B có giúp B vượt C không?

**Trong ví dụ đã cho, C đứng trên B** nếu các đặc trưng khác bằng nhau, trọng số đường dẫn dương và cả hai đều nằm trong phần được xếp hạng lại.

Trong thí nghiệm 400 câu, một *seed* là một điều do Hybrid tìm được, được dùng làm điểm xuất phát để khám phá láng giềng. `ArticleGraph.candidates()` tính:

```python
strength = 1 / math.sqrt(1 + i / 5)
support[target] = max(support[target], strength * weight)
```

`i` bắt đầu từ 0 nên seed đầu có `strength = 1`. Seed ở vị trí thứ sáu có `i = 5`, tương ứng `strength ≈ 0,707`. Cùng một trọng số cạnh, seed xếp cao hơn đóng góp tín hiệu mạnh hơn. Mỗi giá trị `strength × weight` là mức hỗ trợ từ **một seed** đến điều đích.

Giả sử các số trong đề bài là mức hỗ trợ sau phép nhân đó:

| Điều đích | Mức hỗ trợ từ các seed | Giá trị code dùng với `max` | Nếu thay bằng `sum` |
|---|---|---:|---:|
| B | 0,60; 0,55; 0,50 | **0,60** | **1,65** |
| C | 0,65 | **0,65** | **0,65** |

Với `max`, C có lợi thế `0,05` ở đặc trưng đường dẫn. Nếu trọng số của đặc trưng là `0,12`, chênh lệch đưa vào **điểm xếp hạng cuối** là `0,12 × 0,05 = 0,006`. Chi tiết này giải thích vì sao một điều có cạnh mạnh hơn vẫn có thể xếp sau trong dữ liệu thật nếu cosine hoặc thứ hạng Hybrid kém hơn.

**Nếu đổi thành `sum`, B vượt C trong ví dụ.** Phép cộng có ích khi nhiều seed cung cấp bằng chứng độc lập. Nhưng nếu ba seed chỉ là ba điều sát nhau, cùng nhắc lại một quy định chung, hệ thống có thể cộng nhiều lần cùng một tín hiệu. Một điều được dẫn chiếu rộng rãi cũng có thể nhận điểm lớn nhờ số lượng láng giềng. Muốn so sánh `max` và `sum` công bằng, cần chú ý rằng `sum` còn thay đổi **thang điểm**: trong ví dụ, nó có thể đạt 1,65. Trọng số xếp hạng đã tinh chỉnh cho `max` có thể không phù hợp với `sum`. [Cách tổng hợp tín hiệu từ seed](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/scripts/run_natural_graph_experiment.py#L162-L173) · [Cách dùng tín hiệu trong xếp hạng](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/scripts/run_natural_graph_experiment.py#L259-L282)

## Câu 8. Recall@10 bằng 92,46% có chứng minh BFS hai bước hiệu quả không?

**Không. Con số 92,46% thuộc pipeline `NaturalRetriever` trên 400 câu hỏi tự nhiên.** Pipeline đó mở rộng sang láng giềng trực tiếp của các seed. BFS nhiều lớp trong `GraphStore.expand_articles()` là một luồng khác của cùng repo.

| Đặc điểm | `GraphStore.expand_articles()` | `NaturalRetriever` trên 400 câu |
|---|---|---|
| Đồ thị được đọc từ đâu? | Truy vấn Neo4j bằng Cypher theo từng lớp. | Đọc bản chụp SQLite và dựng danh sách kề `ArticleGraph.links` trong Python. Qdrant phục vụ truy hồi Hybrid và tính độ liên quan của chunk. |
| Khởi đầu từ đâu? | Các điều seed truyền vào, giới hạn bởi `seed_limit`, mặc định là 5. | Tối đa 20 điều phân biệt đầu tiên của Hybrid. |
| Đi bao nhiêu bước? | Duyệt theo `config.depth`, mặc định 2. Các điều được nhận ở vòng này có thể trở thành `frontier` cho vòng sau. | Từ mỗi seed, duyệt trực tiếp `links[seed.article_id]`. Hàm `candidates()` không đưa láng giềng vừa tìm được vào một vòng duyệt tiếp. |
| Điểm quan hệ được tính thế nào? | Nhân điểm đường trước với trọng số loại cạnh, confidence, và hệ số suy giảm từ bước thứ hai. `retrieve_articles()` dùng điểm này tùy cấu hình xếp hạng. | Với mỗi đích, lấy mức hỗ trợ mạnh nhất từ các seed. Hàm xếp hạng dùng cosine, hạng Hybrid và các đặc trưng có trọng số đã chọn trên tập phát triển. |
| Giới hạn nào ảnh hưởng đầu ra? | Độ sâu, số nhánh trên mỗi nút, số ứng viên, loại cạnh, confidence và kiểm tra bằng chứng. | Tối đa 24 ứng viên mới trong ngân sách 60 điều, trả tối đa 10 điều và 18.000 ký tự bằng chứng. |

Có một chi tiết dễ nhầm khi đọc mã: `ArticleGraph` có thể nối một điều với điều cách nó vài vị trí trong **thứ tự văn bản**. Khi liên kết ấy đã được lưu vào danh sách kề, đi theo nó vẫn là **một bước trên đồ thị**. Số điều nằm giữa hai vị trí trong văn bản và số cạnh đã duyệt là hai đại lượng khác nhau. [Luồng BFS trong Neo4j](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/src/legal_graphrag/graph_store.py#L677-L771) · [Cách dựng danh sách kề và truy hồi 400 câu](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/scripts/run_natural_graph_experiment.py#L120-L257)

### Vậy 92,46% thực sự cho biết điều gì?

Trên **400 câu có đầy đủ ánh xạ điều chuẩn**, pipeline đồ thị đạt Recall@10 **92,46%**, Hybrid mặc định đạt **89,96%** và Hybrid đã tinh chỉnh đạt **91,27%**. Mức tăng so với Hybrid đã tinh chỉnh là **1,19 điểm phần trăm**, với khoảng tin cậy 95% **[−0,19; +2,56]**. Phép so sánh này đo kết quả của toàn cấu hình đồ thị và xếp hạng trên tập câu hỏi đó. Hơn nữa, so với Hybrid mặc định, **17 trong 19** lượt điều đúng được bổ sung vào top 10 vốn đã có trong tập ứng viên Hybrid. Vì vậy, bước xếp hạng là một phần quan trọng của kết quả. [Báo cáo thực nghiệm 400 câu](https://github.com/Minhnhat45/simple_legal_graphrag/blob/main/reports/natural_graph_20261121.md)

### Muốn đo riêng giá trị của bước duyệt thứ hai thì làm thế nào?

1. **Chọn cùng một pipeline** cho cả hai cấu hình. Cố định bản chụp đồ thị, bộ câu hỏi, nhãn chuẩn và kết quả Hybrid ban đầu của từng câu.
2. **Chạy hai lần với `depth=1` và `depth=2`.** Giữ cùng loại cạnh, bộ lọc, ngưỡng confidence, hàm xếp hạng, số seed và tổng ngân sách ứng viên. Như vậy, hai cấu hình có cùng số vị trí để cạnh tranh.
3. **Đo ở hai công đoạn.** Dùng *Candidate Recall* để biết bước hai có tìm thêm điều đúng không. Dùng *Recall@10* và tỷ lệ tìm đủ bằng chứng để biết các điều đó có đến được đầu ra người dùng nhìn thấy không.
4. **Đọc vết truy hồi của các câu thay đổi.** Với từng điều chuẩn mới vào top 10, xác định nó được phát hiện lần đầu ở độ sâu 2 hay vốn đã có trong tập Hybrid. Đồng thời đếm cả trường hợp bị mất điều đúng do ứng viên hai bước chiếm chỗ trong ngân sách cố định.
5. **So sánh ghép cặp theo câu hỏi**, báo cáo khoảng tin cậy của chênh lệch và độ trễ truy hồi. Khi đó bạn có thể nói cụ thể bước thứ hai giúp bao nhiêu câu, làm hụt bao nhiêu câu và tốn thêm bao nhiêu thời gian.

**Câu trả lời ngắn trước hội đồng:** “Kết quả 92,46% đến từ cấu hình mở rộng một bước trên danh sách kề dựng từ bản chụp SQLite, kết hợp xếp hạng lại. Để đánh giá BFS hai bước, em cần so sánh độ sâu 1 và 2 trong cùng pipeline, cố định đầu ra Hybrid và ngân sách, rồi kiểm tra những điều chuẩn thực sự được tìm thêm qua bước thứ hai.”