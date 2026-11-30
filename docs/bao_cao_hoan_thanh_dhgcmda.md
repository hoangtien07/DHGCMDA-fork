# Báo cáo hoàn thành DHGCMDA

Cập nhật 15:15 (UTC+07), 30/11/2026 · Nhánh `research/track-p5-pretrain-2` · Mốc lịch sử `08f72f1` · HMDD v2.0 và HMDD v3.2 MDAv3.2-3.

**Kết luận.** Bảng 4 v2.0 gần về số trong cả hai cách đọc tiêu đề AUC/AUPR. Bảng 3 và Bảng 4 được tái hiện một phần vì còn thiếu hiện vật xác định scorer và phân hoạch của tác giả. Trên v3.2, phép sàng lọc hồi cứu cho thấy bổ sung điểm đồ thị nâng concordance từ **0,83727 lên 0,83821**, tăng **0,00093**, với khoảng bootstrap ghép cặp 95% **[−0,00010; +0,00218]**. Mức tăng thấp hơn mốc **+0,01**. Dừng phép thử kết hợp này. [Kế hoạch](ke_hoach_sau_phan_bien_dhgcmda.md) · [Bài DHGCMDA](https://doi.org/10.1186/s12859-026-06436-w)

## 1. Chốt tái hiện Bảng 3 và Bảng 4

Bảng dưới ghi **số công bố** và **số chấm lại từ dự đoán CPU đã lưu**. Thứ tự ở Bảng 3 là P/R/F1. Thứ tự ở Bảng 4 là AUC/AUPR/F1. Các so sánh Bảng 4 dùng tiêu đề in, trừ hàng ghi rõ hoán đổi. AP của đối chứng dùng tổng bước nhảy recall nhân precision. AUPR của C1/K*/T* là diện tích hình thang. [Bảng gốc](../_pdf_text/p28.txt) · [Số chấm lại và mẫu số từng fold](../paper_repro/evidence/post-review/rescore.json)

| Bảng / phiên bản | Điểm công bố | Điểm chấm lại | Độ gần về số | Mức khớp giao thức |
|---|---|---|---|---|
| 3 / v2.0 DHGCMDA | 0,5842 / 0,6341 / 0,5970 | C1 Top-1 scalar 0,50896 / 0,60245 / 0,55145. C2 0,55597 / 0,62520 / 0,58840 | C1 lệch rõ ở P và F1. C2 sát hơn | Cùng đơn vị cặp. Chưa có fold và evaluator thực tế của tác giả. Mã phát hành chấm một loại đã gộp trên mỗi cặp |
| 4 / v2.0 DHGCMDA, đọc tiêu đề in | 0,9669 / 0,9738 / 0,9278 | C1 tồn tại 0,97389 / 0,96717 / 0,92892 | Sai lệch tuyệt đối lớn nhất 0,00699 | Mã chấm cặp. Bài mô tả bộ ba |
| 4 / v2.0 DHGCMDA, đổi cách gán hai cột | 0,9738 / 0,9669 / 0,9278 | C1 như trên | Sai lệch tuyệt đối lớn nhất 0,00112 | Giả thuyết gán cột. Dung sai 0,01 chấp nhận cả hai cách đọc |
| 3 / v3.2 DHGCMDA | 0,7915 / 0,9421 / 0,8600 | K* Top-1 scalar 0,27715 / 0,43216 / 0,33712. T* 0,32438 / 0,45530 / 0,37869. T* tồn tại 0,76082 / 0,83427 / 0,79522 | Cả Top-1 lẫn cách đọc tồn tại đều lệch rõ | Top-1 của port mở rộng 5 loại. Thử cách đọc tồn tại dùng giả thuyết khác về chỉ số |
| 4 / v3.2 DHGCMDA | 0,9181 / 0,9271 / 0,8674 | K* tồn tại 0,88612 / 0,88926 / 0,80968. T* 0,87131 / 0,87547 / 0,79522 | K* lệch F1 0,05772 dù đọc hai cột theo cách nào | Cặp và bộ ba là hai đơn vị chấm khác nhau |
| 3 / v2.0 SPLD | 0,5050 / 0,4506 / 0,4762 | Đối chứng cặp 0,58745 / 0,52425 / 0,55404 | Lệch | Cùng đơn vị cặp. Split, mẫu fit và cấu hình tensor của đối chứng được dự án khóa riêng |
| 3 / v3.2 SPLD | 0,6219 / 0,4624 / 0,5304 | Đối chứng cặp 0,61294 / 0,45575 / 0,52276 | Chênh tuyệt đối từng số dưới 0,01 | Chưa xác nhận split và cấu hình tác giả |
| 4 / v2.0 SPLD | 0,9091 / 0,9253 / 0,8584 | Đối chứng tồn tại 0,89703 / 0,91605 AP / 0,82913 | Chênh F1 0,02927 | Cặp, AP và ngưỡng validation trong đối chứng |
| 4 / v3.2 SPLD | 0,9102 / 0,9126 / 0,8395 | Đối chứng tồn tại 0,86221 / 0,87313 AP / 0,78858 | Lệch | Cùng khác biệt giao thức như SPLD v2.0 |

Các hàng MRFGMDA, NMCMDA, TFLP, KBLTDARD và TDRC trong hai bảng có số tham chiếu trong [bản trích bảng](../_pdf_text/p28.txt). Trạng thái của từng hàng này là chưa đối chiếu độ gần và chưa xác minh giao thức tác giả. Phép chốt từ dự đoán chỉ gồm các hiện vật C1, C2, K*, T* và SPLD. Kết quả TDRC trên split dự án thuộc loạt đối chứng lịch sử riêng. [Sổ kết quả CPU](../paper_repro/evidence/cpu-plan/THESIS_RESULTS.md)

| Hiện vật CPU | Chia fold và số mẫu thực chấm | Mẫu chưa ghi nhận | Chỉ số và gộp |
|---|---|---|---|
| C1, C2 | Shuffle cặp riêng theo trạng thái với seed nội bộ 0. Lấy 9 khối đầu, chia 5 fold. Tổng 1.340 cặp có loại, 268/fold. Pool chưa ghi nhận 33.854/fold | Lấy từ phần bù của cặp có loại. Mỗi fold lấy 268 từ pool, lặp 5 seed 0–4 | Tồn tại lấy kênh 0, AUC và PR-AUC hình thang, F1 chọn ngưỡng trên test. Trung bình 5 lượt lấy mẫu rồi 5 fold. Top-1 chọn argmax kênh loại, P = số trúng/cặp, R = trung bình recall lớp có mẫu, F1 điều hòa trong fold rồi trung bình fold |
| K*, T* | Cùng cách chia, 1.571 dương và pool 18.475/fold. Mỗi run có đúng **7.855 ID dương khác nhau** trong 8.735 cặp. 880 cặp không xuất hiện trong năm test fold này | 1.571 cặp từ pool mỗi lượt, 5 seed 0–4. Phần bù của hợp nhãn loại | Nhị phân như C1. Top-1 dùng 5 loại, nhãn scalar lấy kênh dương có ID lớn nhất. Evaluator phát hành 4 loại bỏ qua vector 6 cột. Chấm lại bằng scorer 5 loại |
| SPLD đối chứng | Chia 5 outer fold theo cặp, 3 seed, giữ validation trong outer train. Mỗi seed chấm đủ 1.498 dương v2.0 hoặc 8.735 dương v3.2. Tồn tại chấm thêm cùng số cặp chưa ghi nhận | Mỗi seed lấy một ngân hàng 1:1 trước KFold từ phần bù của tập có loại. v2.0 còn lỗi lịch sử nêu ở mục 3 | Top-1 lấy loại cuối theo `argsort`. P = số cặp trúng/cặp, micro-R = số trúng/tổng nhãn, recall theo cặp = trung bình số trúng chia số nhãn của mỗi cặp. F1 điều hòa của P và micro-R trong từng fold. Tồn tại lấy max điểm loại, AP bậc thang, ngưỡng max F1 chọn trên validation. Trung bình đều 15 fold–seed |

- Bài DHGCMDA mô tả CV-type chia cặp có liên kết và CV-triplet chia bộ ba dương thành năm phần, với số bộ ba chưa ghi nhận được lấy ngẫu nhiên bằng số dương trên test. Hiện thiếu danh sách fold và mẫu chưa ghi nhận, bảng dự đoán ID–loại, scorer thực thi và quy tắc gộp đã tạo bảng của tác giả. Việc chấm hết ngưỡng từ điểm tồn tại đã lưu cho F1 tối đa trung bình K* **0,80968**, T* **0,79522**. Đổi ngưỡng theo evaluator này không thể đạt 0,8600 hay 0,8674. [Bài DHGCMDA](https://doi.org/10.1186/s12859-026-06436-w)
- Nếu dự đoán đúng một loại mỗi cặp, micro-recall ≤ precision vì số nhãn thật ít nhất bằng số cặp. Với một nhãn đích scalar, macro-recall theo lớp và precision gộp đều qua các fold bằng nhau, cận nới lỏng là **0,91210** trên 5 × 1.571 cặp của cả K* và T*. Phân hoạch tham chiếu độc lập 5 × 1.747 cho **0,91231**. Cận dùng hỗ trợ đa nhãn lớn nhất theo fold để nới lỏng phân bổ lỗi. Hai cận đều có điều kiện theo phân hoạch và định nghĩa chỉ số. [Chứng minh](../faithful_repro/independent_repro_forensics_20261119/JOINT_PR_THEOREM_REV_F1_1.md)
- Bài SPLD báo 0,621637 / 0,462275 / 0,506836 trên v3.2. Mã phục hồi trả P, micro-R và recall theo cặp ở vị trí thứ ba. Fixture chạy lại chính vòng evaluator với dự đoán cố định, kiểm ba mẫu số. Hàng SPLD trong bài DHGCMDA cho 0,6219 / 0,4624 / 0,5304, trong đó 0,5304 là trung bình điều hòa của hai số đầu sau làm tròn. Log 100 vòng trong `/tmp` chỉ còn số ghi sổ. [Bài SPLD](https://academic.oup.com/view-large/400964239) · [Evaluator phục hồi](../forensics/spld_recovered/SPLDHyperAWNTF/expriment.py) · [Sổ](../forensics/REPRO_LEDGER.md)

Chiến lược cũ từng suy đoán Bảng 4 là chỉ số cặp và hai cột bị đảo. Báo cáo K* trên GPU ghi T* còn chạy tại thời điểm viết. Bộ NPZ và completion CPU về sau đã đủ cho K* và T*, với 650 bước/fold. Kế hoạch sau phản biện thay thế đề xuất chạy lại pipeline. Chỉ mở lại tái hiện khi có hiện vật giúp phân biệt cách hiểu về scorer hoặc phân hoạch. [Chiến lược cũ](strategy_thesis_dhgcmda.md) · [Mốc K* cũ](../paper_repro/RESULTS_K_STAR.md) · [Kết quả CPU sau cùng](../paper_repro/evidence/cpu-plan/THESIS_RESULTS.md)

## 2. Bằng chứng và nguồn đặc trưng

Gói [post-review](../paper_repro/evidence/post-review) lưu ID và tên thực thể theo hàng/cột gốc, thứ tự kênh, tensor nhãn, split và điểm cần dùng. Chỉ số ID bắt đầu từ 0. NPZ v3.2 theo thứ tự circulation, epigenetics, target, genetics, tissue. Nguồn SPLD dùng thứ tự genetics, epigenetics, circulation, target, tissue. [Manifest](../paper_repro/evidence/post-review/manifest.json) có hai danh mục SHA-256. `files` kiểm nội dung cần cho chạy lại từ checkout. `sources` ghi cả checkpoint, điểm gốc và split ở `paper_repro/runs/cpu` vốn chỉ có trên máy này. Điểm validation đồ thị được trích trực tiếp sau khi kiểm hash checkpoint và split. Các dự đoán lớn của C1/K*/T* được dùng qua bản Git lịch sử sẵn có. Cả thứ tự ID test, độ phủ cặp theo seed và hash đều được kiểm khi chấm.

| Pipeline | Bốn view và mức phụ thuộc nhãn | Độ phủ theo thứ tự ID benchmark |
|---|---|---|
| C1/C2 v2.0 | `M_GSM` khớp GIP từ **5.430 liên kết toàn tập** sai lệch tối đa 4,5 × 10⁻¹⁶. `M_FSM` là tương đồng chức năng đóng gói, có nguồn gốc từ liên kết. `D_SSM1` và `D_SSM2` đóng gói, lần lượt được mã gọi là ngữ nghĩa và đặc trưng bệnh–gen. Phiên bản và phép dựng upstream chưa được xác thực đầy đủ | Số thực thể có điểm ngoài đường chéo khác 0 lần lượt 495/495, 255/495, 348/383, 352/383 |
| K*/T* v3.2 | GIP miRNA dựng trên hợp nhị phân toàn tập. `M_MISIM` có nguồn gốc liên kết. Cả hai view bệnh dùng cùng `D_MESH`, ngữ nghĩa theo họ phương pháp, thiếu công thức/phiên bản upstream của bản đóng gói. Port còn đưa ma trận liên kết toàn tập vào đầu vào | Hai ma trận miRNA phủ 411/411. `D_MESH` có giá trị ngoài đường chéo khác 0 ở 271/271 hàng. Con số 262/271 của báo cáo nguồn thuộc bản MeSH dựng độc lập |
| Logistic, SPLD đối chứng | Dùng tương đồng chức năng miRNA từ tập bệnh trong fit và `D_MESH` ở v3.2 hoặc `D_SSM1` ở v2.0. Đối chiếu SPLD phục hồi dùng GIP từ fit để lấp ô tương đồng trống và mã gốc dùng tập fit khác | Các ma trận cùng không gian ID của mỗi benchmark. Độ phủ của view chức năng fit thay đổi theo fold |
| Đồ thị fit-only v3.2 | GIP miRNA, tương đồng chức năng theo tập bệnh fit, GIP bệnh, `D_MESH`. Ba view đầu phụ thuộc nhãn fit. Ma trận liên kết và trọng số lớp cũng lấy từ fit | Hai view miRNA 411 × 411, hai view bệnh 271 × 271. Các hash theo fold được lưu trong kiểm toán |
| Pipeline bốn view U1 trước đây | Dựng tương đồng trình tự miRBase và FunSim bệnh từ CTD/HumanNet. Hai view còn lại là MISIM nguồn liên kết và `D_MESH` đóng gói. FunSim thuộc pipeline riêng | Căn ID cùng bộ 411 × 271. FunSim có 35,5% ô ngoài đường chéo bằng 0. K* vẫn dùng bản sao `D_MESH` |

Các nguồn và giới hạn truy xuất view được ghi trong hồ sơ [bốn view](../faithful_repro/track_p5/P8_1_BUNDLED_FEATURE_LINEAGE.md) và [port](../paper_repro/PORT_DIFF.md). Các con số phủ ở đây dùng định nghĩa có ít nhất một điểm khác 0 ngoài đường chéo.

| Chấm lại hồi cứu v3.2 | Concordance trong cặp | Macro-AP |
|---|---:|---:|
| Logistic | 0,8373 | 0,5008 |
| Prior theo thực thể | 0,8034 | 0,4686 |
| SPLD | 0,7962 | 0,4247 |
| Prior toàn cục từ fit | 0,7518 | 0,2690 |
| DHGCMDA đa nhãn | 0,7218 | 0,4465 |
| DHGCMDA tinh giản | 0,7040 | 0,4178 |
| DHGCMDA `clean` nhãn đơn | 0,5704 | 0,3801 |

Trong 8.735 ID dương duy nhất, 24 cặp đã ghi đủ năm loại và **8.711 cặp** có so sánh hợp lệ. Gộp qua cả ba seed có 26.133 lượt chấm dùng cho concordance. Logistic vượt đồ thị đa nhãn trong cả 15 lượt fold–seed. Chênh +0,11547 có khoảng bootstrap tính lại [+0,09488; +0,13613] với seed lấy mẫu lại đã khóa ở đợt này. Khoảng trong kế hoạch là số lịch sử. Mọi khoảng ở đây mô tả bất định theo ID trên điểm ngoài mẫu đã lưu, chưa tính biến thiên do fit lại.

## 3. Giao thức sửa

| HMDD v2.0 | Số cặp |
|---|---:|
| Có liên kết và có nhãn loại | 1.498 |
| Có liên kết và thiếu nhãn loại | 3.932 |
| Chưa ghi nhận liên kết | 184.155 |

Ba ngân hàng test lịch sử có **33 / 19 / 32** cặp đã biết liên kết bị gọi là âm theo seed 1234 / 42 / 2025. Bản mới có **0 / 0 / 0**. Kiểm toàn bộ fit, validation, test cho cả 15 split xác nhận ngân hàng mới chỉ lấy từ phần bù của các liên kết đã biết, giữ số mẫu, các ID dương, tính duy nhất và tính nhất quán của ID thay thế giữa các fold. Hai tập C1/K*/T* lịch sử và đối chứng SPLD tiếp tục dùng ảnh chụp tương ứng của chúng. [Giao thức](../paper_repro/evidence/post-review/PROTOCOL.md) · [Kiểm toán](../paper_repro/evidence/post-review/protocol-audit.json) · [Split sửa](../paper_repro/evidence/post-review/v20-corrected-splits.npz)

Với v3.2, cố định split và MeSH rồi lật toàn bộ nhãn ngoài fit ở từng fold. Hash của mask, association cho graph, trọng số lớp effective-number, GIP, view chức năng, số đếm, prior và đặc trưng logistic đều giữ nguyên trên **15/15** fold. Xoay nhãn trong fit làm đổi trọng số lớp và giữ GIP nhị phân. Một kiểm tra riêng lật nhãn test của từng fold, giữ validation, và xác nhận hệ số phối hợp cũng như tham số hiệu chuẩn giữ nguyên. Giao thức fit-only mới có đường vào `fit-only-multilabel` cho mô hình đồ thị, với loss đa nhãn lấy trọng số từ số lần loại xuất hiện trong fit. Bài toán tồn tại dùng các điểm và mẫu số riêng ở mục 1.

## 4. Thí nghiệm phối hợp mới trên điểm hồi cứu

Khóa giao thức và lưu lựa chọn trên validation trước lệnh chấm outer test. Validation chọn α = 0 ở 6 fold, 0,05 ở 6 fold, 0,10 ở 3 fold. Cả hai mô hình dùng chung danh sách ứng viên và cùng ngân sách hiệu chuẩn. Chấm thứ hạng trên điểm trước sigmoid đơn điệu để tránh tạo hòa do làm tròn. Brier kiểm xác suất sau hiệu chuẩn, lần lượt **0,14484** và **0,14410**. [Giao thức](../paper_repro/evidence/post-review/PROTOCOL.md) · [Tham số khóa](../paper_repro/evidence/post-review/selection.json) · [Kết quả từng fold](../paper_repro/evidence/post-review/screen.json)

| Chỉ số | Logistic hiệu chuẩn | Logistic + đồ thị | Chênh lệch |
|---|---:|---:|---:|
| Concordance trong cặp | 0,83727 | 0,83821 | +0,00093 |
| Macro-AP | 0,50084 | 0,50530 | +0,00447 |

| Loại | AP logistic | AP phối hợp | Bằng chứng thu hồi tại 5%, logistic → phối hợp |
|---|---:|---:|---:|
| Circulation | 0,5337 | 0,5418 | 943 → 944 (13,71% → 13,72%) |
| Epigenetics | 0,2419 | 0,2482 | 378 → 387 (31,27% → 32,01%) |
| Target | 0,7082 | 0,7086 | 1.171 → 1.169 (9,77% → 9,75%) |
| Genetics | 0,3538 | 0,3559 | 615 → 623 (17,75% → 17,98%) |
| Tissue | 0,6666 | 0,6719 | 1.080 → 1.091 (9,23% → 9,32%) |

Ngân sách là 88 cặp mỗi loại mỗi fold. Các lượt thu hồi cộng qua ba seed. Khi lần lượt bỏ Breast Neoplasms, Carcinoma Hepatocellular, Colorectal Carcinoma, Ovarian Neoplasms và Prostate Neoplasms, chênh chính nằm trong [+0,00088; +0,00103]. Mức tăng được đánh giá trên MDAv3.2-3, với các test từng được xem và checkpoint đồ thị sử dụng thống kê lớp toàn tập. Do dưới mốc đã khóa, dừng phép thử trước bước huấn luyện lại ứng viên fit-only. Kết quả chỉ giới hạn ở phép phối hợp một hệ số trên benchmark này.

## 5. Loss 2 × 2 và trạng thái

Bỏ nhánh tùy chọn. Chênh lệch lịch sử giữa bản đa nhãn và nhãn đơn gộp nhiều thay đổi trong loss. Sàng lọc đã trả lời câu hỏi chính về giá trị bổ sung và không đặt ra câu hỏi cơ chế cụ thể cần bốn nhánh loss để bảo vệ kết luận. Chưa có số đo hiệu ứng riêng của mục tiêu đa nhãn hay của thang logits.

| Bước | Trạng thái |
|---|---|
| 1. Tái hiện | Đã chốt tái hiện một phần. Chấm lại 20 fold DHGCMDA và 30 fold–seed SPLD |
| 2. Bằng chứng | Đã xuất và kiểm SHA-256, chấm từ cây Git sạch |
| 3. Giao thức | Đã dựng 15 split sửa v2.0 và kiểm 15/15 fold fit-only v3.2 |
| 4. Phối hợp | Đã chấm 15/15 fold–seed, dưới mốc tiếp tục |
| 5. Loss 2 × 2 | Bỏ theo tiêu chí khoa học |

Các lượt chấm và kiểm toán hoàn tất ngày 30/11/2026. Không phát sinh job dài cần chu kỳ theo dõi 30 phút. Trạng thái cuối và chi tiết từng fold nằm trong `rescore.json`, `protocol-audit.json` và `screen.json`. Các bước tái lập từ checkout sạch nằm trong [README bằng chứng](../paper_repro/evidence/post-review/README.md).
