# Phản biện và kế hoạch nghiên cứu tiếp theo cho DHGCMDA

Ngày 30/11/2026. Hội đồng gồm ba phản biện AI làm việc độc lập về tái hiện, thống kê và kỹ thuật thực nghiệm. Bằng chứng được kiểm tra trên nhánh `research/track-p5-pretrain-2`, commit `08f72f1`. Phạm vi thực nghiệm gồm HMDD v2.0 và v3.2, hai bộ dữ liệu mà bài DHGCMDA báo cáo trong Bảng 3 và Bảng 4. [Các bộ dữ liệu và giao thức của bài báo](https://doi.org/10.1186/s12859-026-06436-w)

**Quyết định chung.** Đóng phần tái hiện v3.2 ở mức *chưa xác định được giao thức của tác giả từ hiện vật công khai*, sau một lần đóng gói kiểm chứng. Với phần nghiên cứu tiếp theo, câu hỏi chính là liệu điểm đồ thị có cung cấp thông tin về loại bằng chứng, trên cùng một cặp miRNA–bệnh, vượt phần đã giải thích bằng tần suất và hồi quy logistic hay không. Ưu tiên kiểm tra điều này trên điểm đã lưu, chuẩn hóa giao thức, rồi mới cấp ngân sách cho một giả thuyết cải thiện. Kết quả âm đủ điều kiện làm kết luận luận văn.

## Năng lực và giới hạn của bằng chứng

| Câu hỏi | Đánh giá của hội đồng | Cơ sở |
|---|---|---|
| Nhóm vận hành và kiểm tra lại được mô hình không? | Đủ cho mã phát hành v2.0 và các biến thể v3.2 đã khai báo. | Có mã khóa phiên bản, dự đoán theo fold, đối chứng, kiểm tra tensor và nhiều phép chấm độc lập. Các phân tích mới dưới đây dùng điểm ngoài mẫu. |
| Có tái hiện được kết quả bài báo không? | V2.0 khớp sát các số nhị phân của Bảng 4. V3.2 có bằng chứng tái hiện một phần. | Chia cặp, chia bộ ba, cách lấy mẫu chưa ghi nhận và cách gộp recall có thể dẫn đến các con số khác nhau. Còn thiếu định nghĩa thực thi hoặc hiện vật tác giả để phân biệt. |
| Có đủ năng lực đánh giá một cải tiến không? | Đủ để thiết kế và sàng lọc hồi cứu. | Có baseline mạnh, split ngoài/trong và điểm theo loại. Phải sửa nguồn trọng số lớp, xử lý cặp thiếu nhãn và lưu đủ hiện vật để tái kiểm tra trên máy khác. |
| Có thể tuyên bố ưu thế trên loại hiếm hoặc phát hiện liên hệ sinh học mới không? | Chưa đủ. | Điểm test đã được xem trong quá trình phát triển. HMDD ghi nhận dương tính có chọn lọc. Kết quả hiện có chỉ cho phép đánh giá xếp hạng các loại bằng chứng đã ghi nhận trong từng benchmark. |

### Bảng 3 và Bảng 4 giới hạn kết luận nào

- C1 CPU cho AUC 0,97389, AUPR 0,96717 và F1 0,92892. Ở Bảng 4 v2.0, sai lệch lớn nhất là 0,00699 khi giữ tiêu đề in và 0,00112 khi hoán đổi hai cột đầu. Cả hai đều đạt dung sai 0,01. C1 chấm sự tồn tại của **cặp**. Bài mô tả CV theo **bộ ba**. G2 xác nhận độ gần về số, chưa xác định giao thức hoặc lỗi in. [Khóa hiệu chuẩn](../paper_repro/evidence/cpu-plan/calibration_lock.json) · [Bài DHGCMDA](https://doi.org/10.1186/s12859-026-06436-w)
- Tensor v3.2 có 8.735 cặp và 11.748 nhãn. Theo quy ước mỗi cặp đoán một loại, cùng tử số là số lần trúng, micro-recall luôn nhỏ hơn hoặc bằng precision trong từng fold. Dòng DHGCMDA công bố P = 0,7915 và R = 0,9421. Với cách gộp một nhãn đích và tính macro-recall theo lớp, cận có điều kiện là 0,9123 trên phân hoạch 5 × 1.747 đã kiểm toán. Bản port thực tế chỉ chấm 5 × 1.571 = 7.855 cặp khác nhau. Phản biện tính lại cận cho chính phân hoạch này được 0,9121 với cùng giả định về precision và một nhãn thật mỗi cặp. Cần ghi mẫu số cạnh mỗi kết quả. [Bản chứng minh sửa đổi](../faithful_repro/independent_repro_forensics_20261119/JOINT_PR_THEOREM_REV_F1_1.md) · [Fold K*](../paper_repro/evidence/cpu-plan/v32-K_star-1234-cpu)
- Khi xét mọi ngưỡng trên điểm tồn tại đã lưu và lấy trung bình theo cách của evaluator, F1 tối đa của K* là 0,80968, của T* là 0,79522. Đổi ngưỡng trên chính hai bộ điểm này không thể đạt 0,8600 hoặc 0,8674. Việc xác minh một scorer, tập mẫu hoặc cấu hình khác của tác giả còn mở. [Kết quả CPU](../paper_repro/evidence/cpu-plan/THESIS_RESULTS.md)
- SPLD cung cấp đối chứng cho evaluator. Bài SPLD in 0,621637 / 0,462275 / 0,506836. Mã phục hồi trả precision, micro-recall và recall trung bình theo cặp. Dòng SPLD trong DHGCMDA in 0,6219 / 0,4624 / 0,5304, với số cuối khớp trung bình điều hòa của hai số đầu sau làm tròn. Ghi riêng công thức, con số và nguồn. Log thí nghiệm SPLD 100 vòng được sổ cũ dẫn về `/tmp`, nên chỉ coi là số ghi sổ đến khi có thể tái kiểm từ hiện vật. [Bài SPLD](https://doi.org/10.1093/bib/bbac390) · [Mã evaluator](../forensics/spld_recovered/SPLDHyperAWNTF/expriment.py) · [Sổ thí nghiệm](../forensics/REPRO_LEDGER.md)

### Kiểm định trực tiếp khả năng chọn loại

Hai phản biện chấm độc lập cả năm kênh trên các cặp dương test của bộ v3.2. Trong một cặp, so từng loại đã ghi nhận với từng loại còn chưa ghi. Cho 1 điểm nếu loại đã ghi xếp trên, ½ nếu hòa. Lấy trung bình trong từng cặp, rồi qua các cặp đủ điều kiện. Trong 8.735 cặp, 8.711 chấm được và 24 cặp đã ghi cả năm loại. Phép đo này loại ảnh hưởng của việc nhận ra cặp có liên kết. Một xác suất tồn tại dương nhân chung vào năm điểm sẽ giữ nguyên thứ tự.

| Phương pháp | Tỷ lệ xếp đúng trong cùng cặp |
|---|---:|
| Logistic với đặc trưng đếm và tương đồng | 0,8373 |
| Prior tần suất theo miRNA và bệnh | 0,8034 |
| SPLD | 0,7962 |
| Chỉ dùng tần suất chung của từng loại trong fit | 0,7518 |
| DHGCMDA đa nhãn | 0,7218 |
| DHGCMDA tinh giản | 0,7040 |
| DHGCMDA `clean` nhãn đơn | 0,5704 |

Logistic vượt DHGCMDA đa nhãn trong cả 15 tổ hợp fold–seed. Hiệu trung bình là **+0,1155**. Sau khi gộp ba giá trị ngoài mẫu của mỗi cặp, phân tích độ nhạy với 2.000 lần lấy mẫu lại theo cả miRNA và bệnh cho khoảng phân vị 95% **[+0,0950, +0,1344]** trên dự đoán đã lưu. Khoảng này chưa bao gồm biến thiên do huấn luyện lại. Tính AP riêng cho từng loại rồi lấy trung bình năm loại, trên cặp dương, logistic cũng dẫn 0,5008 so với 0,4465 của mô hình đa nhãn. Trên bài triplet U1X riêng biệt, khi chỉ so hai loại của đúng cùng cặp, logistic dẫn 0,8349 so với 0,7456. Phép chấm U1X chỉ bao phủ 23–41 cặp đủ điều kiện mỗi lượt lấy mẫu. [Các split và điểm cục bộ](../paper_repro/runs/cpu) · [Giao thức U1X](../faithful_repro/independent_v32_overnight_20261118/triplet_u1/RESULTS_CVTRIPLET_U1_5X3.md) · [Bootstrap theo thực thể](https://arxiv.org/abs/1106.2125)

**Điều chỉnh nhận định về epigenetics.** Trên 6.625 cặp chỉ có một nhãn, 140 cặp mang nhãn epigenetics. Qua ba lần mỗi cặp được test, mô hình `clean` đoán epigenetics 7.041 lần, trúng 307 lần. Logistic chỉ chọn 17 lần, trúng 9. Do đó recall 73,1% và 2,1% đi kèm độ chính xác của các lần chọn tương ứng **4,4% và 52,9%**. Các lượt đoán lặp qua seed. Khi xét toàn bộ cặp dương, có 403 cặp mang nhãn này. Nếu mỗi phương pháp được chọn đúng 5% cặp điểm cao nhất trong từng fold, logistic thu hồi được 31,3% bằng chứng, mô hình đa nhãn 29,8%, mô hình nhãn đơn 17,7%. AP trung bình theo fold tương ứng là 0,242, 0,231 và 0,115. Trong riêng nhóm đơn nhãn, AP của mô hình đa nhãn cao hơn logistic, 0,215 so với 0,115. Nhóm chỉ có một nhãn được xác định bằng nhãn chuẩn, nên kết quả này thích hợp để đặt giả thuyết. Mức 5% là phân tích hậu nghiệm. Khi so sánh phương pháp, cần khóa trước ngân sách lựa chọn trên từng benchmark. [Cách căn thứ tự loại](../paper_repro/prepare_v32.py) · [Điểm mô hình và baseline cục bộ](../paper_repro/runs/cpu)

### Hai vấn đề phải sửa trước khi gọi giao thức mới là sạch

1. Trong nhánh v3.2, trọng số lớp đang dùng trong loss xuất phát từ số đếm nhãn đơn trên **toàn bộ** 8.735 cặp. Việc che cạnh trong mỗi fold vẫn để lại thống kê biên của tập test trong huấn luyện. Chưa có phép đo độ lớn ảnh hưởng này. Riêng phép so sánh nhãn đơn và đa nhãn còn đồng thời đổi đầu vào cross-entropy, label smoothing và phép chuẩn hóa weighted loss. Chỉ có thể quy hiệu quả cho toàn bộ thay đổi đã thực hiện. [Chỗ dựng counts và port mã phát hành](../paper_repro/prepare_v32.py) · [Loss của các biến thể](../paper_repro/train_controls.py)
2. Trong **giao thức chia cặp của dự án trên v2.0**, có 5.430 cặp đã biết liên kết, trong đó 1.498 cặp có nhãn loại. Bộ chia đang lấy phần bù của tập có nhãn loại làm nguồn mẫu âm. Trong 1.498 cặp test được gọi là âm ở mỗi seed, có lần lượt **33, 19, 32** cặp đã biết có liên kết, theo seed 1234, 42, 2025. Cần tách ba trạng thái *có loại*, *có liên kết nhưng thiếu loại*, *chưa ghi nhận liên kết*. Giữ ảnh chụp lịch sử cho phần tái hiện. [Mã chia tập](../paper_repro/clean_protocol.py) · [Nhãn tồn tại v2.0](../v2.0_495m383D/all_mirna_disease_pairs.csv)

## Kế hoạch công việc và tiêu chí dừng

Thời gian dưới đây là ước lượng cho một người thực hiện trên checkout hiện tại. Các ngày công gồm triển khai và kiểm chứng. Chi phí CPU của thí nghiệm loss được ước lượng riêng theo log. Thứ tự ưu tiên là hoàn tất bước 1–3, đánh giá mức cải thiện nội bộ ở bước 4, rồi dùng bước 5 nếu luận văn cần giải thích cơ chế loss.

### 1. Đóng phần tái hiện

½–1 ngày · phụ trách tái hiện.

Gắn từng hàng Bảng 3–4 với phiên bản dữ liệu, số cặp/bộ ba, mẫu chưa ghi nhận, công thức AP hoặc PR-AUC, scorer, ngưỡng, cách gộp fold. Chạy lại fixture SPLD, người thứ hai đọc NPZ trực tiếp để kiểm cận và F1.

**Đầu ra.** Một bảng đối chiếu cùng lệnh kiểm và đầu ra đọc được trên máy khác. Mỗi hàng có một trạng thái về độ khớp số và một trạng thái riêng về độ khớp giao thức.

**Nghiệm thu.** C1 khớp số với hai cách gán cột như trên. K*/T* khớp lại trong sai số làm tròn, đúng 7.855 ID. Nếu còn thiếu scorer/folds tác giả, ghi rõ điểm chưa xác định và **đóng phần tái hiện**. Chỉ mở lại khi có hiện vật mới phân biệt được các giả thuyết.

### 2. Cố định dữ liệu và bằng chứng

1–2 ngày · kỹ sư dữ liệu.

Lập manifest hash cho ID, nhãn, thứ tự kênh, fold, mẫu chưa ghi nhận, điểm test/validation và mã chấm. Phân biệt file trong Git với file chỉ có trên máy, đặc biệt `paper_repro/runs/cpu` bị bỏ qua bởi Git. Lưu gói điểm tối thiểu có thể truy xuất và kiểm hash từ thư mục sạch. Đối chiếu phạm vi GIP, MISIM và bốn view theo từng pipeline.

**Đầu ra.** Manifest, gói điểm dùng lại được và bảng ba trạng thái nhãn của v2.0. Mỗi view có nguồn, thứ tự ID, mức độ phụ thuộc nhãn, độ phủ.

**Nghiệm thu.** Tái lập bảng xếp hạng trên 8.711 cặp từ gói điểm, xác nhận 24 cặp loại trừ và đúng thứ tự kênh. Kiểm v2.0 phải tìm lại 33/19/32 trong giao thức cũ, và 0 cặp dương đã biết trong mẫu chưa ghi nhận của giao thức mới.

### 3. Sửa giao thức nghiên cứu và khóa bài toán

1 ngày · phụ trách phương pháp và thống kê.

Với câu hỏi phân loại, giữ test trên cặp có liên kết mà mọi loại bị che khi fit. Tính trọng số, prior, GIP và mọi đặc trưng phụ thuộc nhãn chỉ từ fit. Đảo nhãn ngoài fit khi cố định split và nguồn ngoài, kiểm lại hash các đầu vào huấn luyện. Báo riêng chức năng tồn tại.

**Đầu ra.** Đặc tả một trang gồm quần thể, đối chứng, chỉ số, đơn vị tính độ bất định, ngưỡng trên validation và cách xử lý hòa. Có fixture một nhãn, đa nhãn, đủ năm nhãn, đồng điểm, nhãn bị che.

**Nghiệm thu.** Thay nhãn test không làm đổi trọng số, đồ thị, đặc trưng hay tham số lựa chọn. Logistic và mô hình dùng cùng danh sách ứng viên. Mọi số từ các outer fold từng xem mang nhãn *hồi cứu*.

### 4. Kiểm một giả thuyết bổ sung giá trị

1–2 ngày nếu đủ điểm validation · phụ trách mô hình.

So logistic đã hiệu chuẩn và logistic được bổ sung điểm đồ thị. Chỉ thêm **một hệ số phối hợp**. Khóa phép biến đổi thang điểm, cùng thủ tục hiệu chuẩn và ngân sách cho hai bên. Đối với sàng lọc hồi cứu, dùng điểm validation đã lưu hoặc sinh lại từ checkpoint khớp hash. Chọn hệ số trên validation, lưu trước khi chấm. Các checkpoint cũ dùng số đếm lớp toàn tập chỉ phục vụ sàng lọc. Nếu có tín hiệu, phải huấn luyện lại ứng viên với thống kê chỉ từ fit theo bước 3, khóa mô hình và so lại với logistic trên cùng phân hoạch của benchmark đang xét.

**Đầu ra.** Bảng chênh lệch ghép cặp, cả năm loại, lượng bằng chứng thu hồi ở cùng ngân sách, độ nhạy khi bỏ từng bệnh có nhiều nhãn hiếm. Có prior toàn cục và prior theo thực thể.

**Nghiệm thu.** Chỉ số chính cho nghiên cứu xếp loại là concordance trung bình theo cặp. Mốc sàng lọc đề xuất là tăng ít nhất **0,01 tuyệt đối** so với logistic, tương đương thêm một so sánh loại đúng trên 100 so sánh có trọng số theo cặp. Báo kèm macro-AP và kết quả theo loại. Nếu không đạt, kết luận chưa thấy giá trị bổ sung trên benchmark rồi dừng phát triển mô hình theo giả thuyết này. Nếu đạt, báo mức cải thiện và độ bất định trên đúng bộ dữ liệu và giao thức đã đánh giá. Các chỉ số bổ sung của dự án được ghi riêng với chỉ số Bảng 3 và Bảng 4.

### 5. Giải thích cơ chế loss nếu luận văn cần

Nhánh tùy chọn · phụ trách mô hình.

Hai trục là nhãn đơn/đa nhãn chuẩn hóa và xác suất làm logits/logits trước softmax. Giữ nhiệt độ, smoothing, trọng số fit, mẫu số weighted loss, hệ số các loss khác, optimizer, seed và chọn checkpoint đồng nhất. Kiểm giá trị loss **và gradient** trên fixture trước khi huấn luyện.

**Đầu ra.** Ma trận 2 × 2 với hai hiệu ứng chính và tương tác. Báo chênh lệch trên cùng fold, đủ cấu hình để tái chạy.

**Nghiệm thu.** Pilot bốn ô trên một fold chỉ xác nhận triển khai và chi phí. Log hiện có khoảng 26 phút mỗi ô 650 epoch, tức khoảng **1 giờ 45 phút** cho pilot, **8 giờ 50 phút** cho 5 fold × 4 ô, chưa kể I/O. Chỉ mở rộng khi cả bốn đường tính đạt fixture và câu hỏi cơ chế vẫn là mục tiêu của luận văn.

Mốc 0,01 ở bước 4 dùng để quyết định có tiếp tục đầu tư cho phương pháp hay không. Khi báo chênh lệch nội bộ, ghi rõ phiên bản HMDD, cách chia fold và độ bất định ghép cặp. Ba seed dùng lại cùng dữ liệu. Năm lần lấy mẫu chưa ghi nhận trong U1X dùng lại mô hình. [Phụ thuộc giữa các fold](https://www.jmlr.org/papers/v5/grandvalet04a.html)

## Những hướng đã cân nhắc

- **Thay view bệnh trong K*.** Bản port lặp D_MESH cho hai đầu vào bệnh. Repo đã có FunSim, ID căn chỉnh và 30 lượt U1 dùng bốn view ở một pipeline khác. Nếu cần đo riêng vai trò của view bệnh trong K*, thay duy nhất D_SSM2 bằng FunSim, giữ fold, seed, ba input còn lại và mọi tiền xử lý. Kết quả đo ảnh hưởng của phép thay này. Giá trị thấp đối với việc xác định scorer của tác giả, nên không xếp vào đường thực hiện chính. [Nguồn bốn view](../faithful_repro/track_p5/P8_1_BUNDLED_FEATURE_LINEAGE.md) · [Các lượt bốn view đã thực hiện](../faithful_repro/independent_v32_outer_refit_20261117/REPORT.md)
- **Mở rộng kiến trúc hoặc chạy lại U1X.** Trên bộ ba, U1X đạt AUROC 0,8548 so với 0,9191 của logistic với cùng quy tắc chọn nguồn mẫu chưa ghi nhận. Trên cặp, cả kết quả xếp đủ năm loại và phân tích theo ngân sách cũng khuyến khích thử một bổ sung nhỏ trước. Chỉ mở lại kiến trúc khi xác định được nhóm lỗi, đối chứng và dự đoán có thể bác bỏ. [Kiểm toán U1X](../faithful_repro/independent_v32_overnight_20261118/triplet_u1/CVTRIPLET_U1X_FINAL_AUDIT.md)
- **Đánh giá trên bệnh hoặc miRNA chưa thấy.** Track N đã có split và baseline cho cold-start. Có thể tận dụng nếu câu hỏi luận văn chuyển sang khái quát cho thực thể mới. Nên chọn một câu hỏi chính trước khi mở rộng phạm vi. [Quyết định Track N](../faithful_repro/track_n/G5_OWNER_DECISION.md)

**Mốc báo cáo đầu tiên** là hoàn tất bước 1–3 với gói bằng chứng dùng được từ một checkout mới, bảng trạng thái cho hai bảng của bài báo, và đặc tả đã ký ngày cho phép thử so với logistic. Khi đó luận văn có thể bảo vệ phần tái hiện độc lập với việc phương pháp mới có thắng hay không.
