# DHGCMDA · Kết quả kiểm lại Bảng 1–6 từ Git

**Tái hiện một phần trên HMDD v2.0 và v3.2.** Các tệp điểm cho phép tính lại kết quả của những lượt chạy độc lập. Thiếu liên kết từ các lượt chạy này đến đầu vào, phân hoạch và scorer thực tế của tác giả. Số đo bên dưới dùng thứ tự cột của bản xuất bản cuối. [Bài báo](https://doi.org/10.1186/s12859-026-06436-w)

**Lưu ý về tên loại v2.0.** Bảng tổng hợp và các phép tính ban đầu bên dưới dùng tên kênh của release. Đối chiếu với HMDD cũ cho bằng chứng rằng mã 3 thiên về genetics và mã 4 thiên về target, ngược với tên trong release và phân bố công bố. Khi diễn giải sinh học hoặc trích cận Bảng 5–6 cần ghi rõ cách đọc. [Đối chiếu theo tên và kết quả chấm lại](#doi-chieu-kenh-v20)

| Bảng | HMDD v2.0 | HMDD v3.2 | Phạm vi kết luận |
|---|---|---|---|
| 1–2 · dữ liệu | 495 miRNA, 383 bệnh, 1.679 bộ ba trên 1.498 cặp. Số bộ ba genetics / epigenetics / circulation / target là 681 / 199 / 443 / 356. | 411 miRNA, 271 bệnh, 11.748 bộ ba trên 8.735 cặp. Cùng thứ tự và thêm tissue cuối cho 1.155 / 403 / 2.293 / 3.997 / 3.900. | Khớp thống kê công bố trên dữ liệu release v2.0 và tensor SPLD v3.2 đã căn thứ tự kênh. Nguồn và thứ tự ID của lượt công bố v3.2 vẫn chưa được xác minh. |
| 3 · loại liên kết theo cặp | C1 đủ 1.498 cặp đạt P/R/F1 0,51404 / 0,59609 / 0,55179, trong dung sai 0,1 của cả ba ô. | K* / T* trên 7.855 cặp cho macro-recall 0,43216 / 0,45530, dưới số công bố 0,9421. | Đã kiểm ảnh hưởng của scorer, thứ tự gộp và mẫu số. Riêng C1 dùng graph chứa nhãn test. [Chấm từng fold](../paper_repro/evidence/table3-v20-coverage/scorers.md) · [Chấm sau gộp](../paper_repro/evidence/table3-v20-coverage/pooled.md) |
| 4 · xếp hạng bộ ba | Mô hình phát hành đạt AUPR/AUC/F1 0,91027 / 0,92175 / 0,85570. R4 đạt 0,92053 / 0,92475 / 0,84823. Paper ghi 0,9738 / 0,9669 / 0,9278. [Chi tiết năm fold](#release-triplet-v20-cv) | Bản chuyển năm loại đạt AUPR/AUC/F1 0,83774 / 0,84608 / 0,76833 trên mẫu âm TDRC; trên mẫu âm R4 đạt 0,83922 / 0,84611 / 0,76798. R4 đa nhãn đạt 0,87412 / 0,88167 / 0,80665 trên mẫu âm R4. Paper ghi 0,9271 / 0,9181 / 0,8674. [Kết quả từng fold](../paper_repro/evidence/table4-v32/native-triplet-cv.json) | Cả ba chỉ số ở mỗi phiên bản nằm trong dung sai 0,1 trên CV bộ ba của dự án. F1 v3.2 chỉ vượt biên dưới 0,00093 trên mẫu âm TDRC. Fold, bốn view và ngưỡng của lượt công bố vẫn chưa xác định. |
| 5–6 · xếp hạng theo bệnh trên v2.0 | Bảng 5 trùng 1/15 tên và 0/15 tổ hợp miRNA–loại. Bảng 6 trùng 0/15 tên. | Bài đánh giá hai ca bệnh trên v2.0. | Ba mặt nạ ứng viên × hai quy tắc xếp hạng cho cùng số trùng trên tensor lưu. Một tên của Bảng 5 thiếu trong từ điển v2.0. Cần checkpoint hoặc điểm và mặt nạ theo bệnh để nhận diện lượt công bố. [Sổ đối chiếu 30 dòng](../paper_repro/evidence/release-reproduction/case-ledger.csv) |

**Cập nhật cho Bảng 4 v3.2.** Hàng tổng hợp trên ghi kết quả của bản chuyển năm loại ban đầu. Ở cấu hình dùng nhãn scalar, đếm trọng số từ đủ nhãn train và lấy âm huấn luyện chỉ dựa vào train, AUPR/AUC/F1 trên phân hoạch 42 là **0,88777 / 0,89042 / 0,81378**. Đây là trung bình theo fold trên mẫu âm TDRC 1:1, với checkpoint và ngưỡng chọn trên validation. Khoảng cách đến ba ô công bố lần lượt là 0,03933 / 0,02768 / 0,05362. [Điểm theo hai cách gộp](../paper_repro/evidence/table4-pooled-folds.json)

## Tái kiểm

### Kết luận dùng khi trích Bảng 3 HMDD v3.2

| Nhãn dùng để chấm | Bằng chứng kiểm được | Giới hạn khi diễn giải |
|---|---|---|
| Giữ mọi nhãn thật của cặp, mỗi cặp dự đoán một loại | Trên tensor SPLD gồm 8.735 cặp, macro-recall không vượt 0,93101 với bất kỳ cách chia năm fold bằng nhau nào. Với 15 fold đã lưu, trung bình cận đạt được là 0,82649. | Điều này loại số công bố 0,9421 dưới các giả thiết trên. Một phân hoạch dựng theo nhãn vẫn có thể đạt đồng thời dung sai 0,1 cho cả ba chỉ số. |
| Giữ đúng một nhãn thật của cặp | Trên đúng 7.855 cặp của K*/T*, một bộ dự đoán dựng từ nhãn cho P/R/F1 bằng 0,791458 / 0,942141 / 0,859979 nếu lấy điều hòa macro-P và macro-R trong từng fold. Khi áp cùng quy tắc cho dự đoán thật, macro-R của K* và T* lần lượt là 0,43216 và 0,45530. | Có thể khớp số công bố sau làm tròn bằng một bộ đếm giả định. Chưa xác định được tác giả dùng bộ nhãn, dự đoán hoặc quy tắc gộp nào. |

Vì vậy, kết luận cho luận văn là **tái hiện một phần**. Muốn kiểm tra cách chấm trên một fold công bố, cần ID, nhãn thực chấm và điểm theo loại, hoặc số đúng, support thật và số dự đoán theo từng loại kèm quy tắc tính F1. Muốn xác nhận trung bình toàn bảng còn cần thông tin tương ứng cho các fold còn lại và trọng số gộp. [Kiểm chứng cách chấm scalar](ke_hoach_nghiem_thu_scorer_scalar.md) · [Ma trận nhầm lẫn theo fold](../paper_repro/evidence/table3-v32/scalar-joint.json)

### Chốt đợt tái hiện, ngày 04/12/2026

**Tái hiện một phần.** Kiến trúc release và bước huấn luyện đầu đã có trace. Bảng 1–2 khớp số đếm trên hai bộ dữ liệu đã kiểm. Bảng 4 đạt dung sai 0,1 ở cả sáu ô với R4 thích nghi. Các phép đối chứng Bảng 3, Bảng 5–6 và Hình 2–4 đã giới hạn những cách chấm hoặc xếp hạng khả dĩ. Chưa có bằng chứng nối toàn bộ đầu vào, fold, checkpoint và scorer với lượt chạy công bố. Dừng các lượt tự động của kế hoạch này. Mở lại khi có hiện vật phân biệt được các giao thức, ưu tiên ID, nhãn và điểm từng loại của một fold Bảng 3 hoặc bộ đếm theo loại và quy tắc gộp. [Nghiệm thu Hình 2–4](nghiem_thu_hinh_2_den_4.md)

**Cận recall Bảng 3 v3.2.** Trên ba phân hoạch seed 1234, 42 và 2025, mỗi seed phủ đủ 8.735 cặp dương đúng một lần. Nếu mỗi cặp chỉ dự đoán một loại, mỗi nhãn thật thuộc mẫu số của loại đó và năm loại được tính trọng số bằng nhau, một lần trúng loại có support s đóng góp 1/(5s) vào macro-recall của fold. Chọn loại thật có support nhỏ nhất cho từng cặp đạt cận. Tính từ số TP và support bằng phân số cho cùng kết quả với phép duyệt cả năm loại theo điểm đã lưu trên từng fold, sai khác lớn nhất 2,25 × 10⁻¹⁴. Trung bình đều 15 fold đạt tối đa **0,82649414**, thấp hơn **0,9421** công bố **0,11560586**. Cách chấm scalar chỉ giữ một nhãn thật mỗi cặp, nên cần mẫu số riêng. Phân hoạch và cách chấm của tác giả vẫn chưa xác định.

Lệnh nghiệm thu in support, TP tối ưu và hai cận cho từng fold. Lệnh đọc SHA-256 của tensor nhãn và 15 gói điểm/ID từ manifest đã lưu. Checkout ở `fe78d91` có đủ các gói này nhưng thiếu script và JSON đối chiếu lịch sử. Gói bổ sung chứa ba tệp với SHA-256 sau khi chuẩn hóa xuống dòng LF.

| Tệp | SHA-256 |
|---|---|
| rank_errors.py | db75753989c00813dd7fbef9067d370397bbb97d1cc947820d76aae36b3f2e60 |
| recall-decision.json | bdeac9bfaaf75ecd2e5591b6631502af1d2f331a23646c4a06c5bcdd98e2d7b1 |
| ceiling.json | 16c36ef931349ab6ab7a2cf1b03b6cc292530de38d44bf2fdd74044e633b8e53 |

```powershell
python -B paper_repro/evidence/table3-v32/rank_errors.py --verify-ceiling
```

[Bảng support, TP và cận của 15 fold](../paper_repro/evidence/table3-v32/ceiling.json)

### Bảng 3 v3.2 khi chưa biết ID của năm fold

Với cùng 8.735 cặp và đủ 11.748 nhãn dương, chia thành năm fold rời nhau, mỗi fold 1.747 cặp. Mỗi cặp chỉ được dự đoán một loại nên có ít nhất 11.748 − 8.735 = **3.013 nhãn dương bị bỏ sót**. Với loại có support s trong fold, mỗi nhãn bị bỏ sót làm mất 1/(5s) điểm macro-recall của fold khi chấm đều năm loại. Do s ≤ 1.747, sau khi trung bình đều năm fold, recall tối đa **không vượt 1 − 3.013/(5 × 5 × 1.747) = 0,93101317**. Đây là cận trên bảo thủ. Nó cũng áp dụng nếu bỏ các lớp vắng mặt khỏi trung bình fold, vì mỗi nhãn bị bỏ sót khi đó có trọng số ít nhất bằng trọng số dùng trong chứng minh.

Cận thấp hơn 0,94205, ngưỡng làm tròn lên 0,9421. Vì thế đổi riêng phân hoạch giữa các fold bằng nhau vẫn không thể cho đúng recall công bố theo giao thức này. Tuy nhiên, ngưỡng dung sai 0,8421 có thể đạt về mặt toán học. Sắp cặp theo số nhãn giảm dần, giữ thứ tự ID tensor khi hòa, rồi chia năm phần bằng nhau. Chọn một nhãn thật có support thấp nhất của fold cho từng cặp cho macro-recall lần lượt 0,57385 / 0,89392 / 1 / 1 / 1, trung bình **0,89355**. Phân hoạch dựng bằng nhãn này chỉ chứng minh tồn tại; chưa xác định khả năng xảy ra khi chia ngẫu nhiên, đồng thời chưa kiểm P và F1. Cận 0,82649 và kết luận ngoài dung sai vẫn áp dụng cho 15 fold đã lưu.

Tái kiểm bằng `python -B paper_repro/check_table3_partition_bound.py`. Lệnh xác minh hash tensor, in cận dạng phân số cùng support, TP và recall của từng fold minh họa. [Mã kiểm](../paper_repro/check_table3_partition_bound.py)

**Kiểm đồng thời ba ô trong dung sai 0,1.** Trên chính phân hoạch minh họa trên, bắt đầu từ dự đoán tối ưu theo nhãn rồi chuyển 1.091/8.735 cặp sang một loại sai (lấy phần nguyên của một phần tám số cặp). Chọn những cặp có chi phí mất macro-recall thấp nhất trong số các cặp có ít nhất một loại sai để gọi. Thứ tự kênh và thứ tự cặp xử lý các trường hợp hòa. Có 1.020 lỗi ở fold đầu, 71 ở fold thứ hai, ba fold sau đều trúng hết. Vì thế đây là ví dụ dùng nhãn thật để kiểm tính khả thi; nó không ước tính kết quả trên CV ngẫu nhiên.

| Cách chấm cùng một bộ dự đoán, tính trong fold rồi lấy trung bình | P | R | F1 |
|---|---:|---:|---:|
| P theo cặp, R macro, F1 điều hòa P/R | 0,87510 | 0,85000 | 0,86195 |
| P và R macro, F1 điều hòa P/R | 0,82174 | 0,85000 | 0,82964 |
| P, R và F1 tính riêng từng loại rồi lấy trung bình | 0,82174 | 0,85000 | 0,82624 |

So với 0,7915 / 0,9421 / 0,8600, cả ba ô của từng hàng đều đạt dung sai. Chương trình xuất TP, số nhãn thật và số lần dự đoán theo loại ở từng fold, đồng thời kiểm macro-P/R/F1 với scikit-learn. Kết quả khép câu hỏi về khả năng đạt **đồng thời dung sai**, còn cận 0,93101 vẫn loại việc khớp recall công bố đến bốn chữ số dưới cùng giả thiết.

**Kiểm tra khi chia cặp ngẫu nhiên.** Lặp 10.000 lần việc chia đều ngẫu nhiên 8.735 cặp thành năm fold, cỡ 1.747 cặp/fold. Lấy mẫu siêu bội không hoàn lại theo tổ hợp nhãn cho cùng phân phối số đếm như xáo trộn ID cặp; cận chỉ phụ thuộc các số đếm đó. Dùng lại chuỗi phân hoạch năm loại của phép kiểm trước (seed 20261203), lần này cho phép chọn nhãn thật thuận lợi nhất mà không ràng buộc precision. Với mỗi phân hoạch, tính cận từng fold rồi lấy trung bình năm fold. Nhỏ nhất / trung vị / lớn nhất của 10.000 giá trị là **0,825774 / 0,826433 / 0,827178**. Cả 10.000 đều thấp hơn 0,8421. Cận tin cậy nhị thức chính xác một phía 95% cho xác suất phân hoạch ngẫu nhiên đạt ngưỡng là **0,02995%** (giả thiết các lần lấy mẫu độc lập). Vì recall là điều kiện cần để khớp cả ba ô, cận xác suất này cũng áp dụng cho việc đạt đồng thời dung sai. Phép tính chỉ mô tả cơ chế chia đều ngẫu nhiên trên tensor này. Nó không ước lượng xác suất tác giả đã dùng một giao thức cụ thể. Tái kiểm bằng `python -B paper_repro/check_table3_partition_bound.py --random-splits`. [Phép kiểm trước có ràng buộc precision](../paper_repro/evidence/table3-v32/split-review/results.json)

### Kiểm các bảng từ điểm đã lưu

Từ gốc checkout, dùng môi trường Python của dự án và bản clone có lịch sử chứa commit release `06f9ba3`.

```powershell
.venv/Scripts/python -B paper_repro/check_tables_1_2_4_5_6.py
```

Lệnh căn kênh theo tên, kiểm SHA-256 của mười tệp điểm R4, kiểm tập bộ ba dương test phủ đúng một lần và tính lại ngưỡng từ điểm validation. Điểm dương và điểm của mẫu chưa ghi nhận được chấm theo từng lượt lấy mẫu. Trên v3.2, bỏ các mẫu chưa ghi nhận test có ID trùng validation cho F1 0,80684. Lệnh cũng dựng lại sổ 30 dòng và toàn bộ danh sách top 15 để so với hiện vật lưu. Phép kiểm ca bệnh dùng bản chép bảng đã lưu và tensor xếp hạng cục bộ, không xác minh độc lập từng PMID. [Mã kiểm](../paper_repro/check_tables_1_2_4_5_6.py) · [Lệnh kiểm riêng cho Bảng 3](../paper_repro/evidence/table3-v20-coverage/scorers.md)

**Quyết định sau review.** Có thể dùng các số trên khi báo cáo rõ bộ dữ liệu, đơn vị đánh giá và phạm vi tái hiện. Để mở lại Bảng 3 cần bằng chứng phân biệt cách gán nhãn và mẫu số trên fold công bố. Với Bảng 4, dữ kiện hữu ích là ID bộ ba và cách chọn ngưỡng. Với Bảng 5–6, ưu tiên nguồn điểm và mặt nạ xếp hạng. Chưa có cơ sở từ đợt nghiệm thu này để chuyển sang cải tiến mô hình.

## Bảng 4 khi cặp miRNA–bệnh chưa xuất hiện trong tập huấn luyện

Một bộ ba dương test có *cặp đã thấy* nếu cùng miRNA và bệnh có liên kết thuộc loại khác trong các bộ ba dương dùng để fit của fold đó. Tình huống này chiếm 264/1.679 bộ ba dương v2.0 (15,7%) và 4.214/11.748 bộ ba dương v3.2 (35,9%). Trong các lượt lấy mẫu bộ ba chưa ghi nhận, tỷ lệ tương ứng là 64/16.790 và 5.064/117.480. Mỗi bộ ba dương test được đếm một lần. Mẫu chưa ghi nhận được đếm theo lượt và có thể lặp lại.

| HMDD | Tập chấm | AUPR | AUC | F1 |
|---|---|---:|---:|---:|
| v2.0 | Bảng 4 công bố | 0,97380 | 0,96690 | 0,92780 |
| v2.0 | R4 toàn bộ | 0,92053 | 0,92475 | 0,84823 |
| v2.0 | R4 chỉ cặp chưa thấy, cân bằng 1:1 | 0,91452 | 0,91751 | 0,83683 |
| v3.2 | Bảng 4 công bố | 0,92710 | 0,91810 | 0,86740 |
| v3.2 | R4 toàn bộ | 0,87412 | 0,88167 | 0,80665 |
| v3.2 | R4 chỉ cặp chưa thấy, cân bằng 1:1 | 0,84532 | 0,85351 | 0,77716 |

Trong mỗi lượt, chọn các bộ ba có cặp chưa thấy ở cả hai lớp rồi đặt trọng số để hai lớp có tổng trọng số bằng nhau. Tính AUPR bằng quy tắc hình thang và F1 tại ngưỡng validation gốc của fold. Bảng lấy trung bình đều mười lượt của từng fold rồi trung bình đều năm fold. Một miRNA hoặc một bệnh riêng lẻ vẫn có thể xuất hiện trong fit. Đây là phép chấm lại các mô hình đã fit theo CV bộ ba. Kết quả của một mô hình huấn luyện lại với split theo cặp vẫn là câu hỏi riêng.

Để kiểm cách gộp, chia mọi so sánh điểm dương với điểm chưa ghi nhận thành bốn nhóm theo trạng thái cặp ở mỗi phía, cho điểm hòa trọng số 0,5. Tổng đóng góp của bốn nhóm khớp AUC gốc đến sai số dưới 10⁻¹² ở cả 100 lượt. Trên v3.2, khi cặp phía chưa ghi nhận chưa thấy, AUC có điều kiện là 0,97093 nếu cặp dương đã thấy và 0,85351 nếu cặp dương chưa thấy. Các AUC có điều kiện này dùng trọng số theo tỷ phần so sánh của nhóm trong mỗi lượt. Trên v2.0 có 9/50 lượt thiếu mẫu chưa ghi nhận có cặp đã thấy, nên cần thận trọng khi diễn giải các nhóm chứa số mẫu ít này.

**Kết luận.** Khi chỉ chấm cặp chưa thấy, F1 thấp hơn kết quả R4 toàn bộ 0,01140 trên v2.0 và 0,02949 trên v3.2. Chênh lệch mô tả thành phần tập test trong các fold R4 đã lưu. Nó chưa xác lập tác động nhân quả của việc thấy cặp hay thành phần tập test của tác giả. Sai lệch F1 tuyệt đối so với Bảng 4 lúc này là 0,09097 và 0,09024. Cả hai nằm trong dung sai số học 0,1 đã xét, nhưng dung sai này chưa xác minh giao thức công bố. [Mã chấm](../paper_repro/check_table4_pair_visibility.py) · [Kết quả và số mẫu từng fold](../paper_repro/evidence/table4-pair-visibility.json)

Lệnh sau chấm lại từ gốc checkout bằng môi trường Python của dự án.

```powershell
.venv/Scripts/python -B paper_repro/check_table4_pair_visibility.py
```

## Bảng 4 khi thay số lượt test dùng để loại cặp khỏi tập huấn luyện R4

Trong R4, bước lấy mẫu cho loss tồn tại loại trước các cặp xuất hiện trong validation, test và cả mười lượt lấy mẫu test bổ sung. Vì vậy lựa chọn mẫu để **đánh giá** có thể thay đổi tập cặp dùng để **huấn luyện**, ngay cả khi giữ nguyên toàn bộ bộ ba dương và seed. Phép đối chứng thứ nhất giảm mười lượt bổ sung xuống lượt đầu. Phép thứ hai lấy mẫu từ toàn bộ cặp chưa ghi nhận trong fit. Cả ba cấu hình cùng dùng một quy tắc chọn epoch và ngưỡng từ validation. [Hàm huấn luyện R4](../faithful_repro/code/faithful_r4.py)

Đếm theo ID cặp trên năm fold seed 1234, chín lượt bổ sung loại thêm 2.957–2.982 cặp ứng viên mỗi fold v2.0 (1,58–1,59%) và 17.130–17.291 cặp mỗi fold v3.2 (17,58–17,74%). Mẫu số là số cặp còn đủ điều kiện khi chỉ dùng một lượt bổ sung. Riêng fold 0 v3.2, tập ứng viên giảm từ 97.419 xuống 80.289 cặp. Cả hai cấu hình lấy 67.310 cặp để tính loss tồn tại. Khi chỉ dùng một lượt bổ sung, 11.832 cặp thực sự được lấy từ phần vừa được đưa trở lại tập ứng viên.

Chọn trước fold 0 v3.2 để đo tác động sau huấn luyện. Chấm các mô hình R4 seed 1234 trên **cùng ID của cả mười lượt test**. F1 dùng ngưỡng validation riêng của mỗi mô hình. Với cấu hình chỉ dùng fit, script thay đúng một tensor ID đầu vào loss tồn tại và kiểm vị trí thay bằng cách khớp toàn bộ ma trận ID gốc. Quy tắc này cho phép một cặp chưa có nhãn dương ở fit được lấy làm mẫu âm dù nó có liên kết ở test. Đếm theo cặp phân biệt trên fold 0, điều đó xảy ra với 948 trong 1.479 cặp dương test chưa có liên kết nào ở fit.

| Quy tắc lấy mẫu huấn luyện | Ngưỡng validation | AUPR | AUC | F1 |
|---|---:|---:|---:|---:|
| R4 gốc, loại cặp theo cả 10 lượt bổ sung | 0,050906 | 0,868532 | 0,875816 | 0,803184 |
| Loại cặp theo 1 lượt bổ sung | 0,050847 | 0,868529 | 0,875827 | 0,803512 |
| Chỉ dùng ID dương của fit để xác định tập ứng viên | 0,050584 | 0,868701 | 0,875929 | 0,803855 |

Cả ba cấu hình đều chọn epoch 30. So với R4 gốc chạy cùng môi trường, chỉ dùng fit cho AUPR cao hơn 0,000170, AUC cao hơn 0,000114 và F1 cao hơn 0,000671. Đối chứng mười lượt cho cùng epoch với kho cũ, nhưng điểm từng bộ ba lệch tối đa 0,007191 và F1 thấp hơn 0,002667. Nguyên nhân chênh giữa đối chứng mới và kho cũ chưa xác định. Hai lần chạy mới độc lập, trong đó một lần dùng các đầu vào trích từ Git, cho cùng SHA-256 của toàn bộ JSON.

**Quyết định sau pilot.** R4 dùng thông tin phân hoạch test khi xác định cặp âm huấn luyện. Trên fold 0 v3.2, bỏ sự phụ thuộc này ở riêng loss tồn tại làm thay đổi nhiều cặp âm, còn cả ba chỉ số dịch dưới 0,001. Tác động trung bình trên năm fold và quy tắc thật của tác giả vẫn chưa xác định. [Mã chạy đối chứng](../paper_repro/check_table4_test_draw_mask.py) · [Số liệu từng fold và pilot](../paper_repro/evidence/table4-test-draw-mask.json)

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
.venv/Scripts/python -B paper_repro/check_table4_test_draw_mask.py
```

### Kiểm tiếp trên đủ năm fold v3.2, ngày 04/12/2026

Giữ kết quả pilot fold 0, chạy mỗi fold 1–4 hai lần với cùng khởi tạo `1234 + fold`. So sánh R4 gốc với cách chỉ dùng dữ liệu fit để chọn cặp âm cho loss tồn tại. Cả hai dùng cùng bộ ba dương, cùng mười lượt test và chọn epoch, ngưỡng riêng bằng validation. Việc dựng lại phân hoạch từ seed 1234 cho đúng thứ tự ID trong kho, với 11.748 bộ ba dương test phủ đúng một lần.

| Quy tắc chọn cặp âm | AUPR | AUC | F1 |
|---|---:|---:|---:|
| R4 gốc | 0,874820 | 0,881678 | 0,805994 |
| Chỉ dùng fit | 0,873783 | 0,881661 | 0,803981 |
| Chỉ dùng fit trừ R4 gốc | −0,001037 | −0,000017 | −0,002013 |

Trung bình lấy đều mười lượt trong mỗi fold rồi lấy đều năm fold. Hiệu F1 theo thứ tự fold 0–4 là +0,000671, −0,006683, −0,004092, +0,000400 và −0,000360. Hai fold có F1 giảm nhiều nhất cũng chọn epoch muộn hơn (60 → 70 và 50 → 60). Phép kiểm đo tác động khi chạy cả quy trình chọn checkpoint và ngưỡng, nên chưa tách riêng phần do chọn epoch. Điểm bộ ba của đối chứng mới lệch kho cũ nhiều nhất ở fold 2 (tối đa 0,03880, epoch mới 50 và epoch kho 60).

**Quyết định.** Với phân hoạch này, bỏ ID validation/test khỏi bước lấy mẫu âm làm F1 trung bình giảm khoảng 0,0020. Mức tăng nhỏ ở pilot fold 0 không đại diện cho cả năm fold. Khoảng cách F1 đến số công bố 0,8674 vẫn khoảng 0,0614 (R4 gốc) hoặc 0,0634 (chỉ dùng fit). Có thể khép câu hỏi này trên v3.2, seed 1234. Dấu và độ lớn quan sát chưa xác định được quy tắc của tác giả hoặc độ biến thiên qua seed. [Kết quả từng fold](../paper_repro/evidence/table4-test-draw-mask-v32-all.json)

Để tái lập bốn fold bổ sung và gộp với pilot đã lưu, dùng môi trường và hai biến luồng như ở trên, rồi chạy `.venv/Scripts/python -B paper_repro/check_table4_test_draw_mask.py --v32-all`. Tham số `--jobs` cho phép chạy tối đa bốn fold đồng thời.

## Bảng 5–6 khi thay đổi thang điểm giữa các loại liên kết

Theo mục 3.6, với mỗi bệnh, bài xếp các tổ hợp miRNA–loại theo điểm rồi lấy 15 dòng đầu. Truy lịch sử Git đến `fcf3dbd` tìm được ba tensor khác nhau tại các đường dẫn `results/**/case_study_score.npy` và `results/case_study_score.npy`. Đối chiếu lại 30 dòng với bản chép bảng, tên miRNA và ID bệnh trong bản phát hành. Cả ba tensor cho **0/15 tổ hợp trùng chính xác trên mỗi bệnh** khi xếp trực tiếp theo điểm của bốn kênh loại. Một miRNA có thể xuất hiện với nhiều loại. [Mô tả xếp hạng](../_pdf_text/p31.txt) · [Bảng 5–6](../_pdf_text/p34.txt)

Cho phép đổi thang điểm riêng cho từng loại bằng bất kỳ hàm **tăng nghiêm ngặt** nào và xử lý hòa theo cách thuận lợi nhất cho bài. Bảng dưới ghi số tổ hợp công bố tối đa có thể xuất hiện trong top 15. Ba số trong mỗi ô lần lượt ứng với giữ tất cả ứng viên, loại bộ ba đã ghi nhận trong tệp chuẩn, và loại bộ ba đã ghi nhận trong tệp case study. Mỗi cận cho phép chọn thang điểm riêng theo bệnh và mặt nạ.

| Tensor trong fork | Bảng 5 · ung thư vú | Bảng 6 · ung thư biểu mô tế bào gan |
|---|---:|---:|
| `results/case_study_score.npy` | 1 / 1 / 1 | 0 / 0 / 0 |
| `snapshot_phaseBC_w0.3` | 0 / 0 / 0 | 1 / 1 / 1 |
| `snapshot_planC_w0.1` | 1 / 0 / 1 | 0 / 0 / 0 |

Nếu lấy đúng k dòng của một loại, chúng phải là k điểm cao nhất trong loại đó, có quyền chọn giữa các điểm hòa ở ranh giới. Duyệt mọi cách chia 15 vị trí cho bốn loại và cộng số dòng trùng trong từng danh sách. Với từng nghiệm tốt nhất, chương trình dựng bốn độ dịch điểm cụ thể và kiểm toàn bộ 15 dòng đã chọn đứng trước hoặc hòa với mọi dòng còn lại. Một phép kiểm độc lập đếm số vị trí bắt buộc để đưa hai tổ hợp công bố vào cùng danh sách, gồm hai tổ hợp đó cùng tất cả dòng có điểm cao hơn trong loại tương ứng. Mức thấp nhất trên 18 trường hợp là **31 vị trí**.

**Quyết định.** Khép giả thuyết chỉ sai thang điểm giữa các loại đối với ba tensor, ba mặt nạ và giao thức xếp mọi tổ hợp đã kiểm. Điểm phụ thuộc từng cặp miRNA–bệnh, mặt nạ khác hoặc checkpoint khác có thể thay đổi thứ tự trong từng loại. Kết quả chưa xác định lựa chọn của tác giả, cũng chưa kiểm chứng các PMID. Chạy lại bằng `.venv/Scripts/python -B paper_repro/check_case_rank_bounds.py` từ gốc clone có lịch sử Git. [Mã tính cận](../paper_repro/check_case_rank_bounds.py) · [Hash tensor và nghiệm từng trường hợp](../paper_repro/evidence/case-rank-bounds.json)

### Nếu điểm xếp hạng còn dùng kênh tồn tại

Trong fork, mỗi cặp miRNA–bệnh có một điểm tồn tại (kênh 0) và bốn điểm loại. Giữ cách lấy 15 tổ hợp miRNA–loại theo mục 3.6 và đúng ba tensor, ba mặt nạ ở trên. Kiểm hai giả thuyết. Phép nhân điểm tồn tại với điểm loại cho một quy tắc cố định. Để tính cận, cho phép mỗi loại và mỗi bệnh có một hàm riêng tăng nghiêm ngặt theo từng điểm đầu vào. Hàm và cách xử lý điểm hòa được chọn thuận lợi nhất cho danh sách công bố. Một dòng được tính trùng nếu khớp miRNA và loại ở bất kỳ vị trí nào trong top 15.

| Tensor | Bảng 5 · cận đạt được | Bảng 6 · cận đạt được | Bảng 5 · phép nhân | Bảng 6 · phép nhân |
|---|---:|---:|---:|---:|
| `results/case_study_score.npy` | 4 / 2 / 4 | 3 / 3 / 3 | 0 / 0 / 0 | 0 / 0 / 0 |
| `snapshot_phaseBC_w0.3` | 4 / 2 / 4 | 3 / 4 / 4 | 0 / 0 / 0 | 0 / 1 / 1 |
| `snapshot_planC_w0.1` | 4 / 2 / 4 | 2 / 3 / 3 | 0 / 0 / 0 | 0 / 0 / 0 |

Ba số trong mỗi ô lần lượt dùng toàn bộ ứng viên, loại liên kết trong tệp chuẩn, và loại liên kết trong tệp ca bệnh. Với một dòng công bố, mọi ứng viên cùng loại có cả hai điểm ít nhất ngang bằng và một điểm cao hơn đều phải đứng trước. Lấy hợp các ứng viên bắt buộc và các dòng muốn khớp, rồi đếm số vị trí cần dùng. Nếu vượt 15, các dòng ấy không thể cùng xuất hiện. Mã duyệt các tập dòng có thể khớp, dựng một top 15 đạt cận cho từng trường hợp và kiểm lại mọi bất đẳng thức trên điểm hữu hạn của từng loại. Một phép tối ưu nguyên độc lập cho cùng 18 cận.

Kiểm thêm cách xếp của fork khi chỉ giữ loại có điểm cao nhất cho mỗi miRNA rồi mới lấy top 15. Mỗi miRNA có một tổ hợp bắt buộc đứng trước một dòng đã chọn vẫn chiếm một vị trí, kể cả khi loại thắng của nó thay đổi. Đếm theo ID miRNA phân biệt cho cận trên nhiều nhất 4/15 ở cả hai bệnh. Trong 18 trường hợp, chỉ một cận khác bảng trên (Bảng 6, tensor phaseBC, toàn bộ ứng viên, từ 3 lên 4). Phép nhân đạt cùng số dòng trùng như bảng trên trong cả 18 trường hợp. Cận theo ID phân biệt chỉ dùng điều kiện cần, nên chưa khẳng định mọi giá trị của cận này đều đạt được.

**Kết luận.** Khi xếp các tổ hợp miRNA–loại, thêm kênh tồn tại nâng mức trùng tốt nhất từ 1 lên 4/15. Phép nhân cụ thể đạt nhiều nhất 1/15. Cận 4 dùng chính danh sách công bố để chọn cách xếp có lợi nhất, nên chỉ dùng để loại trừ khả năng tái hiện đủ bảng bằng họ hàm đã xét. Quy tắc dùng cả bốn điểm loại cùng lúc, tập ứng viên khác và checkpoint của tác giả nằm ngoài phép kiểm. Chạy lại bằng `.venv/Scripts/python -B paper_repro/check_case_rank_bounds.py --existence`. Tệp kết quả lưu hash ba tensor cùng 15 cặp ID của từng nghiệm xếp theo tổ hợp, đánh số từ 1. [Cận và danh sách đạt cận](../paper_repro/evidence/case-existence-rank-bounds.json) · [Đối chiếu riêng các PMID](../paper_repro/evidence/case-pmid-review.md)

### Nguồn gốc ba tensor và số dòng top 15 đã có trong fit

Ba tensor xuất hiện lần đầu trong fork tại các commit dưới đây. Bản phát hành `06f9ba3` có tệp nhãn riêng cho ca bệnh. Cả ba log của fork ghi đọc **tệp chuẩn**, lấy đủ 1.498 cặp dương từ 1.679 bộ ba, lấy 14.980 cặp âm và hoàn tất 650 epoch trước khi ghi tensor. Phiên bản CSV chuẩn ở cả ba commit khớp từng byte với CSV của bản phát hành. Mã gán một nhãn scalar cho từng cặp theo thứ tự CSV, giữ loại cuối nếu cặp có nhiều loại. Trong ma trận fit này có 136 cặp dương cho ung thư vú và 74 cho ung thư biểu mô tế bào gan. [Log Phase B–C](../logs/case_study.log) · [Log Plan C](../logs/case_study_w0.1.log) · [Log Phase D tại commit sinh tensor](https://github.com/hoangtien07/DHGCMDA-fork/blob/e7be314/logs/phase_d_casestudy.log)

So byte tensor ở commit xuất hiện lần đầu với bản dùng để tính cận, sau đó dùng hai từ điển ID đã kiểm cùng phiên bản để xếp lại. Cả 90/90 dòng ở sáu tệp CSV của fork khớp thứ hạng, miRNA, loại và giá trị điểm. Mỗi ô dưới đây đếm trên 15 dòng theo thứ tự **cặp miRNA–bệnh đã có trong fit / bộ ba đúng loại đã có trong CSV chuẩn / đúng loại scalar thực sự đưa vào fit**. Dòng cuối dùng cùng dữ liệu chuẩn của fork để đối chiếu danh sách công bố. [Mã kiểm tra](../paper_repro/check_case_tensor_origin.py)

| Danh sách top 15 | Bảng 5 · ung thư vú | Bảng 6 · ung thư biểu mô tế bào gan |
|---|---:|---:|
| Fork Phase B–C · `a4f5c11` | 13 / 12 / 11 | 7 / 6 / 4 |
| Fork Plan C · `5eb4a66` | 14 / 11 / 11 | 3 / 3 / 1 |
| Fork Phase D · `e7be314` | 15 / 15 / 15 | 5 / 4 / 3 |
| Danh sách công bố đối chiếu với dữ liệu chuẩn | 9 / 6 / 5 | 3 / 2 / 2 |

Nếu “mới” được hiểu là **cặp miRNA–bệnh chưa có bất kỳ loại nào trong CSV chuẩn**, chỉ 5/15 dòng Bảng 5 và 12/15 dòng Bảng 6 đủ điều kiện trong từ điển phát hành. Riêng Bảng 5, chín miRNA đã có liên kết với bệnh và miR-4521 nằm ngoài từ điển. Do đó chỉ riêng quy tắc lọc cặp này đã loại khả năng khôi phục đủ hai bảng từ đầu vào chuẩn, bất kể điểm dự đoán. Nếu “mới” được hiểu theo bộ ba, số dòng còn đủ điều kiện lần lượt là 8 và 13. Hai cách hiểu cần được ghi rõ khi báo cáo.

**Quyết định.** Các mặt nạ ở phép tính cận phía trên tác động khi xếp hạng. Thay mặt nạ sau huấn luyện không mô phỏng thí nghiệm bỏ bệnh khỏi dữ liệu trước khi fit. Ba log và sáu CSV cho phép truy nguồn các tensor và lặp lại bước xếp hạng của fork. Danh sách đầy đủ của tác giả vẫn thiếu điểm gắn ID cùng dữ liệu huấn luyện cho từng bệnh. Tái kiểm bằng `.venv/Scripts/python -B paper_repro/check_case_tensor_origin.py`.

<a id="doi-chieu-kenh-v20"></a>

### Đối chiếu kênh 3–4 của v2.0 với loại bằng chứng trong HMDD cũ

DHGCMDA ghi 356 target và 681 genetics ở Bảng 2. RBMMMDA (2015) ghi 356 genetics và 682 target. Hai tập cùng có 443 circulation, 199 epigenetics. Phụ lục huấn luyện RBMMMDA có 1.680 bộ ba trên 1.498 cặp, trong khi CSV DHGCMDA có 1.679 bộ ba trên 1.498 cặp. Các tổng này gợi ý kiểm tra ngữ nghĩa và chưa xác định phép đổi ID giữa hai tập. [Bảng 2 DHGCMDA](https://doi.org/10.1186/s12859-026-06436-w) · [RBMMMDA và phụ lục dữ liệu](https://doi.org/10.1038/srep13877)

Dùng hai từ điển ID của release để lấy tên miRNA và bệnh cho từng bộ ba. So với bốn tệp HMDD `old_*.txt` đã khóa ở commit `13abefa`, dùng chung một quy tắc cho tên bệnh ở hai phía (viết thường, bỏ dấu phẩy, chuẩn hóa khoảng trắng). Giữ nguyên hậu tố miRNA. Bảng dưới đếm theo dòng release, chỉ giữ dòng có cặp tên xuất hiện trong **đúng một** trong bốn tệp lịch sử. Các cặp chưa ghép được nằm ngoài bảng.

| Mã v2.0 | Tên release | Chỉ circulation | Chỉ epigenetics | Chỉ target | Chỉ genetics |
|---:|---|---:|---:|---:|---:|
| 1 | circulation | 312 | 0 | 0 | 0 |
| 2 | epigenetics | 0 | 109 | 1 | 0 |
| 3 | target | 0 | 0 | 0 | 194 |
| 4 | genetics | 0 | 0 | 433 | 0 |

Với cách đếm cho phép nhiều loại, mã 3 khớp 249 dòng genetics và 42 dòng target, mã 4 khớp 534 dòng target và 42 dòng genetics. Phiên bản trước ở `479abfe` chỉ bỏ dấu phẩy ở một phía, nên đếm thiếu và báo 172 cùng 380 dòng độc quyền cho mã 3 và 4. Các phép chấm thứ hạng phía dưới dùng ID số và không dùng bước chuẩn hóa này. [Mã kiểm và quy tắc ghép](../paper_repro/check_historical_case_labels.py)

Chấm lại đúng ba tensor và ba mặt nạ. Giữ nguyên toàn bộ điểm và mã số của bộ ba trong từng mặt nạ. Chỉ đổi cách dịch nhãn chữ của dòng công bố sang kênh 3–4. Bảng ghi mức cao nhất trên các tensor và mặt nạ, riêng cho từng bệnh.

| Cách đọc kênh 3 / 4 | Xếp trực tiếp Bảng 5 / 6 | Nhân điểm tồn tại Bảng 5 / 6 | Cận đạt được với hai điểm đơn điệu Bảng 5 / 6 | Số dòng đủ điều kiện khi loại bộ ba đã biết trong CSV chuẩn, Bảng 5 / 6 |
|---|---:|---:|---:|---:|
| target / genetics (release) | 0 / 0 | 0 / 1 | 4 / 4 | 8 / 13 |
| genetics / target (đối chiếu HMDD cũ) | 1 / 0 | 1 / 1 | 5 / 4 | 7 / 12 |

Cận 4/15 ở ung thư vú trong phần trước phụ thuộc tên kênh release. Cận đạt được theo cách đọc lịch sử là 5/15. Phép lọc cặp chưa từng có bất kỳ loại nào giữ kết quả 5/15 và 12/15 vì không dùng tên loại. Có thể lặp lại bằng `python -B paper_repro/check_case_rank_bounds.py --historical-types`, rồi thêm `--existence` để kiểm trường hợp có điểm tồn tại.

### Danh sách ứng viên đã công bố trước DHGCMDA

Đối chiếu nguyên tên miRNA trong ba bảng toàn cục của WeightTDAIGN năm 2022 (S2 và S3, mỗi bảng 100 dòng, Bảng 4 có 50 dòng). Giữ riêng bệnh, loại và PMID. Chỉ một dòng khớp cả bốn trường với DHGCMDA: miR-488, ung thư vú, genetics, PMID 16754881. Nó đứng thứ 47 toàn cục trong S2, thứ 21 khi chỉ giữ ung thư vú, và thứ 13 trong Bảng 5 DHGCMDA. S2 còn có let-7d cùng bệnh và loại của Bảng 6 nhưng dẫn PMID 21903590. Cả S2 lẫn S3 có miR-195 ở ung thư vú với loại target, còn DHGCMDA ghi circulation. Phép kiểm này xác nhận một tiền lệ công khai cho dòng miR-488. Nó chưa nhận diện nguồn điểm hay cách tạo thứ hạng của DHGCMDA. [WeightTDAIGN, Bảng 4](https://doi.org/10.3389/fbioe.2022.911769) · [Phụ lục S2–S3](https://pmc-oa-opendata.s3.amazonaws.com/PMC9335924.1/DataSheet1.docx)

Trong danh sách 100 ứng viên **riêng cho ung thư vú** của RBMMMDA, miR-125b ở vị trí 81 có mã 4 và PMID 19738052, tương ứng dòng 12, genetics của DHGCMDA. Ba tên trùng là miR-593 (24), miR-148a (43) và miR-125b (81), do đó top 15 của hai danh sách không trùng tên nào. [Danh sách RBMMMDA](https://pmc-oa-opendata.s3.amazonaws.com/PMC4561957.1/srep13877-s2.xls)

Để tái kiểm bảng loại, chạy `.venv/Scripts/python -B paper_repro/check_historical_case_labels.py`. Để đối chiếu cả ba bảng WeightTDAIGN, đặt phụ lục DOCX và [XML của bài](https://pmc-oa-opendata.s3.amazonaws.com/PMC9335924.1/PMC9335924.1.xml) trong cùng một thư mục và truyền `--weight-files <thư_mục>`. Mã kiểm SHA-256 trước khi đọc cả hai tệp.

### Tập huấn luyện lịch sử và giới hạn của phép đổi ID

**Kết quả cuối cho hai tệp huấn luyện.** Giao lớn nhất dưới phép đổi ID một-một là **1.669 bộ ba**. Mốc 1.671 bên dưới là cận trung gian đã ghi ở commit `5bbd525`. [Chứng minh tối ưu và kết quả cho hai bệnh](#toi-uu-rb-v20)

**TDRC có tên trên cả hai trục.** Đối chiếu bốn ma trận nhị phân trong `datav2.zip` với CSV chuẩn DHGCMDA. So tên sau chuẩn hóa như trên, giữ nguyên hậu tố miRNA, không thêm từ đồng nghĩa. Duyệt đủ 24 hoán vị kênh. Cách đọc Type1/2/3/4 của TDRC lần lượt là mã 4/1/2/3 của DHGCMDA cho 1.658 bộ ba khớp, so với 1.125 cho phương án đứng thứ hai. Mẫu số là 1.675 bộ ba định danh bằng tên ở TDRC và 1.678 ở DHGCMDA. CSV release có 1.679 dòng theo ID số. Riêng miR-21 với mã 4 xuất hiện ở cả hai ID bệnh 145 và 146, cùng mang tên glioblastoma.

| Bệnh | Bộ ba theo tên ở TDRC | Bộ ba theo tên ở DHGCMDA | Trùng miRNA, bệnh và kênh sau đổi mã |
|---|---:|---:|---:|
| Ung thư vú | 176 | 176 | 176 |
| Ung thư biểu mô tế bào gan | 93 | 93 | 93 |

Điều này xác nhận đầy đủ các **liên kết đã biết** của hai bệnh trong CSV chuẩn khi đối chiếu với TDRC. Nó chưa xác định liên kết nào tác giả DHGCMDA thực sự đã giữ để huấn luyện trong lần tạo Bảng 5–6. [Tập ma trận và từ điển TDRC trong repo](../faithful_repro/lit/TDRC/datav2.zip) · [Bài TDRC](https://doi.org/10.1093/bib/bbaa140)

**RBMMMDA chỉ cung cấp ID số trong phụ lục huấn luyện.** Đếm trực tiếp 1.680 bộ ba với 321 ID miRNA và 171 ID bệnh thực sự xuất hiện, còn CSV chuẩn DHGCMDA có 324 và 174 ID hoạt động. Bài RBMMMDA nêu kích thước 322 và 174; đó cũng là giá trị ID lớn nhất trên hai trục của bảng tính. Xét mọi ánh xạ một-một từ các ID hoạt động của RBMMMDA sang DHGCMDA trên từng trục, và cho phép cả 24 hoán vị kênh. [Phương pháp RBMMMDA](https://doi.org/10.1038/srep13877) · [Supplementary Table 4, XLS](https://pmc-oa-opendata.s3.amazonaws.com/PMC4561957.1/srep13877-s5.xls)

Với một cặp ID muốn ghép, số bộ ba chung của mỗi loại bị chặn bởi số liên kết nhỏ hơn của hai ID ở loại đó. Giải bài toán gán một-một để tối đa hóa tổng các cận. Có thể tính riêng theo trục miRNA hoặc trục bệnh. Để siết cận, phân bốn loại giữa hai trục, chặn mỗi loại đúng một lần rồi lấy kết quả nhỏ nhất trong 16 cách phân. Với hoán vị 4/1/2/3, cận trên là **1.671**. Một ánh xạ cụ thể ghép được **1.669** bộ ba, đã kiểm lại bằng giao hai tập bộ ba theo ID. Trong 23 hoán vị còn lại, cận trên lớn nhất chỉ **1.456**. Do đó chỉ hoán vị 4/1/2/3 có thể đạt giao lớn nhất trong phép kiểm. Số bộ ba trùng tối ưu còn nằm trong khoảng 1.669–1.671. Bằng chứng hiện có chưa xác định danh tính của từng ID.

Ngay cả theo cận thuận lợi nhất, ít nhất 9 bộ ba phía RBMMMDA và 8 bộ ba phía DHGCMDA nằm ngoài phần chung của một ánh xạ một-một. Vì thế chênh lệch tổng bằng một không thể được giải thích chỉ bằng đổi ID và xóa một dòng. Quy tắc gộp hoặc tách thực thể là giả thuyết khác, cần bảng đối chiếu ID hoặc tên gốc. Ánh xạ số xuất ra là một nghiệm trên cấu trúc đồ thị và chưa chứng minh tên sinh học cho từng ID.

Chạy `.venv/Scripts/python -B paper_repro/check_v20_training_lineage.py` để đối chiếu TDRC. Thêm `--rb-xls <đường_dẫn_srep13877-s5.xls>` để kiểm hash phụ lục, tính cận và in hai bảng ánh xạ của nghiệm 1.669. [Mã tái kiểm](../paper_repro/check_v20_training_lineage.py)

<a id="toi-uu-rb-v20"></a>

### Chứng minh giao tối đa bằng 1.669 bộ ba

Giữ nguyên hai tệp, quy tắc ghép ID một-một trên mỗi trục và hoán vị kênh tối ưu 4/1/2/3. Với mỗi dòng dưới đây, tạm cấm một cặp ID và tính lại cận bằng bài toán gán. Loại trong cột cuối là mã gốc RBMMMDA.

| Cặp ID bị cấm (RBMMMDA → DHGCMDA) | Cận trên khi cấm | Cách tính |
|---|---:|---|
| miRNA 40 → 14 | 1.651 | Tính cả bốn loại theo miRNA |
| bệnh 18 → 145 | 1.669 | Tính loại 1–2 theo bệnh, loại 3–4 theo miRNA |
| bệnh 20 → 364 | 1.655 | Tính cả bốn loại theo bệnh |

Mọi nghiệm đạt ít nhất 1.670 phải giữ cả ba cặp. Khi giữ chúng, chia các bộ ba thành ba nhóm rời nhau. Nhóm có cả hai đầu đã cố định khớp **4** bộ ba. Nhóm tính theo miRNA gồm các cạnh có bệnh đã cố định và miRNA còn tự do, cộng với loại 1–3 của các cạnh có hai đầu tự do. Cận nhóm này là **1.287**. Nhóm tính theo bệnh gồm các cạnh có miRNA đã cố định và bệnh còn tự do, cộng với loại 4 của các cạnh có hai đầu tự do. Cận nhóm này là **378**. Mỗi đầu tự do phải dùng một ánh xạ chung cho cả nhóm mình phụ trách. Tổng ba cận bằng **1.669**, loại khả năng đạt 1.670. Vì đã có bảng ánh xạ thực tế đạt đúng 1.669 và 23 hoán vị kênh khác chỉ đạt tối đa 1.456 theo cận, bài toán đã có giá trị tối ưu chính xác.

Mã kiểm lại từng cận gán bằng các số nguyên cho mỗi hàng và mỗi cột. Tổng của hai số tại mỗi ô phải lớn hơn hoặc bằng điểm của ô đó, và tổng tất cả các số phải bằng điểm của phép gán tìm được. Kiểm chéo bằng một phép tính riêng từ các dòng dữ liệu, dùng bộ đếm và phép ghép thưa, cũng cho ba cận khi cấm và ba phần 4, 1.287, 378. Giao tối ưu để lại **11** bộ ba riêng phía RBMMMDA và **10** phía DHGCMDA. Những con số này tính trên ID số của hai tệp dưới ràng buộc một-một.

| Bệnh trong từ điển DHGCMDA | ID RBMMMDA → ID DHGCMDA | Cận nếu cấm cặp ID bệnh | Bộ ba trùng trong nghiệm đã lưu bằng mã tái kiểm |
|---|---|---:|---:|
| Ung thư vú | 3 → 50 | 1.599 | 176/176 |
| Ung thư biểu mô tế bào gan | 2 → 59 | 1.649 | 93/93 |

Hai cận khi cấm đều dưới 1.669. Vì vậy hai cặp ID bệnh xuất hiện trong **mọi** ánh xạ tối ưu của bài toán. Tỷ lệ 176/176 và 93/93 được đếm trên **một** nghiệm cụ thể. Tên của từng miRNA vẫn có thể mơ hồ ngay cả khi biết giá trị tối ưu. Ví dụ, trong CSV release, miR-153 (ID 144) và miR-488 (ID 253) có đúng cùng bốn cặp bệnh–loại. Cả hai ID đều được dùng trong nghiệm đã kiểm. Đổi chỗ hai ID tạo thêm một nghiệm đạt 1.669. Điều này giới hạn việc dùng cấu trúc đồ thị để gán tên miRNA trong Bảng 5–6. Chứng minh trên chỉ xét dữ liệu liên kết đã biết. Việc tái hiện thứ hạng dự đoán vẫn cần điểm và tập ứng viên của lần công bố. [Mã chứng minh và ánh xạ số](../paper_repro/check_v20_training_lineage.py)

### Thay tệp ca bệnh trước khi huấn luyện có che được hai bệnh khỏi đầu vào?

Đã chạy hai lần hàm `prepare_data_optimized` của bản phát hành `06f9ba3` trong một thư mục tạm. Ở điều kiện thứ hai, chép nội dung `_forcasestudy.csv` vào đúng tên tệp chuẩn mà loader đọc. Bốn tệp tương đồng vẫn lấy trực tiếp từ cùng commit. Cả ba log có tensor xếp hạng đã truy nguồn ở trên đều ghi đọc CSV chuẩn. Phép đối chứng ở đây chỉ chạy bộ nạp và bước dựng đồ thị trước huấn luyện. [Bộ nạp đã khóa](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/prepareData.py) · [Kiểm nguồn ba tensor](../paper_repro/check_case_tensor_origin.py)

Ma trận nhãn scalar giảm từ **1.498 xuống 1.314 cặp dương**. Chỉ hai cột thay đổi: ung thư vú (ID 50) mất cả 136 cặp, ung thư phổi (ID 236) mất cả 48 cặp. Cột ung thư biểu mô tế bào gan (ID 59) giữ nguyên. Hai ma trận tích hợp `IM` và `ID` do loader tính lại có thay đổi. Bốn ma trận đọc từ tệp, trong đó có `m_ss` lấy từ `M_GSM.txt`, bằng nhau từng phần tử ở hai điều kiện. Mã huấn luyện dùng `m_ss` trong view thứ nhất của miRNA. [Mã huấn luyện phát hành](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/main_experiments_hetero1.py)

**Kiểm tra lượng thông tin còn lại.** `M_GSM` khớp kernel Gaussian của ma trận **nhị phân** có 5.430 liên kết. Che hai cột bệnh trong ma trận nhị phân, còn 5.096 liên kết ở 381 cột. Từ kernel float32 mà loader trả về, lấy log để suy ra khoảng cách Hamming giữa các hàng miRNA. Sau khi trừ phần khoảng cách của 381 cột đã biết, khoảng cách còn lại là 0, 1 hoặc 2, đúng với hai bit bị che. Bốn kiểu hàng tạo thành bốn đỉnh của một hình vuông. Có tám cách gán hai bit khớp khoảng cách. Hệ số chuẩn hóa của kernel xác định tổng số ô dương và thu hẹp xuống **hai cách**, chỉ khác nhau ở việc đổi chỗ hai cột.

Dùng thêm tệp `D_GSM.txt` của release để kiểm khoảng cách giữa các bệnh thì chỉ còn một cách gán. Đem so với hai cột giữ riêng để chấm, cách này khớp **990/990 ô** (495 miRNA × 2 bệnh), gồm 202 ô dương cho ung thư vú và 132 cho ung thư phổi. Một phép kiểm độc lập dùng khoảng cách tới hai miRNA tham chiếu cũng thu được đúng hai cách gán trước đối chiếu và một cách sau đối chiếu. Đầu vào phụ của phép suy ngược là **381 cột nhị phân đã biết**. Riêng `D_GSM.txt` dùng ở bước đối chiếu ngoài, và loader vẫn chạy được khi thư mục thí nghiệm chỉ có bốn tệp tương đồng mà nó thực sự đọc. Kết quả xác nhận thông tin về **sự tồn tại** của liên kết trong các hiện vật công khai. Bốn loại liên kết và mức mô hình tận dụng thông tin này khi xếp hạng vẫn chưa được xác định.

**Đối chứng có tác động lên mô hình ở bước dựng đầu vào.** Giữ nguyên nhãn scalar của tệp ca bệnh, chỉ tính lại `M_GSM` sau khi che hai cột **nhị phân**. Lúc đó khoảng cách dư bằng 0 trên toàn bộ cặp miRNA. Dùng cùng mã KNN của release với 13 đỉnh mỗi siêu cạnh và một luồng BLAS, **355/495** siêu cạnh của view miRNA thứ nhất đổi thành phần. Có **920/6.435** vị trí thành viên được thay. Đây là số đo trên đồ thị trước huấn luyện. Phép kiểm chưa đo chênh lệch điểm dự đoán hoặc top 15.

**Quyết định.** Thay riêng CSV đủ để tái lập thao tác bỏ hai cột nhãn scalar. Nếu dùng nó làm bằng chứng tác giả che toàn bộ thông tin về bệnh trước khi dự đoán Bảng 5–6 thì vướng hai điểm: tệp vẫn giữ nhãn gan, và view miRNA vẫn chứa thông tin từ liên kết vú. Chưa có căn cứ chọn một trong hai cách dựng kernel làm giao thức thật của tác giả để khởi chạy lại 650 epoch. Có thể tái kiểm toàn bộ phép đối chứng bằng `.venv/Scripts/python -B paper_repro/check_case_mask_inputs.py`. [Mã đối chứng](../paper_repro/check_case_mask_inputs.py)

### Đổi M_GSM ở bước dự đoán có làm thay đổi top 15?

Ba tensor case study của fork chỉ lưu điểm. Để đo tác động ở cùng trọng số, phép thử độc lập dùng mô hình và loss tại `06f9ba3`, vòng fit toàn dữ liệu của fork tại `e7be314` và CSV ca bệnh v2.0. Mỗi seed chạy đúng 5 bước AdamW trên 1.314 cặp dương scalar cùng 13.140 cặp chưa ghi nhận được lấy mẫu, giữ kernel phát hành trong lúc fit. Sau đó chuyển sang eval và so bốn điều kiện gồm đầu vào gốc, chỉ đổi đặc trưng, chỉ đổi KNN và đổi cả hai. Kernel thay thế được tính sau khi xóa hai cột nhị phân vú và phổi. Mỗi điều kiện giữ cùng đồ thị HGT, các view còn lại và toàn bộ trọng số. Chấm đủ 495 miRNA cho từng bệnh theo điểm lớn nhất trong bốn kênh loại, mỗi miRNA xuất hiện một lần. Khi bằng điểm, ưu tiên ID nhỏ.

| Seed | Vú · tên còn trong top 15 | Phổi · tên còn trong top 15 | Gan · tên còn trong top 15 | Δ AUC tồn tại vú | Δ AUC tồn tại phổi |
|---|---:|---:|---:|---:|---:|
| 1234 | 15 | 13 | 13 | −0,00978 | −0,01749 |
| 42 | 14 | 14 | 14 | −0,00713 | −0,02738 |
| 2025 | 13 | 15 | 13 | +0,03072 | −0,00532 |

Các cột so điều kiện đổi cả hai với điều kiện gốc của cùng seed. Mọi miRNA còn trong top 15 đều giữ kênh loại cao nhất. Ở cả chín tổ hợp bệnh–seed, chỉ đổi KNN gây độ lệch cực đại của điểm loại lớn hơn chỉ đổi đặc trưng. Danh sách gan cũng thay đổi dù cột gan vẫn nguyên, phù hợp với phép can thiệp lên đồ thị miRNA dùng chung.

Phép chấm AUC thăm dò dùng kênh tồn tại trên toàn bộ 495 miRNA, so các ô dương trong ma trận nhị phân release (202 ở vú, 132 ở phổi) với các ô chưa ghi nhận của cùng cột. Khi tính lại kernel, AUC phổi giảm ở cả ba seed, còn AUC vú đổi dấu theo seed. Năm bước huấn luyện, một chiều thay đầu vào sau fit và ba seed chỉ đủ chứng minh ảnh hưởng lên dự đoán trong phép thử này. Dữ liệu chưa xác định mức sai lệch của điểm công bố hoặc cách tác giả chọn 15 ứng viên.

Hai tiến trình độc lập cho cùng 12 hash SHA-256 tensor điểm và cùng toàn bộ báo cáo. Trong mỗi seed, đưa lại đầu vào gốc sau cả ba phép thay cho tensor khớp từng bit với lượt eval cuối của vòng fit. Toàn bộ tham số và buffer trong `state_dict` giữ nguyên. Tái kiểm bằng `.venv/Scripts/python -B paper_repro/check_case_mask_scores.py`. [Mã đối chứng](../paper_repro/check_case_mask_scores.py) · [Hash, AUC và danh sách theo ID từng điều kiện](../paper_repro/evidence/case-mask-scores.json)

### Những dòng nào có thể là dự đoán cặp mới theo ma trận nhị phân v2.0?

Mục 3.6 nói mô hình dự đoán loại liên kết mới và xếp các tổ hợp miRNA–loại cho từng bệnh. Để kiểm khả năng tái hiện, phân các bộ ba chưa ghi nhận loại trong CSV chuẩn thành hai tập rời nhau theo trạng thái của cặp trong bản phát hành `06f9ba3`. Cả danh sách cạnh `mirna-disease.txt`, các ô bằng 1 trong `all_mirna_disease_pairs.csv` và các ô dương trong `multi2_all_mirna_disease_pairs.csv` đều cho đúng cùng 5.430 cặp. Toàn bộ 1.498 cặp có nhãn loại nằm trong tập này. Hai cách lọc dưới đây là giả thuyết để kiểm, vì bài chưa cung cấp danh sách ứng viên trước khi xếp. [Mô tả ca bệnh](../_pdf_text/p31.txt) · [Các dòng công bố và ID](../paper_repro/evidence/release-reproduction/case-ledger.csv)

| Tập ứng viên đem xếp | Số bộ ba ứng viên vú / gan | Dòng công bố đủ điều kiện vú / gan | Số dòng trùng cao nhất trong top 15, với hiệu chỉnh đơn điệu hai điểm, vú / gan |
|---|---:|---:|---:|
| Cặp chưa ghi nhận liên kết trong 5.430 cặp | 1.172 / 1.124 | 3 / 9 | 0 / 5 |
| Cặp đã ghi nhận liên kết, loại cụ thể chưa có trong CSV chuẩn | 632 / 763 | 5 / 4 theo tên kênh release, 4 / 3 khi đổi tên kênh 3–4 | 2 / 1 |

Cột cuối lấy mức cao nhất riêng theo bệnh trên ba tensor case study của fork và hai cách dịch kênh loại. Đơn vị trùng là đúng cả ID miRNA và loại ở bất cứ vị trí nào trong top 15. Hàm dùng điểm tồn tại và điểm loại, tăng nghiêm ngặt theo từng điểm, có thể chọn riêng cho từng loại. Cận cho phép xử lý hòa thuận lợi và được kiểm bằng danh sách đạt cận. Riêng gan trên tập cặp chưa ghi nhận, cách đọc kênh release đạt cao nhất 4/15, cách đọc lịch sử đạt 5/15. Dùng trực tiếp điểm loại hoặc tích hai điểm chỉ đạt nhiều nhất 1/15 trong toàn bộ các trường hợp.

**Bảng 5 có thể kiểm tới từng tên.** Trong 15 dòng, 11 cặp đã có liên kết nhị phân, miR-4521 thiếu ID và chỉ còn ba cặp chưa ghi nhận. Với mỗi dòng trong ba cặp đó, đếm các ứng viên cùng loại có cả hai điểm ít nhất bằng nó và ít nhất một điểm cao hơn. Chúng bắt buộc đứng trước dòng đang xét. Cộng một rồi lấy giá trị nhỏ nhất qua ba tensor và hai cách đọc tên kênh cho hạng tốt nhất có thể như sau.

| Dòng Bảng 5 | miRNA | Hạng không thể tốt hơn |
|---:|---|---:|
| 3 | hsa-mir-449b | 88 |
| 5 | hsa-mir-130a | 35 |
| 11 | hsa-mir-593 | 26 |

Vì cả ba hạng đều vượt 15, trên các tensor này, việc bổ sung ứng viên vào một danh sách đã chứa toàn bộ cặp chưa ghi nhận cũng không thể đưa ba dòng ấy vào top 15 nếu giữ quan hệ thứ tự nêu trên. Loại bớt đối thủ, dùng quy tắc điểm khác hoặc dùng checkpoint khác có thể thay đổi kết quả. Phép kiểm không cho biết tác giả đã dùng tập nào. Tái chạy bằng `.venv/Scripts/python -B paper_repro/check_case_rank_bounds.py --binary-candidates`, thêm `--existence` cho hai điểm và `--historical-types` cho cách đọc lịch sử. Hai báo cáo cũ cũng đã được chạy lại và khớp toàn bộ nội dung JSON. [48 kết quả và cận hạng theo ID](../paper_repro/evidence/case-binary-candidates.csv) · [Mã tính](../paper_repro/check_case_rank_bounds.py)

### Đổi từ điển v2.0 sang v3.2 có giải thích được hai danh sách?

Mục 3.6 ghi mô hình được huấn luyện trên HMDD v2.0. Để kiểm riêng khả năng biểu diễn danh sách, ghép 30 dòng công bố bằng đúng tên miRNA, giữ nguyên hậu tố, chuẩn hóa chữ hoa và dấu phẩy trong tên bệnh. Mỗi ô dưới đây ghi số dòng ở Bảng 5 / Bảng 6, mỗi bảng có 15 dòng. Cột cuối đếm các bộ ba đúng loại đã ghi nhận ở bất kỳ PMID nào trong danh mục tương ứng, hoặc ô nhãn dương của tensor. [Mục 3.6](../_pdf_text/p31.txt) · [Đối chiếu từng dòng](../paper_repro/evidence/case-candidate-universes.csv)

| Hiện vật | Có tên miRNA | Có liên kết với đúng bệnh | Có cả loại ghi trong bảng |
|---|---:|---:|---:|
| DHGCMDA v2.0, từ điển 495 | 14 / 15 | 11 / 6 | 6 / 2 theo tên kênh release, 7 / 3 khi đổi tên kênh 3–4 |
| SPLD v3.2, tensor 411 × 271 × 5 | 12 / 13 | 10 / 12 | 10 / 9 |
| HMDD thô, tệp `v3_*` | 15 / 15 | 13 / 12 | 13 / 9 |
| Bản lưu CUILab, tệp không tiền tố | 15 / 15 | 13 / 13 | 13 / 10 |

**Trần khớp theo tên của tensor SPLD là 12/15 ở vú và 13/15 ở gan**, dù chọn điểm và mặt nạ thế nào nếu giữ nguyên từ điển. Ba tên ngoài trục ở vú là miR-632, miR-4521 và miR-1323. Hai tên ngoài trục ở gan là miR-1469 và miR-153. Riêng miR-4521 thiếu ở cả hai từ điển mô hình đã kiểm. Hai danh mục thô chứa cả 30 tên, nhưng sự hiện diện trong tài liệu tra cứu không xác định điểm số hoặc tập ứng viên tại lúc dự đoán.

**Một dòng phân biệt hai bản tra PMID.** Với Bảng 6 dòng 10, tensor SPLD có ô dương miR-766–ung thư biểu mô tế bào gan–target. Tệp CUILab không tiền tố `target.txt` ghi đúng PMID 30130435 của bảng cho bộ ba này. Tệp HMDD `v3_alldata.txt` đã đối chiếu trước đó thiếu cả cặp theo đúng tên bệnh. Trong 25 dòng có PMID của hai bảng, số khớp cả miRNA, bệnh, loại và PMID vì thế là 22/25 ở bản không tiền tố và 21/25 ở bản `v3_*`. Đây là kiểm tra khả năng tra lại trích dẫn. Trên 25 dòng có tên trong tensor SPLD, việc bộ ba có hoặc thiếu trong tensor cũng khớp 25/25 với việc có hoặc thiếu trong các tệp loại không tiền tố. [Danh mục CUILab theo loại target](../faithful_repro/lit/cuilab_old/target.txt) · [Nghiên cứu về miR-766 và NR3C2](https://doi.org/10.1096/fj.201801151R) · [Đối chiếu nguồn SPLD trên toàn bộ dữ liệu](../faithful_repro/report/COUNCIL.md)

Lệnh `.venv/Scripts/python -B paper_repro/check_case_universes.py` xuất CSV từ các hiện vật có phiên bản Git. Đã kiểm hai trục theo ID và cả năm ma trận gốc với tensor SPLD, đối chiếu độc lập 30 dòng bằng danh sách bộ ba và chạy lại thu cùng nội dung CSV. Kết quả loại trừ việc chỉ thay từ điển 495 bằng từ điển 411 để lấy đủ hai bảng theo đúng tên. Nguồn điểm, từ điển và tập ứng viên thực tế của tác giả vẫn chưa xác định. [Mã đối chiếu](../paper_repro/check_case_universes.py)

### Xác định trục của hai ma trận tương đồng 853 và 591

Hai phụ lục S2–S3 của Li và cộng sự (GCAEMDA, 2021) cho tên theo thứ tự của 853 miRNA và 591 bệnh. Để kiểm thứ tự đó trên các tệp đi kèm DHGCMDA ở commit `06f9ba3`, đã so từng ô của hai hiện vật độc lập với danh sách tên. Ma trận tương đồng trình tự S4 khớp `HMDD_data/MDAv2.0/m_ss.xlsx`, sai số tuyệt đối lớn nhất 9,44 × 10⁻¹⁶. Ma trận tương đồng ngữ nghĩa S5 khớp `dis_sem_sim_2.0.csv`, sai số lớn nhất 9,99 × 10⁻¹⁶. Hai phép kiểm này cho căn cứ dùng thứ tự tên đã công bố cho hai ma trận tương đồng lớn. [GCAEMDA](https://doi.org/10.1371/journal.pcbi.1009655) · [S2, tên miRNA](https://doi.org/10.1371/journal.pcbi.1009655.s002) · [S3, tên bệnh](https://doi.org/10.1371/journal.pcbi.1009655.s003) · [S4, ma trận trình tự](https://doi.org/10.1371/journal.pcbi.1009655.s004) · [S5, ma trận ngữ nghĩa](https://doi.org/10.1371/journal.pcbi.1009655.s005)

**Phạm vi ghép sang v2.0.** Ghép đúng tên sau chuẩn hóa hoa/thường, dấu phẩy và khoảng trắng của tên bệnh cho 406/495 ID miRNA và 293/383 ID bệnh. 293 ID bệnh tương ứng 290 tên. Ba cặp ID trùng tên được giữ nguyên trong CSV, chỉ 287 tên bệnh ghép một-một được dùng để so ma trận. Trên 82.215 cặp miRNA ngoài đường chéo của phần giao, S4 và tệp `M_GSM.txt` mà trainer đọc lệch trung bình 0,26965; 82.198 cặp lệch quá 10⁻⁶. Trên 41.041 cặp bệnh, S5 lệch `D_SSM1.txt` trung bình 0,00772 và lệch `D_SSM2.txt` trung bình 0,01435. Ngay cả ở nơi biết tên, phép cắt đúng hàng và cột từ các phụ lục này chưa tạo lại những đầu vào runtime đó. [Bảng tên và ID, đánh số từ 1](../paper_repro/evidence/large-axes-v20.csv) · [Kết quả so từng ma trận](../paper_repro/evidence/large-axes-check.json)

**Kiểm riêng ma trận liên kết.** S1 và ma trận điều hòa trong DHGCMDA đều có 12.446 cặp được ghi nhận. Khi so tại cùng tọa độ, có 12.267 cặp chung, 179 cặp riêng ở mỗi phía. Toàn bộ 358 ô khác nhau nằm ở bốn cột 19, 244, 245 và 582. Đổi chỗ hai cột 244–245 giải thích trọn chênh lệch giữa hai cột đó. Phân bố số cạnh theo hàng và theo cột vẫn khác giữa hai ma trận, nên mọi phép đổi thứ tự đơn thuần đều thiếu để giải thích toàn bộ sai khác. Đối chiếu thêm theo đúng tên và bệnh trong bản CUILab không tiền tố cho 11 cạnh Aneurysm và 157 cạnh Heart Failure trên 853 tên, khớp từng miRNA ở cột 19 và 245 của DHGCMDA. Hai cột dùng cho Bảng 5–6, vú (64) và gan (77), khớp S1 trên toàn bộ 853 hàng khi xét có hay chưa ghi nhận liên kết. [S1, ma trận liên kết](https://doi.org/10.1371/journal.pcbi.1009655.s001) · [Số chênh từng cột](../paper_repro/evidence/large-axes-check.json)

**Hệ quả cho Bảng 5–6.** miR-4521 có ID 499 và ô (499, 64) mang giá trị 2 trong ma trận điều hòa. Ô dương xác nhận sự hiện diện của cặp trong dữ liệu này. Mã điều hòa 2 không xác nhận nhãn bằng chứng *target*. Theo đúng tên, trục 853 chứa 12/15 tên ở Bảng 5 và 10/15 ở Bảng 6. Nếu chỉ xét khả năng in tên sau khi bỏ hậu tố số của locus, có thêm ba tên ở vú và bốn ở gan. Mỗi tên ấy có hai ID khả dĩ, còn miR-217 vẫn thiếu. Đây là độ phủ tên giả định 15/15 và 14/15; cách gộp hai điểm số cần bằng chứng riêng. Với thông tin hiện có, có thể dùng 406 tên chung để kiểm view trình tự của release, nhưng chưa thể gán tập 853 cho lượt xếp hạng công bố. [ID của 30 dòng và các tên có hậu tố](../paper_repro/evidence/large-axes-check.json)

**Tái kiểm.** Tải năm XLSX do PMC lưu cùng bài GCAEMDA. Chương trình kiểm SHA-256 cả năm tệp trước khi đọc. CSV dẫn xuất từ S2–S3 giữ tên gốc của Li và cộng sự, bổ sung ID đánh số từ 1 và cột ghép tên DHGCMDA. Hai lần tạo CSV cho kết quả giống từng byte. Phép đọc XML riêng của S1–S3 xác nhận dãy tên, giao 12.267 cạnh và vị trí bốn cột khác nhau. [Mã kiểm](../paper_repro/check_large_case_axes.py)

```powershell
$gcaFolder = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("gcaemda-" + [guid]::NewGuid()))
1..5 | ForEach-Object {
    $name = "pcbi.1009655.s{0:D3}.xlsx" -f $_
    Invoke-WebRequest "https://pmc-oa-opendata.s3.amazonaws.com/PMC8694430.1/$name" -OutFile (Join-Path $gcaFolder.FullName $name)
}
.venv/Scripts/python -B paper_repro/check_large_case_axes.py $gcaFolder.FullName --crosswalk (Join-Path $gcaFolder.FullName "axes.csv")
```

### Bảy tên có hai locus trên trục 853

Trong miRBase v22, mỗi cặp tên có hậu tố `-1` và `-2` ở bảy dòng này mang hai accession tiền chất (MI) phân biệt và có ít nhất một accession sản phẩm trưởng thành (MIMAT) chung. Riêng hai tiền chất miR-133a có cả hai accession trưởng thành chung. Bảng dưới đối chiếu trực tiếp hai hàng của các ma trận lớn, giữ đúng thứ tự locus 1 rồi locus 2. Mã 0 biểu thị chưa ghi nhận liên kết; −1, 1 và 2 là mã điều hòa. Hai cột cuối đếm số ô khác nhau trong 853 cột của từng ma trận tương đồng, dùng dung sai tuyệt đối 10⁻¹². [Nguồn miRBaseConverter đã khóa, bảng v22](https://github.com/taoshengxu/miRBaseConverter/tree/78153c95bd3547ac1e115e43a240371dc7b3adcd) · [Accession và đối chiếu từng dòng](../paper_repro/evidence/case-loci.json)

| Bảng, dòng | miRNA | Hai ID lớn | Mã tại bệnh đang xét | Số bệnh khác trạng thái có/chưa ghi nhận trên 591 bệnh | Số ô khác ở view trình tự | Số ô khác ở view chức năng |
|---|---|---|---|---:|---:|---:|
| 5, 10 | miR-30c | 283 / 284 | 2 / 2 | 2 | 0 | 853 |
| 5, 12 | miR-125b | 67 / 68 | 2 / 2 | 12 | 453 | 853 |
| 5, 15 | miR-24 | 250 / 251 | 2 / −1 | 12 | 0 | 853 |
| 6, 1 | miR-196a | 201 / 202 | 1 / 1 | 27 | 349 | 853 |
| 6, 11 | miR-153 | 161 / 162 | 0 / 0 | 3 | 805 | 853 |
| 6, 13 | miR-19b | 213 / 214 | 2 / 1 | 42 | 0 | 853 |
| 6, 14 | miR-133a | 130 / 131 | 0 / 0 | 5 | 0 | 0 |

Ở chính bệnh của từng dòng, cả bảy cặp đều đồng ý về **sự tồn tại**. Riêng miR-24 ở vú và miR-19b ở gan mang hai mã điều hòa khác nhau tùy locus. Ngay cả khi hai hàng tương đồng giống nhau như ở miR-133a, các liên kết với năm bệnh khác vẫn phân biệt hai ID.

**Ảnh hưởng khi dựng đầu vào có tên.** Giữ cố định 406 miRNA và 287 bệnh ghép một-một, rồi thêm bảy hàng ứng viên, mỗi tên chọn một trong hai locus. Duyệt đủ 2⁷ = 128 lựa chọn cho 8 ma trận trình tự phân biệt, 64 ma trận tương đồng chức năng, 128 ma trận liên kết có dấu và 128 ma trận liên kết nhị phân. Phép kiểm độc lập đọc S4 từ GCAEMDA xác nhận đúng các hàng trình tự khác nhau. Chỉ cần xét từng hàng ứng viên so với các cột cố định đã phân biệt được cả 128 ma trận nhị phân. Đây là độ nhạy của đầu vào khi dựng lại từ bộ 853. Ảnh hưởng lên điểm và top 15 của lượt công bố vẫn chưa biết. [Phụ lục S4 của GCAEMDA](https://doi.org/10.1371/journal.pcbi.1009655.s004)

**Dùng đồ thị của release 495 để thử phân biệt locus.** Trong 287 bệnh ghép một-một, dành riêng bệnh vú, gan và các cột từng lệch giữa S1 và DHGCMDA; còn 282 bệnh. So hàng nhị phân của mỗi tên trong release 495 với từng locus, hợp và giao của hai locus trên các bệnh này. Chỉ miR-30c có một hàng khớp đủ 282/282: trong cả 853 ứng viên, chỉ ID 284 (miR-30c-2) khớp, gồm 15 liên kết đã ghi nhận. Nhưng trên năm bệnh giữ riêng, ID 284 khớp 4/5. Riêng Vascular Diseases có cạnh ở cả hai locus của bộ lớn và chưa ghi nhận ở hàng miR-30c của bộ nhỏ. Đây cũng là một trong bốn cột mà S1 và DHGCMDA từng lệch. Với sáu tên còn lại, cả bốn quy tắc đều có sai khác ngay trên 282 bệnh. Vì vậy chưa đủ căn cứ chọn locus mặc định cho một lượt fit tái hiện.

**Dòng miR-217 của Bảng 6.** Tra accession tiền chất MI0000293 và cả hai accession trưởng thành MIMAT0000274, MIMAT0037308 qua 22 phiên bản lưu từ v6 tới v22. Các tên thu được là `hsa-mir-217`, `hsa-miR-217-3p` và `hsa-miR-217-5p`; cả ba đều vắng trên trục 853 sau chuẩn hóa hoa/thường. PMID 23471579 nghiên cứu cụm miR-216a/217. Việc có miR-216a trên trục do đó chưa giải quyết được ID của miR-217. Tương tự, PMID 24377574 ghi rõ miR-196a2, cung cấp căn cứ về locus được nghiên cứu trong trích dẫn; điểm đứng đầu Bảng 6 vẫn chưa nối được với ID 202 trong ma trận lớn. [Nghiên cứu cụm miR-216a/217](https://pubmed.ncbi.nlm.nih.gov/23471579/) · [Nghiên cứu miR-196a2](https://pubmed.ncbi.nlm.nih.gov/24377574/)

Tái kiểm bằng `.venv/Scripts/python -B paper_repro/check_case_loci.py <đường_dẫn_R/sysdata.rda>` trong môi trường có `rdata`. Chương trình kiểm SHA-256 của archive rồi đọc các ma trận đã khóa bằng Git. Hai tiến trình cho JSON giống từng byte; đối chiếu lại bằng CSV nhị phân ba cột của release cho cùng số ô lệch ở cả bảy hàng. [Mã kiểm](../paper_repro/check_case_loci.py) · [Kết quả và các bệnh giữ riêng](../paper_repro/evidence/case-loci.json)

### Tái tính ma trận tương đồng trình tự S4 từ miRBase

GCAEMDA mô tả dùng trình tự từ miRBase và thuật toán Needleman–Wunsch. Từ ma trận S4 đã công bố, chúng tôi suy ra một công thức đủ để tái tính **727.609/727.609 ô** từ trình tự, theo đúng thứ tự 853 tên ở S2. Khi nhân điểm với 42 và làm tròn, cả 727.609 tử số nguyên đều khớp. Đây là công thức xác nhận được trên hiện vật; mã nguồn đã sinh S4 và cấu hình mà tác giả DHGCMDA dùng để chấm các bảng vẫn chưa được định danh. [GCAEMDA, mục miRNA sequence similarity](https://doi.org/10.1371/journal.pcbi.1009655) · [S4 gốc](https://doi.org/10.1371/journal.pcbi.1009655.s004)

1. Lấy bảy nucleotide từ vị trí 2 đến 8 (đánh số từ 1) của từng sản phẩm trưởng thành, theo thứ tự `Mature1`, `Mature2` trong miRBaseConverter v22. Trong 853 tiền chất có 342 tên có một sản phẩm và 511 tên có hai sản phẩm.
2. Căn chỉnh toàn cục hai đoạn bảy nucleotide. Cho +2 khi khớp, −1 khi khác và −1 cho mỗi nucleotide khoảng trống. Gọi điểm tối ưu là A. Điểm tương đồng của hai đoạn bằng (A + 7)/21.
3. Khi cả hai tiền chất có hai sản phẩm, lấy trung bình điểm của cặp thứ nhất với thứ nhất và cặp thứ hai với thứ hai. Khi ít nhất một bên chỉ có một sản phẩm, chỉ so cặp thứ nhất với thứ nhất. Giữ thứ tự sản phẩm lưu trong archive, kể cả khi một sản phẩm ở nhánh 3p và bên kia ở nhánh 5p.

Một phép tính dùng Biopython so với `m_ss.xlsx` ở commit release cho sai số tuyệt đối lớn nhất 1,11 × 10⁻¹⁶. Phép kiểm độc lập dùng quy hoạch động tối thiểu hóa chi phí sửa chuỗi (thay thế 3, chèn hoặc xóa 2) và đọc lại S2, S4 trực tiếp từ XLSX của GCAEMDA. Sai số lớn nhất so với S4 là 9,44 × 10⁻¹⁶, không có tử số nào lệch. [Archive miRBaseConverter đã khóa](https://github.com/taoshengxu/miRBaseConverter/tree/78153c95bd3547ac1e115e43a240371dc7b3adcd) · [Mã tái tính](../paper_repro/check_s4_sequence.py)

**Áp dụng công thức lên từ điển 495 ID v2.0.** Cho mỗi ID, ưu tiên tên tiền chất v22 trùng chính xác. Nếu chỉ có các tên mang hậu tố số, chỉ nhận khi mọi lựa chọn cho cùng bộ đoạn bảy nucleotide theo cùng thứ tự. Nếu v22 thiếu cả hai cách ghép, tra tên và locus qua các phiên bản cũ, rồi kiểm lại accession tiền chất trong v22. Điều kiện đồng nhất ở đây áp dụng riêng cho việc tính ma trận trình tự.

| Kết quả ghép | Số ID |
|---|---:|
| Khớp tên trực tiếp trong v22 | 415 |
| Tên locus có hậu tố số cho cùng đầu vào tính điểm | 39 |
| Truy được qua accession lịch sử và cho cùng đầu vào | 7 |
| Các lựa chọn cho đầu vào khác nhau | 24 |
| Thiếu ánh xạ hoặc accession không còn trong v22 | 10 |

Đã lưu ma trận **461 × 461**, kèm ID gốc đánh số từ 1, tử số nguyên và mẫu số 42. Phép tính độc lập khớp toàn bộ 212.521 tử số. Trên 106.030 cặp ID phân biệt, so ma trận này với `M_GSM.txt` mà trainer release đọc cho sai khác tuyệt đối trung bình **0,27113**; **106.006 cặp** lệch trên 10⁻⁶. Vì vậy có thể tái tạo S4 và phần xác định được của view trình tự v2.0. Việc xác nhận view thực sự dùng trong lần công bố còn cần hiện vật chạy có ID. [Ma trận NPZ](../paper_repro/evidence/s4-v20-partial.npz) · [Kết quả và quyết định ghép tên](../paper_repro/evidence/s4-sequence-check.json)

Để tái kiểm, dùng Python có `rdata`, Biopython và archive `R/sysdata.rda` ở commit miRBaseConverter nêu trên. Chạy `.venv/Scripts/python -B paper_repro/check_s4_sequence.py <đường_dẫn_R/sysdata.rda> --matrix <đầu_ra.npz>`. Tệp JSON được in qua stdout. Phép tính không cần checkpoint.

### Tái tính ma trận tương đồng bệnh S5 từ cây MeSH 2020

Ngày 04/12/2026, chúng tôi tái tính **349.281/349.281 ô** theo thứ tự 591 tên bệnh công bố ở S3. Sai số tuyệt đối lớn nhất so với S5 gốc là **1,03 × 10⁻¹⁵**. Trong 174.345 cặp bệnh phân biệt, cả 32.249 cặp có điểm dương đều khớp trong ngưỡng 10⁻¹². So với `dis_sem_sim_2.0.csv` ở release DHGCMDA `06f9ba3`, sai số lớn nhất là 1,11 × 10⁻¹⁶. GCAEMDA mô tả dùng đồ thị MeSH. Việc xác định bản cây và quy tắc dưới đây dựa trên đối chiếu đầu ra. [Bài GCAEMDA](https://doi.org/10.1371/journal.pcbi.1009655) · [Tên bệnh S3](https://doi.org/10.1371/journal.pcbi.1009655.s003) · [Ma trận S5](https://doi.org/10.1371/journal.pcbi.1009655.s005)

Dùng bản cây `mtrees2020.txt` theo thứ tự dòng của archive. Tra tên bệnh theo tên đề mục, bỏ qua hoa/thường. Với mỗi vị trí của bệnh trên cây, duyệt từ lá về gốc. Mỗi vị trí tổ tiên cách lá h bước nhận trọng số 2⁻ʰ. Khi nhiều đường dẫn đi qua cùng mã vị trí, giữ trọng số lớn nhất. Khi nhiều mã vị trí có cùng tên đề mục, giữ trọng số của mã gặp đầu tiên. Với hai bệnh, cộng trọng số của cả hai trên các tên tổ tiên chung (bao gồm chính bệnh khi thích hợp), rồi chia cho tổng trọng số của cả hai bệnh. Tên `Infection` ở hàng 285 thiếu trong bản cây này. Hàng và cột tương ứng của S5 có đường chéo bằng 1 và mọi ô khác bằng 0. [Bản cây đã khóa](https://github.com/FlyInsect/sdsp/blob/5b5b1f17dd1f595cbf867805dbb3bb64d7594672/models_and_validation/mesh_files/mtrees2020.txt)

| Phép đối chứng trên cùng S5 | Số cặp phân biệt lệch trên 10⁻¹² |
|---|---:|
| MeSH 2020 và quy tắc trên | 0 |
| Thay cây bằng MeSH 2019, cùng quy tắc | 5.781 |
| Dùng MeSH 2020, lấy trọng số lớn nhất cho mọi mã cùng tên đề mục | 763 |
| Dùng MeSH 2020, đổi riêng `Infection` thành `Infections` | 64 |

Hai cách tính độc lập, một cách cộng trên giao của hai tập tổ tiên và một cách nhân ma trận trọng số với ma trận hiện diện, cho cùng giá trị tại mọi ô. Đây là kiểm chứng hồi cứu một công thức đủ để sinh S5. S5 tự nó chưa cho biết lần huấn luyện và chấm Bảng 3–4 của DHGCMDA đã đọc tệp nào.

**Áp dụng lên 383 ID bệnh v2.0.** Có 353 ID khớp tên đề mục trực tiếp và một ID khớp duy nhất sau chuẩn hóa dấu phẩy. Ma trận con giữ nguyên **354 ID** tương ứng 351 tên đề mục. Danh sách 29 ID còn thiếu được lưu trong JSON để đối chiếu từ điển từ đồng nghĩa đúng phiên bản. Trên 62.481 cặp ID phân biệt đã xác định, công thức S5 lệch `D_SSM1.txt` ở 11.311 cặp (sai khác tuyệt đối trung bình 0,00695) và lệch `D_SSM2.txt` ở 15.199 cặp (trung bình 0,01301), với ngưỡng 10⁻⁶. Hai cách tính cũng khớp nhau trên toàn bộ 125.316 ô của ma trận con. [Ma trận kèm ID và tên đề mục](../paper_repro/evidence/s5-v20-partial.npz) · [Đối chứng và 29 ID còn thiếu](../paper_repro/evidence/s5-semantic-check.json)

Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_s5_semantic.py <mtrees2020.txt> <thư_mục_XLSX_S3_S5> --matrix <đầu_ra.npz>`. Mã kiểm tra SHA-256 của ba đầu vào trước khi tính và đọc các ma trận đối chiếu từ commit release. Bước tiếp theo là tra 29 tên bằng từ điển MeSH 2020 có mã định danh, ghi nhận các trường hợp mơ hồ và truy nguồn hai ma trận runtime trên các ID đã chắc chắn. [Mã tái kiểm](../paper_repro/check_s5_semantic.py)

### Nguồn công khai cho cả bốn ma trận đầu vào release v2.0

Ngày 04/12/2026, đã đối chiếu gói IMCMDA do Chen và cộng sự dẫn trong bài năm 2018 với DHGCMDA ở commit `06f9ba3`. Từ điển IMCMDA và release có cùng tên tại từng ID sau khi bỏ qua hoa/thường và khoảng trắng đầu cuối, đủ 495 miRNA và 383 bệnh. Ba tệp ma trận dưới đây khớp từng byte. Ma trận thứ tư tái tính được từ danh sách cặp đi kèm. [Bài IMCMDA](https://doi.org/10.1093/bioinformatics/bty503) · [Gói dữ liệu IMCMDA đã khóa](https://github.com/lazywolf007/IMCMDA/tree/1d1a63aed10c6ad560a3f14fa2fd4fab4520b390)

| Đầu vào DHGCMDA v2.0 | Hiện vật đối chiếu | Kết quả |
|---|---|---|
| `D_SSM1.txt` | Ma trận tương đồng ngữ nghĩa bệnh 1 của IMCMDA | Khớp 828.771 byte |
| `D_SSM2.txt` | Ma trận tương đồng ngữ nghĩa bệnh 2 của IMCMDA | Khớp 832.225 byte |
| `M_FSM.txt` | Ma trận tương đồng chức năng miRNA của IMCMDA | Khớp 1.290.827 byte |
| `M_GSM.txt` | Kernel Gaussian trên hồ sơ nhị phân lấy từ 5.430 cặp miRNA–bệnh IMCMDA | Sai số tuyệt đối tối đa 4,58 × 10⁻¹⁶ trên 245.025 ô, cả 245.025 ô khớp khi biểu diễn float32 |

Phép kiểm thứ hai dùng sáu phụ lục của một bài khác, lưu tại PMC. Phụ lục 1 có tên trên hai trục và khớp ma trận bệnh thứ nhất trong 5 × 10⁻¹⁰. Phụ lục 2 khớp từng byte với ma trận bệnh thứ hai. Phụ lục 3 khớp toàn bộ giá trị của ma trận chức năng miRNA. Phụ lục 4 khớp danh sách cặp IMCMDA. Phụ lục 5–6 xác nhận thứ tự cả hai trục, với khác biệt dấu phẩy tại tên bệnh ID 59. Hai công trình có thể dùng chung dữ liệu nguồn. Các đối chiếu xác nhận sự đồng nhất của hiện vật và chưa xác định đường truyền tệp giữa các nhóm. [Bài và sáu phụ lục lưu tại PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7029547/)

**Hệ quả khi đọc release.** Mã gắn nhãn đầu vào `D_SSM2` là đặc trưng bệnh–gene, trong khi nội dung tệp trùng nguyên ma trận ngữ nghĩa 2 công bố trong IMCMDA. Tương tự, đầu vào mang nhãn trình tự miRNA `M_GSM` tái tạo được từ toàn bộ mạng liên kết. Hiện đã đủ dữ liệu công khai để khôi phục bốn ma trận thô của release v2.0 theo thứ tự ID. Để gán kết quả này cho Bảng 3–4 vẫn cần bằng chứng về lần chạy công bố. [Loader tại release](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/prepareData.py)

**29 tên bệnh ngoài phép ghép trực tiếp.** Đã kiểm toàn bộ 60.666 cặp đề mục–vị trí cây giữa bản xuất Ilios và cây MeSH 2020 dùng để tái tính S5. Hai tập khớp hoàn toàn. Tra theo chuỗi term → concept → descriptor, chấp nhận duy nhất một descriptor có vị trí cây, đã bổ sung **18 ID**. Phép chiếu S5 hiện phủ **372/383 ID bệnh** tương ứng 357 đề mục, giữ nguyên mọi giá trị trên 354 ID đã công bố trước. Hai cách tính độc lập khớp toàn bộ 138.384 ô. Ghép từ mục vào đề mục chỉ xác định cách tính điểm ở độ phân giải đề mục. [Bản xuất từ điển](https://github.com/ilios/ilios/tree/c313822aad1c7da7eff714414f8c39ee79cfa213/config/dataimport) · [Ma trận kèm ID và đề mục](../paper_repro/evidence/s5-v20-entry-terms.npz)

11 tên còn lại chưa có ánh xạ theo quy tắc trên. Trong **cả hai** ma trận bệnh của release, 11 hàng tương ứng đều bằng 1 ở đường chéo và 0 ở mọi ô khác. Cả 16 cặp ID được ghép vào cùng một đề mục đều có hai hàng giống hệt nhau trong cả hai tệp. Việc giải nghĩa tiếp 11 tên phục vụ phép chiếu MeSH và diễn giải. Bước tái chạy release đã dùng đủ 383 hàng. [Kết quả và ánh xạ từng ID](../paper_repro/evidence/v20-view-lineage.json)

**Tái chạy bước AdamW đầu tiên.** Trong thư mục dữ liệu tạm, đặt ba tệp từ IMCMDA, ma trận GIP vừa tính và CSV nhãn bộ ba từ release. Loader và trainer gốc đọc thư mục này trên CPU. Ở fold 1 của C1, seed 1234, các ID test dương và âm khớp với phân hoạch đã lưu. Cả bốn tensor view sau tiền xử lý và tensor liên kết khớp từng byte với dấu vết C1 trước đây. Sau một bước AdamW, độ thay đổi của cả 79 tensor tham số cho cùng SHA-256 như dấu vết đó. Lượt thử đầu tiên chỉ đặt số luồng trong PyTorch đã khớp đầu vào nhưng lệch hash bước tối ưu. Khi đặt cả OpenMP và MKL ở hai luồng trước khi nạp thư viện, phép kiểm khớp đến bước AdamW. Đối chứng này xác nhận mốc tính toán đầu tiên của C1, vẫn còn thiếu fold và scorer gắn với lần công bố Bảng 3–4. Mốc tiếp theo là đối chiếu nguồn và thứ tự ID của bốn đầu vào trên trục 411 miRNA × 271 bệnh của v3.2.

Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v20_view_lineage.py <thư_mục_cache> --replay --matrix <đầu_ra.npz>`. Lần chạy đầu tải dữ liệu công khai theo phiên bản và kiểm SHA-256. Các lần chạy sau dùng cache đã xác minh. [Mã tái kiểm](../paper_repro/check_v20_view_lineage.py)

### Tái tính MISIM v2.0 và truy bốn đầu vào của K*/T* trên HMDD v3.2

Ngày 04/12/2026, đã dựng lại ma trận tương đồng chức năng miRNA từ workbook nguồn HMDDv3, bảng ánh xạ MeSH UI và cây MeSH 2019. Giữ nguyên hoa/thường trong tên miRNA gốc, ghép tên bệnh qua UI tới đề mục MeSH và loại các liên kết trùng theo miRNA–đề mục. Kết quả là **1.044 miRNA, 613 đề mục bệnh và 14.250 liên kết phân biệt**, khớp số liệu công bố của MISIM v2.0. Tính trọng số tổ tiên và độ tương đồng ngữ nghĩa của từng cặp bệnh, sau đó áp dụng công thức MISIM dùng các tập bệnh liên kết với mỗi miRNA. Với thứ tự tên miRNA được sắp trước khi so điểm, cả **1.089.936 ô** khớp bảng S3 của TLSEA trong sai số tuyệt đối tối đa **5,01 × 10⁻¹³**. Tệp tải từ PMC mang đuôi XLSX và chứa bảng số phân cách bằng tab. [Bài MISIM v2.0](https://doi.org/10.1093/nar/gkz328) · [Nguồn phụ lục TLSEA](https://pmc.ncbi.nlm.nih.gov/articles/PMC10185877/) · [S3 dùng để tái kiểm](https://pmc-oa-opendata.s3.amazonaws.com/PMC10185877.1/Table3.XLSX)

Tất cả **411 tên** trên trục miRNA của SPLD khớp duy nhất với tên trong danh mục tái dựng. Cắt theo đúng tên, điểm tính từ công thức lệch tối đa 4,87 × 10⁻⁸ so với CSV SPLD. Cả 32 ô lệch trên 10⁻⁹ đều có điểm dương nhỏ hơn 10⁻⁴. Một quy tắc xuất số đủ để tạo lại **168.921/168.921 ô CSV** từ S3 là lấy ba chữ số có nghĩa cho điểm nhỏ hơn 10⁻⁴ và làm tròn thập phân half-up tới chín chữ số sau dấu phẩy cho các điểm còn lại. Đây là quy tắc suy ra khi đối chiếu kết quả. SPLD công bố đã lấy dữ liệu chức năng từ MISIM 2.0. [Bài SPLD](https://doi.org/10.1093/bib/bbac390) · [Ánh xạ từng miRNA và kết quả](../paper_repro/evidence/v32-view-lineage.json)

**Kiểm tra phần trùng với mẫu test.** Giữ đúng tên bệnh trong workbook và chỉ nhận ánh xạ đến một đề mục duy nhất. 257/271 tên bệnh SPLD đáp ứng điều kiện này. Trong 8.735 cặp dương SPLD, xác nhận được 7.818 cặp miRNA–đề mục có trong tập nguồn dùng tính MISIM. Kiểm trực tiếp danh sách test dương của từng fold cho thấy K* và T* dùng cùng ID. Lần lượt có **1.408, 1.399, 1.411, 1.392 và 1.419** cặp trùng nguồn trên 1.571 cặp test dương mỗi fold. Tổng cộng xác nhận được **7.029/7.855 (89,48%)**. Phép đo xét sự tồn tại của cặp. Ảnh hưởng tới điểm dự đoán loại liên kết cần một đối chứng riêng.

| Đầu vào thô trong cấu hình standard, seed 1234 | Phép kiểm trên toàn ma trận |
|---|---|
| `M_FSM.txt` | CSV chức năng SPLD đi qua float32. Đã xác nhận công thức, thứ tự 411 ID và quy tắc biểu diễn số ở trên. |
| `M_GSM.txt` | Kernel Gaussian tính trên hồ sơ liên kết nhị phân dùng đủ 8.735 cặp dương. |
| `D_SSM1.txt` | CSV ngữ nghĩa SPLD trên 271 ID bệnh đi qua float32. Ô đường chéo duy nhất lớn hơn 1 thuộc ID 75 (đánh số từ 1), Metabolic Syndrome, giá trị CSV là 1,1904761904761905. |
| `D_SSM2.txt` | Cùng nội dung và SHA-256 với `D_SSM1.txt`. |

Cả bốn tệp được tạo lại đều khớp SHA-256 trong manifest mà hai cấu hình K* và T* lưu. Hai trục tên và năm kênh nhãn đã được kiểm theo các ID hàng, cột trên snapshot. Kết quả xác nhận đầu vào của hai lượt thích nghi v3.2 đã chạy. Việc nhận diện bốn view trong lần chấm Bảng 3–4 của DHGCMDA vẫn cần hiện vật gắn trực tiếp với lần công bố. Bước nghiên cứu còn lại trên trục bệnh là xác định quy tắc nào tái tạo được `DSSM3.2_3.csv`, gồm cả ô đường chéo bất thường. [Mã kiểm chứng](../paper_repro/check_v32_view_lineage.py)

Chạy `.venv/Scripts/python -B paper_repro/check_v32_view_lineage.py <thư_mục_cache>` để tái kiểm. Chương trình kiểm SHA-256 của S3, đọc dữ liệu nguồn đã khóa trong Git và xuất JSON sang stdout.

### Phân biệt phiên bản MeSH cho ma trận bệnh SPLD v3.2

Trên cùng **204 tên bệnh** trùng trực tiếp với đề mục của cả sáu bản cây 2017–2022, so từng cặp bệnh phân biệt theo một điều kiện đơn giản. Nếu hai đường dẫn trên cây có ít nhất một tổ tiên chung, kể cả chính đề mục, dự đoán ô tương đồng dương. Đối chiếu 20.706 cặp với CSV SPLD, số ô SPLD dương mà phép kiểm bỏ sót theo từng năm lần lượt là **354, 276, 276, 120, 106 và 0**. Số ô SPLD bằng 0 bị dự đoán dương đều bằng 0. Dùng mã vị trí hoặc tên đề mục làm khóa tổ tiên cho cùng các số đếm này. Ví dụ, ID 160 và 217 có điểm 0,301880 trong SPLD và có tổ tiên chung trong bản 2022 sau khi chưa có trong bản 2021. Đây là bằng chứng phân biệt sáu phiên bản trên phần tên đối chiếu được. [Cây MeSH 2022 đã khóa](https://github.com/xieguigang/mzkit/blob/80458b39cab8d99de5b10beae509991b9dc3cbdc/Rscript/Library/mzkit_app/data/mtrees2022.bin) · [Kết quả từng năm](../paper_repro/evidence/v32-disease-support.json)

Mở rộng tới cả **206/271** tên ghép trực tiếp ở bản 2022, trong 21.115 cặp phân biệt có đúng **5.828 cặp dương**. Vị trí của toàn bộ ô dương và ô bằng 0 đều khớp. Dùng quy tắc trọng số tổ tiên đã tái tạo S5 của GCAEMDA trên cây 2022 lại cho sai khác trên 10⁻⁹ ở cả 5.828 cặp dương, sai khác tuyệt đối trung bình **0,12590** trên các cặp này. Thêm nữa, với mọi công thức lấy tổng trọng số của hai bệnh trên giao tổ tiên chia cho tổng trọng số hai bên, tự so một bệnh có tổng trọng số dương luôn cho 1. Đường chéo ID 75 trong tệp SPLD bằng **25/21** ở độ chính xác float64. Vì vậy, một công thức kiểu này hoặc trung bình có trọng số chuẩn hóa của các công thức như vậy cần quy tắc bổ sung mới có thể tạo toàn bộ tệp. Căn cứ hiện tại ưu tiên kiểm hai thành phần ngữ nghĩa mô tả trong bài SPLD trên cây 2022, đồng thời giữ riêng 65 tên thiếu ghép trực tiếp và ô đường chéo này. [Bài SPLD](https://doi.org/10.1093/bib/bbac390) · [Mã tái kiểm](../paper_repro/check_v32_disease_support.py)

Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v32_disease_support.py <thư_mục_cache>`.

### Kiểm hai thành phần điểm và ánh xạ tên bệnh v3.2

Trên MeSH 2022 và 206 tên ghép trực tiếp, đã kiểm các phương trình (1)–(7) của SPLD. Thành phần DSS1 suy giảm trọng số theo khoảng cách với hệ số 0,5. Thành phần DSS2 dùng trọng số thông tin −log(tần suất đề mục xuất hiện trong các đồ thị bệnh). Điểm dự đoán là trung bình cộng của hai thành phần. Thử ba tập để đếm tần suất gồm 206 bệnh ghép được, 4.933 đề mục thuộc ít nhất một nhánh C, và toàn bộ 30.192 đề mục có vị trí cây. Với mỗi tập, **cả 5.828 cặp dương** đều lệch quá 10⁻⁹. Sai số tuyệt đối trung bình trên các cặp dương lần lượt là 0,11396, 0,10666 và 0,09309. [Công thức công bố](https://doi.org/10.1093/bib/bbac390)

**Một phép kiểm độc lập với tập đếm tần suất.** Có 44 bệnh chỉ có một vị trí cây và tất cả tổ tiên của chúng cũng chỉ có một vị trí. Tính DSS1 bằng phân số chính xác trên 946 cặp phân biệt của nhóm này. Với bất kỳ tập đếm nào cho trọng số thông tin hữu hạn, không âm và mẫu số dương, phần tổng trên giao tổ tiên không thể vượt phần tổng trên cả hai đường dẫn. Do đó DSS2 ≤ 1 và điểm cuối ≤ (DSS1 + 1)/2. **Chín cặp ngoài đường chéo vượt cận này**. Cặp ID 66 và 249 có DSS1 = 31/63, cận = 47/63 ≈ 0,74603, còn CSV cho 0,87427. Muốn tái tạo ô này theo trung bình ở phương trình (7) thì DSS2 phải bằng 1,25647. Kết quả loại việc chỉ đổi tập đếm tần suất khi giữ nguyên tên, cây 2022 và công thức. Việc xác định triển khai nào đã sinh CSV còn mở. [Chín cặp, mã cây và cận](../paper_repro/evidence/v32-disease-weights.json)

**Dấu hiệu để truy cách tính.** Trong 44 bệnh trên, 134 cặp dương tạo thành 28 nhóm khi phân theo độ dài hai đường dẫn và số tổ tiên chung. Ở độ chính xác của CSV, mọi điểm trong mỗi nhóm đều bằng nhau. Chín nhóm có cặp bệnh từ nhiều gốc MeSH khác nhau. Đây là quan sát hồi cứu để ưu tiên thử quy tắc dựa trên độ sâu và phần đường dẫn chung. Để kiểm chứng một quy tắc mới cần dự đoán cả các cặp có nhiều đường dẫn.

**65 tên còn thiếu.** Đã tra theo chuỗi tên HMDD → MeSH UI → tên đề mục trong nguồn 2019, rồi tra tên đề mục đó trên cây 2022. Với 46 tên, trạng thái dương/0 khớp trên cả 206 bệnh đối chiếu và toàn bộ 1.035 cặp giữa 46 tên. Mười ánh xạ khác cho kết quả mâu thuẫn với ít nhất một bệnh đối chiếu, chín tên còn lại chưa giải được theo cách này. Ví dụ, ghép `Acute Kidney Failure` với `acute kidney injury` làm lệch trạng thái dương/0 ở 95/206 cặp. Có thể dùng 46 ánh xạ làm ứng viên ở vòng kiểm điểm số tiếp theo. Việc nhiều đề mục có thể chia sẻ cùng tập tổ tiên ở mức so sánh dương/0 vẫn cho phép nhiều nghiệm. [Kết quả từng tên và lệnh tái kiểm](../paper_repro/check_v32_disease_weights.py)

Chạy `.venv/Scripts/python -B paper_repro/check_v32_disease_weights.py <thư_mục_cache>` để xuất lại JSON.

### Kiểm quy tắc đường đi trên các cặp bệnh ngoài tập suy luận

Giữ 44 bệnh và 28 kiểu đường đi của phép kiểm trước làm tập suy luận. Với hai đường đi dài (a,b) chỉ chung gốc, đặt (u=2^{1-a}+2^{1-b}). Công thức ứng viên `(2+u)/(2*(4-u))` khớp cả 34 cặp dùng để suy ra nó, nhưng chỉ khớp 3/5 cặp cùng điều kiện bên ngoài tập đó. Nới rộng sang cả 28 kiểu bằng cách tra điểm đã quan sát, khớp 17/19 cặp dương một đường đi bên ngoài. Mốc so sánh là sai số tuyệt đối ≤ 10⁻⁹. Đây là kiểm tra trên các ô khác của cùng ma trận. Một cặp kiểm có thể có một bệnh thuộc tập suy luận.

Trong 5.675 cặp dương có ít nhất một bệnh có nhiều vị trí, 3.330 cặp có đủ kiểu đường đi để tra. Lấy điểm cao nhất khớp 0/3.330, lấy trung bình tất cả tổ hợp đường đi khớp 1/3.330, lấy trung bình riêng các tổ hợp dương khớp 0/3.330. Có thể loại cả một lớp công thức mà không cần chọn phép gộp cụ thể. Nếu đầu vào chỉ gồm số đường đi mỗi bệnh và danh sách các bộ (hai độ dài đã sắp, số vị trí đầu chung), thì trong 5.694 cặp dương bên ngoài có **226 nhóm** cùng đầu vào nhưng khác điểm. Mỗi nhóm chỉ được dự đoán một giá trị. Lấy cửa sổ rộng 2 × 10⁻⁹ chứa nhiều điểm nhất trong từng nhóm cho thấy ít nhất **401 cặp** phải sai quá 10⁻⁹. Hai cặp ID 85/179 và 157/192 có cùng đặc trưng này nhưng lần lượt cho 0,571077 và 0,697907.

Khi nhóm tất cả lần xuất hiện của **cùng một đề mục** trên các đường đi ở hai bệnh, giữ độ sâu và độ dài đường đi của mỗi lần xuất hiện, có **3.340 cặp** thuộc các nhóm có ít nhất hai cặp. Không nhóm nào có độ chênh trên 2 × 10⁻⁹. Quan sát này chỉ kiểm tính nhất quán trong mẫu. Với cấu trúc chưa xuất hiện, bảng tra chưa đưa ra dự đoán.

**Đối chứng trên 46 ánh xạ ứng viên đã chọn bằng mẫu dương/0.** Lập bảng tra mới từ 206 tên trực tiếp, áp dụng cho những cặp có ứng viên và có cùng cấu trúc đề mục đã gặp. Trên 2.751 cặp dương ứng viên–trực tiếp, dự đoán được 1.278, khớp 687. Trong 23 ứng viên có điểm đối chiếu, 15 khớp mọi cặp đã chấm (1–98 cặp mỗi tên), còn 8 sai mọi cặp đã chấm. Trên 304 cặp dương giữa các ứng viên, dự đoán được 80 và khớp 28.

Trong 8 ứng viên sai, 7 tên trỏ tới đề mục đã có một ID trực tiếp khác. Cả 7 hàng CSV đều cho điểm khác hàng của ID kia ngay cả khi chỉ so với các bệnh trực tiếp thứ ba. Ví dụ, gán ID 110 Intrahepatic Cholangiocarcinoma và ID 66 Cholangiocarcinoma cùng một biểu diễn sẽ làm mất chênh lệch 0,107327 khi đối chiếu với ID 249. Thử hồi cứu thêm một nút con dưới mọi vị trí của đề mục chỉ chấm được 13 cặp thuộc hai tên, khớp một cặp. Bước ưu tiên tiếp theo là đối chiếu cách nguồn SPLD biểu diễn tên bệnh và các đường dẫn riêng cho bảy ID này, đồng thời dùng các cặp đã phân biệt được làm đối chứng cho mọi công thức trọng số mới. Kết quả này giới hạn việc dựng lại ma trận bệnh v3.2. Các chỉ số mô hình ở Bảng 3–4 vẫn giữ trạng thái tái hiện một phần.

Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v32_disease_paths.py <thư_mục_cache>`. [Mã kiểm](../paper_repro/check_v32_disease_paths.py) · [Kết quả theo ID và sai số](../paper_repro/evidence/v32-disease-paths.json)

### Truy chín cặp tên bệnh dùng chung mã MeSH trong HMDD

Trên trục 271 tên của SPLD, ghép tên chỉ bỏ phân biệt hoa/thường với tệp thô `v3_alldata.txt` và trang ánh xạ của `HMDDv3.xlsx`. Hai nguồn cùng cho 266 tên và đồng ý ở mọi trường MeSH và DOID đối chiếu. Trong đó 264 tên có mã MeSH, tạo thành 255 mã khác nhau. Có chín cặp dùng chung mã. Hai cặp bổ sung so với vòng trước là ID 166/230 và 180/231. Trình nạp v3.2 khôi phục của SPLD đọc điểm từ CSV theo thứ tự hàng và cột. Đường đi mà tác giả đã chọn cho từng tên vẫn thiếu trong các tệp đã đối chiếu. [Trình nạp SPLD](../forensics/spld_recovered/SPLDHyperAWNTF/data/MDAv3_3_GetData.py) · [Mô tả nguồn MeSH trong bài SPLD](https://academic.oup.com/bib/article/23/6/bbac390/6720405)

**Cận sai số khi chỉ dùng hai mã MeSH ghi trong HMDD.** Trên 34.716 cặp ngoài đường chéo của 264 tên, nhóm theo cặp mã không xét thứ tự. Có 831 nhóm cùng đầu vào nhưng chênh điểm quá 2 × 10⁻⁹. Trong mỗi nhóm, số điểm lớn nhất có thể khớp với cùng một dự đoán là số điểm nhiều nhất nằm trong một khoảng rộng 2 × 10⁻⁹. Cộng phần còn lại cho thấy mọi hàm đối xứng của hai mã này đều sai quá 10⁻⁹ ở ít nhất **873 cặp**. Ví dụ, khi so với ID 216 Neuroendocrine Tumors, ID 166 Neurilemmoma cho 0,782806 còn ID 230 Malignant Peripheral Nerve Sheath Tumor cho 0,201475, dù cả hai có mã D009442. Dự đoán chung tốt nhất cho hai ô vẫn có sai số tuyệt đối lớn nhất ít nhất **0,290665**. Đây là cận cho việc tái tạo ô ma trận trên trục và ánh xạ đã nêu.

**Đối chứng bằng ma trận TDRC 447 bệnh.** Tất cả chín cặp có mặt dưới đúng tên. Với từng cặp, hai hàng TDRC khớp trên cả 447 cột và điểm giữa hai tên là 1. Trong SPLD, chín cặp đều có hai hàng khác nhau ngay cả khi chỉ so với những bệnh có mã khác. Trong 228 tên trùng giữa hai bộ, SPLD có 7.092 cặp dương ngoài đường chéo. TDRC cho 6.520 cặp trong số đó dương, và 0/7.092 có điểm khớp trong ngưỡng 10⁻⁹. Do đó ma trận TDRC đã phân phối không tái tạo được các điểm này bằng cách ghép tên và đổi thứ tự.

**Tra cứu theo tên ở mức thuật ngữ và khái niệm.** Trong bản xuất MeSH 2021 của Ilios, cả 18 tên đều khớp duy nhất khi chỉ bỏ phân biệt hoa/thường. Bảy cặp trỏ tới các khái niệm khác nhau trong cùng đề mục. Một cặp (166/230) trỏ tới hai đề mục khác nhau, D009442 và D018319. Riêng Tuberculosis và Mycobacterium tuberculosis Infection (113/118) cùng trỏ tới cả đề mục D014376 và khái niệm M0022106, với hai mã thuật ngữ khác nhau. SPLD vẫn phân biệt chúng ở 17/262 bệnh đối chiếu mang mã MeSH khác. Tại cột 82, hai điểm là 0,666409 và 0,646493. Vì vậy, thay mã đề mục bằng mã khái niệm của lần tra 2021 vẫn chưa đủ. XML NLM 2022 chưa tải được trong lượt kiểm do lỗi xác minh chứng chỉ trên máy. [Bản xuất MeSH 2021](https://github.com/ilios/ilios/tree/4bf4087097bb14b75688da403869a775e91e2070/config/dataimport) · [Kho XML NLM 2022](https://nlmpubs.nlm.nih.gov/projects/mesh/2022/xmlmesh/)

**Thử các mã thay thế có nguồn.** Dùng Disease Ontology 06/06/2022, trước ngày bài SPLD được gửi, để tra các DOID ghi trong HMDD. Với ID 177, dùng D018269 riêng hoặc cùng D016889 đều làm sai trạng thái dương/0 ở 7/205 bệnh ghép trực tiếp khác mã. Với ID 230, cả tra tên 2021 và DOID dẫn tới D018319 (Neurofibrosarcoma). Dùng D018319 giữ đúng trạng thái dương/0 ở 205/205 bệnh đối chiếu, nhưng bảng tra theo cấu trúc chưa dự đoán được ô dương nào để kiểm giá trị. Mã thay thế D014375 cho ID 113 cũng có cùng giới hạn. Các phép thử này chưa xác nhận mã nào sinh được điểm của tác giả. Hai cặp ưu tiên cho phép kiểm trọng số tiếp theo là 166/230, nơi tra theo tên và tra theo mã HMDD cho hai kết quả khác nhau, và 113/118, nơi hai thuật ngữ cùng khái niệm vẫn phải có điểm khác nhau. [Disease Ontology 06/06/2022](https://github.com/DiseaseOntology/HumanDiseaseOntology/blob/c378e0ac303c482a7957892a9e111fd1709b78fd/src/ontology/doid.obo)

Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v32_disease_ids.py <thư_mục_cache>`. [Mã kiểm](../paper_repro/check_v32_disease_ids.py) · [Bảng từng cặp và các mã thay thế](../paper_repro/evidence/v32-disease-ids.json)

### Kiểm ánh xạ đúng phiên bản MeSH 2022

Ghép tên tiếng Anh trên trục SPLD, chỉ bỏ phân biệt hoa/thường. Ba nguồn có phiên bản và SHA-256 gồm bảng đề mục và khái niệm trích từ `desc2022.xml`, bản Finto tháng 4/2022 và từ điển GWAS Miner cập nhật tháng 3/2022. Chỉ nhận đề mục khi tất cả kết quả tra được quy về một mã. Ở mức khái niệm, yêu cầu khớp tên khái niệm hoặc đề mục chỉ chứa duy nhất một khái niệm. Phép kiểm dùng bản trích của XML. Việc đọc trực tiếp toàn bộ XML gốc từ máy này vẫn bị lỗi chứng chỉ. [Mã trích XML](https://github.com/nicolemwhite/prediction_clinicaltrials/blob/da7e84e89f3f8ef0bcb4f8bbbf5996eaeb298335/99_mesh_tree.R) · [Phiên bản Finto](https://github.com/NatLibFi/Finto-data/blob/59e3b0102b945ca5c4e3563c517f795112229adc/vocabularies/mesh/mesh-metadata.ttl) · [Phiên bản GWAS Miner](https://github.com/Thomas-Rowlands/GWAS-Miner/commit/8aa8b33b35aacf5effad110648589bfa4172cb7f)

**ID 113 và 118.** Finto liệt kê Tuberculosis và Mycobacterium tuberculosis Infection dưới D014376. Bảng trích XML ghi đúng một khái niệm cho D014376, M0022106. Trong 230 bệnh thứ ba xác định được khái niệm, hai hàng SPLD khác nhau quá 10⁻⁹ ở 18 bệnh. Với ID 82, hai điểm lần lượt là 0,6664094961 và 0,6464925721. Mọi cách chấm chỉ nhận cùng mã khái niệm cho hai bệnh này và cùng bệnh đối chiếu sẽ phải sai ở ít nhất một trong hai ô. Các nguồn đã đọc chưa xác nhận quy tắc tác giả dùng để tách hai hàng.

**ID 166 và 230.** Tra Neurilemmoma cho D009442. Tên Malignant Peripheral Nerve Sheath Tumor khớp D018319 trong từ điển GWAS Miner. Chưa gán khái niệm cho ID 230 vì bản trích XML chứa hai khái niệm dưới D018319 và tên dạng số ít trên trục SPLD không khớp nguyên văn tên khái niệm. Trên cùng 205 bệnh ghép trực tiếp, D009442 làm sai 20 vị trí dương/0 của ID 230. D018319 khớp cả 205. Tính DSS1 trên cây 2022, lấy trọng số lớn nhất khi một đề mục xuất hiện nhiều lần. Với thành phần thứ hai thuộc [0,1], điểm trung bình phải nằm trong đoạn [DSS1/2, (1+DSS1)/2]. ID 230 với D018319 nằm trong đoạn ở cả 205 ô, còn ID 166 với D009442 vượt cận ở hai ô dù khớp toàn bộ vị trí dương/0. Hợp với cận là điều kiện cần. Công thức sinh từng giá trị vẫn chưa xác định.

**So sánh cùng mẫu.** Ghép được đề mục cho 256/271 tên và khái niệm cho 232 tên. Trên phần giao có đủ cả mã HMDD thô, đề mục 2022 và khái niệm 2022, giữ nguyên 228 bệnh và 25.878 cặp ngoài đường chéo. Với từng cách biểu diễn, nhóm các ô theo hai mã đầu vào, rồi đếm số ô tối thiểu nằm ngoài dung sai 10⁻⁹ đối với mọi hàm đối xứng của hai mã đó.

| Mã dùng để gộp trên cùng 228 bệnh | Số cặp ít nhất phải sai |
|---|---:|
| Mã MeSH ghi trong HMDD | 240 |
| Đề mục tra theo tên trong MeSH 2022 | 240 |
| Khái niệm MeSH 2022 xác định được | 17 |

Khi lấy cả 232 tên xác định được khái niệm, cận là 18/26.796 cặp. Đây chỉ là sai số bắt buộc do gộp mã. Một hàm có thể ghi nhớ mọi cặp mã phân biệt, nên cận thấp không chứng minh một công thức trọng số đã tái tạo được phần còn lại. Sau phép kiểm này, giữ CSV phân phối làm đầu vào cho việc tái chạy DHGCMDA. Chỉ mở tiếp việc suy công thức tạo CSV khi có quy tắc xử lý ở mức thuật ngữ có thể dự đoán trước điểm của cả hai hàng 113/118. [Mã kiểm](../paper_repro/check_v32_mesh2022_terms.py) · [Kết quả và ID trong từng mẫu](../paper_repro/evidence/v32-mesh2022-terms.json)

Lệnh tái kiểm là `uv run paper_repro/check_v32_mesh2022_terms.py <thư_mục_cache>`.

### Tái chạy cấu hình v3.2 từ CSV SPLD

**Kiểm riêng 826 cặp chưa xác nhận trùng nguồn MISIM.** Trên năm fold K* và T* seed 1234, giữ nguyên dự đoán loại ở 7.029 cặp đã xác nhận trùng nguồn. Với mỗi cặp còn lại, cho phép một bộ chấm giả định luôn trả đúng nhãn scalar đã dùng trong lần chạy. Tính TP/support riêng từng loại, trung bình năm loại trong fold rồi trung bình đều năm fold. Đây là cận đạt được nếu chỉ thay dự đoán của 826 cặp này. Tính lại bằng cách thay trực tiếp các hàng điểm để nhãn thật đứng đầu cho cùng kết quả.

| Cấu hình | Macro-recall từ dự đoán lưu | Cận khi toàn bộ 826 cặp được trả đúng |
|---|---:|---:|
| K* | 0,43216 | 0,49114 |
| T* | 0,45530 | 0,51299 |

Ngay cả trong tình huống trên, cả hai vẫn dưới 0,8421, ngưỡng thấp của dung sai 0,1 quanh recall 0,9421 ở Bảng 3. Điều kiện quan trọng là giữ nguyên dự đoán của 7.029 cặp kia, tập test, nhãn scalar và cách gộp. Phép kiểm này không ước lượng ảnh hưởng của việc tính lại MISIM trong từng fold, vì cách tính lại có thể thay đổi dự đoán cho cả hai nhóm. Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v32_misim_recall.py`. [Số đếm theo fold và loại](../paper_repro/evidence/v32-misim-recall.json)

**Đối chiếu hai môi trường của K*.** Lượt CPU và lượt CUDA lưu trong Git có cùng seed 1234, manifest đầu vào, mã release, trọng số loss và siêu tham số. Đối chiếu theo thứ tự, toàn bộ ID và nhãn test dương/âm đều khớp ở cả năm fold. Hai lượt chọn loại đứng đầu khác nhau ở 1.923/7.855 cặp dương. Macro-recall trung bình năm fold là 0,43216 trên CPU và 0,41834 trong lượt CUDA lưu sẵn. Hai lần chạy trên máy và bản dựng PyTorch khác nhau, nên chênh lệch quan sát được chưa cô lập riêng tác động của GPU.

Nếu cho phép một bộ chọn biết nhãn thật chọn một trong ba **loại đứng đầu đã lưu** (K* CPU, K* CUDA, T* CPU) cho riêng từng cặp, macro-recall tối đa đạt 0,51976. Mỗi lần có ít nhất một lượt chọn đúng, bộ chọn lấy chính loại đó. Vì nhãn là scalar, quy tắc này đồng thời đạt tối đa số lần đúng của từng lớp trong từng fold. Đây là cận cho việc chọn trong ba đầu ra đã có, với cùng ID và scorer. Phối hợp các vector điểm hoặc huấn luyện lại có thể sinh ra loại đứng đầu khác. Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v32_environment_recall.py`. [Số đếm và kết quả từng fold](../paper_repro/evidence/v32-environment-recall.json)

### Tái chạy fold 1 của K* và T* ngày 04/12/2026

Chọn trước fold 1, CPU và seed 1234 cho cả hai cấu hình để kiểm tra xem việc huấn luyện có sinh lại từng điểm đã lưu hay không. Trước khi khởi tạo mô hình, dựng lại ba tệp tương đồng từ hai CSV SPLD rồi so từng byte với đầu vào đã khóa. Trình huấn luyện kiểm hash mã nguồn, toàn bộ đầu vào và kết quả hiệu chuẩn v2.0. Mỗi cấu hình chạy đủ 650 bước cập nhật tham số trong thư mục tạm riêng. Lần chạy bị ngắt ở epoch 400 không có trạng thái optimizer để tiếp tục nên chỉ tính lượt chạy hoàn tất sau đó.

| Cấu hình | Trọng số loss tồn tại | Số giá trị điểm khớp từng byte | Top-1 precision | Macro-recall | Top-1 F1 |
|---|---:|---:|---:|---:|---:|
| K* | 0,3 | 120.276/120.276 | 0,32845 | 0,47487 | 0,38832 |
| T* | 0,1 | 120.276/120.276 | 0,35455 | 0,48956 | 0,41126 |

Mỗi lượt có 1.571 cặp dương và 18.475 cặp lấy từ nhóm chưa ghi nhận, mỗi cặp có sáu điểm. Cả sáu mảng ID, nhãn và điểm của hai nhóm đều có cùng SHA-256 với từng mảng trong NPZ ở commit `1e5cb0a`. Top-1 được chấm trên cặp dương, bỏ kênh tồn tại rồi lấy loại có điểm cao nhất trong năm loại. Precision là tỉ lệ đúng trên tất cả cặp dương. Recall là trung bình đều của năm tỉ lệ đúng theo loại. Đã tính lại các chỉ số từ số đếm và kiểm tra 14/14 mốc loss ghi trong log của mỗi cấu hình đến bốn chữ số thập phân. [Đối chiếu K*](../paper_repro/evidence/v32-fold1-K_star.json) · [Đối chiếu T*](../paper_repro/evidence/v32-fold1-T_star.json)

Trong môi trường Windows CPU đã khóa, với dữ liệu và mã v3.2 đã dựng bằng `paper_repro/prepare_v32.py`, chạy từ gốc repo:

```powershell
.venv/Scripts/python -B paper_repro/replay_v32_locked_fold.py K_star --output paper_repro/evidence/v32-fold1-K_star.json
.venv/Scripts/python -B paper_repro/replay_v32_locked_fold.py T_star --output paper_repro/evidence/v32-fold1-T_star.json
```

**Quyết định sau đối chiếu.** Có thể tái tạo chính xác fold 1 của bản triển khai năm loại đã khóa. Bốn fold khác của mỗi cấu hình đã có dự đoán lưu để phân tích, nhưng lần này chỉ huấn luyện lại fold 1. Chạy lại bốn fold còn lại có thể kiểm tra tính lặp lại của bản triển khai trên nhiều fold hơn. Việc đó vẫn không xác định được tác giả đã chia fold và chấm Top-1 như thế nào. Giữ mức tái hiện một phần cho Bảng 3. Ưu tiên mở lại phép đối chiếu khi có hiện vật công khai gắn phiên bản cho một fold, gồm ID, nhãn và điểm hoặc số TP/FN/support kèm quy tắc gộp.

### Dùng đặc trưng riêng cho nhánh HGCN thứ hai trên v2.0

Trên fold 1 C1, khi đưa đặc trưng riêng của view 2 vào nhánh HGCN thứ hai cho cả miRNA và bệnh, **61/268 cặp dương đổi loại dự đoán**. Có 18 cặp chuyển từ sai sang đúng, 23 từ đúng sang sai và 20 chuyển từ một loại sai sang loại sai khác. Hai lượt dùng cùng dữ liệu fold, trọng số ban đầu, trạng thái sinh số ngẫu nhiên Torch và bốn ma trận đồ thị đầu vào đã kiểm bằng SHA-256. Mỗi lượt chạy 650 bước AdamW và một lần dự đoán cuối. Cả sáu mảng ID, nhãn và điểm của đối chứng khớp từng byte với kho C1. Đã đối chiếu các chỉ số bằng scorer của release và tính lại theo ID từ điểm lưu. [Giao thức khóa trước ở commit 54136f3](../paper_repro/evidence/v20-view-routing/protocol.md) · [Ma trận nhầm lẫn và chênh lệch ghép cặp](../paper_repro/evidence/v20-view-routing/paired.json)

| Cách đưa đặc trưng vào hai nhánh | Số đúng / 268 | Top-1 precision | Macro-recall | Top-1 F1 |
|---|---:|---:|---:|---:|
| Release, cả hai dùng đặc trưng view 1 | 126 | 0,47015 | 0,60590 | 0,52946 |
| Mỗi nhánh dùng đặc trưng của view tương ứng | 121 | 0,45149 | 0,60844 | 0,51834 |
| Chênh lệch | −5 | −0,01866 | +0,00253 | −0,01112 |

Số đúng của bốn lớp theo ID release lần lượt thay đổi từ 29 lên 33 (60 cặp), 21 giữ nguyên (24 cặp), 42 lên 43 (52 cặp) và 34 xuống 24 (132 cặp). Macro-recall cho mỗi loại trọng số bằng nhau nên tăng nhẹ dù tổng số cặp đúng giảm. Hiệu ứng trên fold này bao gồm cả ảnh hưởng qua huấn luyện và dự đoán. Việc đổi đồng thời hai nhánh miRNA và bệnh chưa cho biết mỗi nhánh đóng góp bao nhiêu. C1 giữ cách dựng đồ thị có chứa nhãn test của release. Phạm vi kết luận là hành vi của mô hình trên fold đã khóa. Trung bình năm fold và cách tác giả sinh Bảng 3 vẫn cần bằng chứng riêng.

Từ gốc repo, dùng môi trường CPU đã khóa. Lệnh cuối có thể chạy riêng với các tệp đã lưu trong Git.

```powershell
.venv/Scripts/python -B paper_repro/check_v20_view_routing.py release
.venv/Scripts/python -B paper_repro/check_v20_view_routing.py own-view
.venv/Scripts/python -B paper_repro/check_v20_view_routing.py compare
```

### Đối chứng định tuyến HGCN trên đủ năm fold C1 v2.0

Trên 1.340 cặp dương phân biệt của C1, đổi sang đặc trưng riêng làm **271 cặp đổi loại dự đoán (20,22%)**, trong khi F1 trung bình năm fold giảm **0,00260**. Riêng bốn fold bổ sung sau khi khóa giao thức cho chênh lệch F1 trung bình **−0,00048**. Mỗi fold có 268 cặp dương. Cả sáu mảng ID, nhãn và điểm của đối chứng ở từng fold khớp từng byte với bản C1 ở `c4f0a3c`. Đã kiểm độc lập kết quả của cả mười bộ điểm bằng scorer release và phân số tính từ số đếm. [Giao thức khóa ở 58b6bfe](../paper_repro/evidence/v20-view-routing/five-fold-protocol.md) · [Bảng từng fold và số đếm theo lớp](../paper_repro/evidence/v20-view-routing/five-fold.json)

| Fold | F1 release | F1 view riêng | Chênh lệch F1 | Cặp đổi loại | Sai → đúng | Đúng → sai |
|---|---:|---:|---:|---:|---:|---:|
| 1, đã biết trước khi mở rộng | 0,52946 | 0,51834 | −0,01112 | 61 | 18 | 23 |
| 2 | 0,56867 | 0,57176 | +0,00308 | 53 | 19 | 21 |
| 3 | 0,57548 | 0,60410 | +0,02862 | 45 | 21 | 11 |
| 4 | 0,51868 | 0,49630 | −0,02237 | 45 | 11 | 16 |
| 5 | 0,56496 | 0,55373 | −0,01124 | 67 | 20 | 26 |

Trung bình đều theo fold, P/R/F1 của release là **0,50896 / 0,60245 / 0,55145**, khớp tệp completion lịch sử. Nhánh view riêng đạt **0,50299 / 0,60526 / 0,54885**. Trong 271 cặp đổi loại, 89 chuyển sai thành đúng, 97 chuyển đúng thành sai và 85 chuyển sang loại sai khác. Số đúng theo mã lớp release 1–4 lần lượt thay đổi **0 / +3 / +2 / −13** trên support **323 / 139 / 264 / 614**. Hai nhánh đều nằm trong dung sai tuyệt đối 0,1 ở ba ô Bảng 3 v2.0. Dung sai này không phân biệt cách định tuyến.

**Quyết định.** Khép phép thử định tuyến trên C1 seed 1234. Can thiệp làm thay đổi dự đoán ở cấp cặp, còn chiều thay đổi F1 phụ thuộc fold. Mô hình dùng đồ thị release có chứa nhãn test. Tập chấm là 1.340/1.498 cặp có loại trên v2.0. Đây là giới hạn khi suy rộng kết quả sang giao thức che nhãn hoặc sang v3.2. Giao thức tác giả cho Bảng 3 vẫn chưa xác định.

Lệnh `.venv/Scripts/python -B paper_repro/check_v20_view_routing.py compare-all` tái kiểm toàn bộ từ điểm đã lưu. Để huấn luyện lại fold 2–5, dùng lần lượt chế độ `release` và `own-view` với `--fold N`. Mỗi fold dùng trạng thái trước bước chấm của release ngay trước đó, lưu trong `before-eval.npz`. Bản chạy đầu fold 1 chưa lưu trạng thái này nên đã chạy lại riêng đối chứng bằng `release --fold 1`. Nhánh view riêng fold 1 dùng kết quả ở `8991906`.

### Loại các liên kết test đã xác nhận khỏi nguồn MISIM, K* v3.2 fold 1

Ở seed 1234, sau khi loại 1.401 liên kết miRNA–đề mục bệnh khỏi nguồn MISIM và huấn luyện lại K*, macro-recall Top-1 trên 1.571 cặp dương giảm từ **0,47487 xuống 0,45944** (−0,01543). Hai nhánh dùng cùng trọng số khởi tạo, trạng thái RNG Torch, ID và nhãn, mỗi nhánh hoàn tất 650 bước AdamW. Đối chứng khớp từng byte với cả sáu mảng K* lưu trước đây. Trong 12 thành phần dữ liệu vào của fold, chỉ ma trận MISIM và ma trận tương đồng miRNA tích hợp tính từ nó thay đổi. [Giao thức khóa ở 5ceadee](../paper_repro/evidence/v32-misim-fold1/protocol.md) · [Điểm, số đếm và các ID fit dùng chung đề mục](../paper_repro/evidence/v32-misim-fold1/paired.json)

| Cặp dương test | Số cặp | Recall gốc | Recall sau loại | Đổi loại | Sai → đúng | Đúng → sai |
|---|---:|---:|---:|---:|---:|---:|
| Toàn fold | 1.571 | 0,47487 | 0,45944 | 202 | 48 | 51 |
| Đã xác nhận trùng nguồn | 1.408 | 0,47293 | 0,45951 | 180 | 47 | 47 |
| Chưa xác nhận trùng nguồn | 163 | 0,46615 | 0,43514 | 22 | 1 | 4 |

Toàn fold có 516 → 513 dự đoán đúng, P theo cặp 0,32845 → 0,32654, F1 0,38832 → 0,38176. Số đúng của năm lớp theo ID thay đổi **+2 / −1 / +2 / −8 / +2**, trên support **266 / 29 / 452 / 139 / 685**. Mức giảm macro-recall chủ yếu đến từ lớp 4 (82 → 74 trên 139 cặp). Riêng nhóm 163 cặp chỉ có hai mẫu lớp 2. Các recall theo nhóm là số mô tả tính riêng với mẫu số từng lớp.

Sau khi gộp tên bệnh cùng đề mục, 1.408 ID test tương ứng 1.401 liên kết nguồn phân biệt. Phép loại này cũng chạm tới **48 ID dương trong fit** có cùng miRNA và cùng đề mục với liên kết bị loại. Nhãn huấn luyện của các ID ấy vẫn giữ nguyên. Trong nguồn còn 12.849/14.250 liên kết. Việc tính lại thay đổi hồ sơ của 348/411 miRNA và 164.578/168.921 ô ma trận. Hai cách tính kiểm tra trên toàn ma trận sau loại có sai khác tuyệt đối tối đa 4,44 × 10⁻¹⁶ trước khi xuất float32. [Danh sách loại theo ID](../paper_repro/evidence/v32-misim-fold1/removed.csv) · [Kiểm chứng ma trận](../paper_repro/evidence/v32-misim-fold1/matrix.json)

**Phạm vi kết luận.** MISIM gốc cho recall cao hơn trên fold này. Phép thử đo cả ảnh hưởng qua các miRNA dùng chung ma trận và qua huấn luyện lại. Quy tắc gộp tên bệnh, GIP tính trên toàn bộ cặp và đồ thị của K* giới hạn việc quy chênh lệch riêng cho thông tin test. Số của Bảng 3 v3.2 là trung bình nhiều fold theo giao thức tác giả chưa xác định. Một fold K* chưa đủ để kết luận về trung bình đó.

Lệnh `.venv/Scripts/python -B paper_repro/check_v32_misim_fold.py compare` chấm lại từ các tệp đã lưu. Để dựng lại từ đầu trong môi trường Windows CPU đã khóa, chạy cùng script lần lượt với `matrix --cache <thư_mục_cache>`, `control`, `masked`, rồi `compare`.

### Cận đối chiếu Bảng 3 v3.2 sau fold 1 loại nguồn MISIM

Giữ nguyên 1.571 dự đoán sau loại nguồn ở fold 1, cùng nhãn scalar, scorer và trọng số đều cho năm fold. Dù bốn fold còn lại có recall bằng 1, trung bình năm fold chỉ đạt **0,89189**. Nếu giữ kết quả fold 1 của K* gốc thay cho kết quả sau loại nguồn, cận tương ứng là **0,89497**. Cả hai cận đều loại khả năng khớp 0,9421 đến bốn chữ số trong điều kiện này.

Để vào dung sai tuyệt đối 0,1 (recall ≥ 0,8421), bốn fold còn lại phải đạt recall trung bình ít nhất **0,93777**. So với các loại đứng đầu lưu ở K* gốc trên cùng 6.284 cặp của fold 2–5, cần đổi tối thiểu **3.741** dự đoán. Một lần sửa sai thành đúng của lớp có support (s) làm tăng recall trung bình năm fold đúng (1/(25s)). Vì vậy có thể ưu tiên sửa ở lớp có support thấp nhất trước để đạt cận. Với 3.740 thay đổi thuận lợi nhất, recall vẫn chỉ đạt 0,842063. Với 3.741 thay đổi, bộ dự đoán dựng bằng nhãn thật đạt P/R/F1 **0,75302 / 0,84212 / 0,79153**, đủ cả ba ô trong dung sai. Nếu nới biên dưới tới 0,84205 để tính cả làm tròn, số thay đổi tối thiểu là 3.740. Tối ưu nguyên độc lập trên 20 nhóm fold–lớp cho cùng hai số tối thiểu. Đây là phép dựng dùng nhãn để tìm giới hạn; chưa phải số đo của mô hình trên bốn fold.

Từ các cận này, fold 2 cần đạt ít nhất **0,7508104671** kể cả khi ba fold cuối đều đúng hoàn toàn và có nới biên làm tròn. Đã khóa điều kiện dừng này tại `339614b` trước huấn luyện fold 2. Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/bound_v32_misim_recall.py`. [Số đếm và phép dựng](../paper_repro/evidence/v32-misim-fold1/recall-bound.json) · [Giao thức fold 2](../paper_repro/evidence/v32-misim-fold2/protocol.md)

### Quyết định sau fold 2 loại nguồn MISIM, ngày 07/12/2026

**Dừng nhánh K* loại liên kết test khỏi MISIM để giải thích Bảng 3 v3.2.** Macro-recall sau loại nguồn đạt **0,45944** ở fold 1 và **0,40503** ở fold 2 trên tổng cộng 3.142 ID dương phân biệt. Dù recall ở cả ba fold còn lại bằng 1, trung bình đều năm fold tối đa là **(0,45943953 + 0,40503007 + 3)/5 = 0,77289392**. Cận này thấp hơn số công bố 0,9421 ít nhất **0,16921** và thấp hơn cả ngưỡng đã nới do làm tròn 0,84205. Phép kiểm độc lập từ các ID và phân số TP/support xác nhận cùng cận. Điều kiện dừng áp dụng cho hai fold, cách khởi tạo ghép cặp và scorer scalar đã khóa. [Quyết định dạng phân số](../paper_repro/evidence/v32-misim-fold2/decision.json)

| Fold | Recall K* gốc | Recall sau loại | Hiệu số | Cặp đổi loại / 1.571 |
|---|---:|---:|---:|---:|
| 1 | 0,47487 | 0,45944 | −0,01543 | 202 |
| 2 | 0,39413 | 0,40503 | +0,01090 | 191 |

Fold 2 loại **1.391 liên kết nguồn** tương ứng **1.399 ID test**. Có 43 ID dương fit cùng miRNA và cùng đề mục với liên kết nguồn bị loại. Hai nhánh chạy đủ 650 bước; khởi tạo, ID và nhãn khớp, chỉ MISIM và ma trận tích hợp dẫn xuất thay đổi. Đối chứng tái sinh từng byte sáu mảng K* và khớp các thành phần loss tại 14/14 mốc log. Một lượt lấy trạng thái fold 1 bị ngắt sau epoch 200; chỉ trạng thái của lượt hoàn tất và khớp kho gốc được dùng cho fold 2. Khi loại nguồn, fold 2 có 56 cặp chuyển sai → đúng, 35 đúng → sai và 100 chuyển sang loại sai khác. P/F1 tăng từ 0,21897 / 0,28153 lên 0,23234 / 0,29529. Việc loại nguồn có hiệu ứng ngược chiều giữa hai fold. Cận trên đủ để dừng phép thử dung sai, còn hiệu ứng trung bình thực tế trên năm fold chưa được đo. [Bảng số theo nhóm và lớp](../paper_repro/evidence/v32-misim-fold2/paired.json)

Để chấm lại từ điểm lưu, chạy `.venv/Scripts/python -B paper_repro/check_v32_misim_fold.py compare --fold 2` rồi `.venv/Scripts/python -B paper_repro/bound_v32_misim_recall.py --after-fold2`. Để huấn luyện lại fold 2, dùng cùng script MISIM với chế độ `matrix --fold 2 --cache <thư_mục_cache>`, `control --fold 2` và `masked --fold 2`. Trạng thái RNG sau fold 1 đã lưu trong Git; chế độ `boundary` tái tạo từ đối chứng gốc.

### Bảng 4 · ảnh hưởng của cách chọn mẫu âm trên cùng điểm R4, ngày 07/12/2026

Bài mô tả chia bộ ba dương thành năm fold rồi lấy số bộ ba chưa ghi nhận bằng số dương. Một bộ ba chưa ghi nhận có thể thuộc cặp miRNA–bệnh đã có loại liên kết khác. Để đo ảnh hưởng của lựa chọn này, phép kiểm giữ toàn bộ mẫu dương, các điểm R4 và ngưỡng validation của từng fold. Trạng thái cặp được xác định bằng tensor nhãn toàn tập dùng để chấm. Phép kiểm trước đây theo độ hiện diện của cặp trong tập fit còn lọc cả phía dương nên trả lời câu hỏi khác. [Bài báo, Evaluation settings](https://link.springer.com/article/10.1186/s12859-026-06436-w) · [Giao thức khóa trước ở 5b25ef5](../paper_repro/evidence/table4-negative-protocol.md)

| Bộ dữ liệu | Tập âm khi chấm | ROC-AUC | AUPR hình thang | F1 |
|---|---|---:|---:|---:|
| v2.0 | Toàn bộ mẫu âm R4 | 0,92475 | 0,92053 | 0,84823 |
| v2.0 | Chỉ cặp chưa có loại nào | 0,92740 | 0,92560 | 0,85000 |
| v2.0 | Bảng 4 công bố | 0,96690 | 0,97380 | 0,92780 |
| v3.2 | Toàn bộ mẫu âm R4 | 0,88167 | 0,87412 | 0,80665 |
| v3.2 | Chỉ cặp chưa có loại nào | 0,89955 | 0,90356 | 0,81883 |
| v3.2 | Bảng 4 công bố | 0,91810 | 0,92710 | 0,86740 |

Mỗi số R4 trong bảng là trung bình đều năm fold và mười lượt bổ sung mỗi fold. Sau khi lọc, các mẫu âm còn lại nhận cùng trọng số để hai lớp có tổng trọng số bằng nhau. Có 96/16.790 lượt âm v2.0 và 6.664/117.480 lượt âm v3.2 thuộc cặp đã có loại khác. Đây là số lần xuất hiện qua các lượt lấy mẫu. Lọc nhóm này làm ROC-AUC tăng lần lượt 0,00265 và 0,01789.

Khi giữ tất cả mẫu âm trong mỗi lượt nhưng chọn lượt tốt nhất trong 11 lượt riêng cho từng fold, ROC-AUC trung bình năm fold tối đa là **0,93612** trên v2.0 và **0,88618** trên v3.2. Khi còn cho phép đổi tỷ trọng hai nhóm âm tùy ý, ROC-AUC trong mỗi lượt là trung bình có trọng số của hai ROC-AUC có điều kiện. Cực đại đạt được khi dồn toàn bộ trọng số vào một nhóm có mẫu. Lấy luôn lượt thuận lợi nhất mỗi fold cho cận **0,94874** và **0,90344**, thấp hơn Bảng 4 tương ứng **0,01816** và **0,01466**. Trên v2.0, một fold đạt cực đại với nhóm chỉ có một mẫu âm. Cận dùng nhãn test để tính mức thuận lợi nhất, nên không dùng để báo hiệu năng mô hình.

**Quyết định.** Khép phép thử đổi lượt hoặc tỷ trọng giữa hai nhóm âm trên đúng các ID và điểm đã lưu. Hai lựa chọn này chưa đủ để giải thích chính xác ROC-AUC Bảng 4. Cả sáu ô R4 gốc đã nằm trong dung sai tuyệt đối 0,1. Kết luận tái hiện vẫn là một phần vì split, điểm và scorer tác giả chưa được xác minh. Một phép kiểm tiếp theo có khả năng phân biệt là xác định có thể tái sinh cùng điểm R4 trên toàn bộ bộ ba ứng viên từ checkpoint hay không. Nếu làm được, cần đối chiếu điểm trên ID đã lưu trước khi đo ảnh hưởng của các ID âm nằm ngoài 11 lượt. Khi đó mới có căn cứ lượng hóa độ biến thiên do bốc mẫu trên toàn bộ tập ứng viên.

Tái kiểm bằng `.venv/Scripts/python -B paper_repro/check_table4_negative_candidates.py`. Mã kiểm ID, hash đầu vào, ngưỡng validation và kết quả gốc của cả 110 lượt, đồng thời đối chiếu cách đếm cặp thắng/hòa với ROC-AUC của scikit-learn. Hai lần chạy cho cùng nội dung JSON. [Kết quả từng lượt và cận từng fold](../paper_repro/evidence/table4-negative-candidates.json)

### Bảng 4 · toàn bộ ứng viên âm trên điểm R4 v3.2, ngày 07/12/2026

Đã tái tạo tensor điểm tồn tại nhân xác suất loại, kích thước 411 × 271 × 5, cho mỗi fold R4 seed 1234. Tất cả ID fit, validation, test và các lượt âm trùng thứ tự kho. Điểm của từng ID tại validation và cả 11 lượt test khớp chính xác với kho ở cả năm fold. Các epoch được kho chọn lần lượt là 30, 60, 60, 40, 40. Fold 0 chạy đủ đến khi dừng sớm ở epoch 130 để xác nhận mốc 30. Sau đó có thể dừng việc tái chạy ngay tại epoch đã lưu và kiểm lại điểm. Trên máy Windows của dự án, PyTorch dùng một luồng theo cấu hình R4, OpenBLAS dùng mặc định của môi trường (24 luồng khi kiểm). Lượt đầu đặt OpenBLAS và MKL cùng một luồng chọn đúng epoch nhưng lệch điểm tối đa 0,00702 ở lượt test chính của fold 0. Chỉ tensor khớp toàn bộ điểm kiểm mới được đưa vào kết quả. Bốn lượt tái chạy đồng thời đã vượt bộ nhớ máy, các lượt hoàn tất được chạy lần lượt.

Giữ nguyên mô hình, điểm và toàn bộ 11.748 bộ ba dương test trên năm fold. Ở mỗi fold, giả sử rút đều không hoàn lại một bộ ba âm cho mỗi bộ ba dương, độc lập giữa các fold. Mỗi ứng viên âm đóng góp tỷ lệ điểm dương cao hơn nó, hòa tính nửa điểm. Trung bình của các đóng góp trên toàn bộ tập ứng viên cho kỳ vọng AUC chính xác. Với N ứng viên, n mẫu âm và phương sai hữu hạn S² (mẫu số N−1), phương sai AUC một lượt bằng (1−n/N)S²/n. Phương sai trung bình năm fold bằng tổng năm phương sai chia 25. Đã kiểm kỳ vọng bằng ROC-AUC scikit-learn trên toàn bộ tập điểm và đối chiếu cả kỳ vọng, độ lệch chuẩn, cực đại bằng cách liệt kê mọi mẫu của một ví dụ có điểm hòa.

| Tập bộ ba âm dùng để rút | AUC kỳ vọng năm fold | Độ lệch chuẩn của trung bình năm fold | Cận trên xác suất AUC ≥ 0,91805 |
|---|---:|---:|---:|
| Toàn bộ bộ ba chưa ghi nhận | 0,88220 | 0,00155 | 0,187% |
| Bỏ các cặp dùng làm âm trong loss tồn tại | 0,85259 | 0,00186 | 0,081% |
| Chỉ các cặp chưa có bất kỳ loại nào | 0,90041 | 0,00129 | 0,532% |
| Chỉ các cặp chưa có loại nào, đồng thời bỏ cặp dùng làm âm trong loss tồn tại | 0,90038 | 0,00128 | 0,524% |

Cận xác suất dùng bất đẳng thức Cantelli một phía, với ngưỡng 0,91805 là biên dưới làm tròn của 0,9181. Các cận được làm tròn lên và áp dụng cho một lượt trong mỗi fold, có điều kiện trên năm mô hình cố định. Việc thay các lượt test trước khi fit cũng có thể đổi danh sách âm huấn luyện trong R4. Phép tính này không ước lượng tác động của việc huấn luyện lại theo từng lượt.

Mỗi fold có 545.157 bộ ba chưa ghi nhận, trong đó 513.230 thuộc cặp chưa biết bất kỳ loại nào. R4 tránh các cặp của cả 11 lượt test lưu sẵn khi lấy mẫu âm cho loss tồn tại. Bỏ các cặp thực sự đã dùng làm âm huấn luyện làm số ứng viên giảm xuống còn 207.157–208.607 tùy fold. Cả 31.927 bộ ba chưa ghi nhận thuộc cặp đã có loại khác vẫn ở lại, nên tỷ trọng nhóm này tăng từ 5,86% lên khoảng 15,3–15,4%. Hai hàng cuối cho thấy AUC gần như giữ nguyên khi đã cố định tập ứng viên ở những cặp chưa biết loại nào.

**Quyết định.** Mười lượt bổ sung trong kho cho AUC 0,88167. Kỳ vọng trên toàn bộ ứng viên là 0,88220, chênh +0,00053; khoảng cách từ kỳ vọng đến Bảng 4 là 0,03590. Chỉ đổi seed rút đều ở bước chấm trên các mô hình này là lời giải thích yếu. Mở rộng từ 11 lượt ra toàn bộ ID cũng cho thấy giới hạn của kết luận trước: nếu cố ý chọn các âm có điểm thấp nhất, ROC-AUC trung bình có thể đạt 1 trên tập đầy đủ. Do đó không thể loại trừ mọi danh sách âm khả dĩ. Các con số trên xác định độ biến thiên do chọn mẫu khi chấm R4; split, mô hình và cách lấy mẫu của tác giả vẫn chưa xác minh được. Bảng 4 v3.2 tiếp tục được xếp là tái hiện một phần trong dung sai 0,1.

Để chấm lại từ tensor đã lưu, chạy `.venv/Scripts/python -B paper_repro/check_r4_negative_population.py score --fold N` với N từ 0 đến 4 rồi chạy cùng script với đối số `summary`. Để tái tạo một tensor từ dữ liệu, dùng `replay --fold N` trong môi trường Windows trên. Tệp theo fold lưu hash tensor, số ứng viên, phân vị của 10.000 lượt mô phỏng và các thống kê tính chính xác. [Kết quả năm fold](../paper_repro/evidence/table4-v32/r4-population-summary.json) · [Mã tái chạy và chấm](../paper_repro/check_r4_negative_population.py)

### Bảng 4 · toàn bộ ứng viên âm trên điểm R4 v2.0, ngày 07/12/2026

Trên năm fold R4 v2.0, khi rút đều từ toàn bộ bộ ba chưa ghi nhận, ROC-AUC kỳ vọng là **0,92635**. Mười lượt bổ sung đã lưu cho **0,92475**, thấp hơn kỳ vọng 0,00160. Khoảng cách từ kỳ vọng đến số công bố **0,96690** là **0,04055**. Phép so giữ nguyên mô hình, toàn bộ điểm dương và các fold. Mỗi fold rút không hoàn lại một số lượng âm bằng số dương. Bảng dưới dùng trung bình đều năm fold, với một lượt độc lập ở mỗi fold.

| Tập bộ ba âm | Số ứng viên mỗi fold | AUC kỳ vọng | Độ lệch chuẩn của trung bình năm fold | Cận trên xác suất AUC ≥ 0,96685 |
|---|---:|---:|---:|---:|
| Toàn bộ bộ ba chưa ghi nhận | 756.661 | 0,92635 | 0,00309 | 0,581% |
| Bỏ các cặp từng dùng làm âm cho loss tồn tại | 712.061–712.421 | 0,92618 | 0,00310 | 0,580% |
| Chỉ cặp chưa có nhãn loại | 752.348 | 0,92861 | 0,00297 | 0,602% |
| Chỉ cặp chưa có nhãn loại và chưa dùng làm âm cho loss tồn tại | 707.748–708.108 | 0,92858 | 0,00298 | 0,601% |
| Chỉ cặp chưa ghi nhận liên kết trong ma trận nhị phân của release | 736.620 | **0,93294** | 0,00277 | 0,665% |

**Ảnh hưởng của việc biết liên kết nhưng chưa biết loại.** Cả 1.679 bộ ba dương R4 khớp ID của release trên trục 495 miRNA × 383 bệnh. Ba tệp nhị phân của release cho cùng 5.430 cặp có liên kết, bao gồm 1.498 cặp có nhãn loại. Bỏ thêm 3.932 cặp còn lại, tương ứng 15.728 bộ ba, làm AUC tăng từ 0,92861 lên 0,93294. Ngay cả với cách lọc này, kỳ vọng vẫn thấp hơn số công bố 0,03396. Việc chọn tập âm nào cho lần công bố vẫn chưa xác định được. [Kiểm ID nhị phân từ ba tệp gốc](../paper_repro/check_case_rank_bounds.py)

**Độ tin cậy của phép tái chạy.** Với seed 1234, toàn bộ điểm validation và điểm của 55 lượt test khớp chính xác theo ID với kho R4. Các fold test phủ đủ 1.679 bộ ba dương đúng một lần. Epoch đã chọn trong kho điểm Windows lần lượt là 130, 220, 70, 150 và 70. Ba trong năm epoch khác log R4 lịch sử (70, 170, 70, 180, 70). Vì vậy, phát biểu về khớp điểm áp dụng cho kho điểm Windows. ROC-AUC được kiểm bằng phép đếm cặp thắng/hòa và scorer scikit-learn trên toàn bộ ứng viên. Cận Cantelli trong bảng được làm tròn lên, dùng phương sai hữu hạn và biên dưới 0,96685 cho số công bố làm tròn bốn chữ số.

**Quyết định.** Khép phép thử đổi seed lấy âm ở bước chấm Bảng 4 trên cả v2.0 và v3.2. Nếu chủ động chọn các ứng viên âm dễ nhất, AUC có thể đạt 1 trên cả hai bộ. Cận xác suất chỉ cho biết việc rút đều trên năm mô hình cố định khó giải thích khoảng cách đã thấy. Cận không bao hàm thay fold dương, thay scorer hoặc thay các lượt âm trước khi huấn luyện. Trạng thái Bảng 4 tiếp tục là tái hiện một phần bằng R4 thích nghi trong dung sai tuyệt đối 0,1.

Để dựng lại năm tensor v2.0 trên Windows, đặt `OPENBLAS_NUM_THREADS=1` và `MKL_NUM_THREADS=1` trước khi chạy `.venv/Scripts/python -B paper_repro/check_r4_negative_population.py replay --dataset v2.0 --fold N` cho N từ 0 đến 4. Có thể chấm trực tiếp tensor trong Git bằng cách thay `replay` bằng `score`, sau đó chạy `summary --dataset v2.0`. [Kết quả chi tiết năm fold](../paper_repro/evidence/table4-v20/r4-population-summary.json) · [Mã tái chạy](../paper_repro/check_r4_negative_population.py)

### Bảng 4 · R4 có xếp đúng loại cho cùng một cặp miRNA–bệnh?

Phép kiểm dùng mười tensor R4 ở commit `29d828d`. Với mỗi bộ ba dương test, giữ nguyên miRNA và bệnh rồi so điểm của loại đã ghi nhận với từng loại chưa ghi nhận trên chính cặp đó. Tất cả loại đã biết trong tensor toàn tập được loại khỏi nhóm đối chiếu. Một lần thắng tính một điểm, hòa tính nửa điểm. Lấy trung bình trong mỗi bộ ba dương đủ điều kiện rồi lấy trung bình đều năm fold. Do R4 nhân điểm các loại của cùng cặp với cùng một hệ số tồn tại, thứ hạng trong cặp đo khả năng phân biệt loại. Các loại chưa ghi nhận vẫn có thể có liên kết thực.

Đối chứng xếp các loại bằng số bộ ba dương của từng loại trong tập fit riêng của fold. Phép kiểm độ nhạy còn cho từng loại dương có cùng trọng số trong fold, sau đó trung bình đều năm fold. Cả bốn loại v2.0 và cả năm loại v3.2 đều có mẫu đủ điều kiện trong từng fold xét trên toàn tập test.

| HMDD | Bộ ba test đủ điều kiện | Số so sánh trong cặp | R4, đều theo bộ ba | Tần suất fit, đều theo bộ ba | R4, đều theo loại | Tần suất fit, đều theo loại |
|---|---:|---:|---:|---:|---:|---:|
| v2.0 | 1.679 / 1.679 | 4.635 | 0,59578 | 0,66786 | 0,59333 | 0,51715 |
| v3.2 | 11.628 / 11.748 | 38.658 | 0,53838 | 0,76866 | 0,54786 | 0,56073 |

Trên v3.2, 120 bộ ba test thuộc các cặp đã ghi nhận đủ năm loại nên không còn loại nào để so. Một quy tắc chỉ dùng điểm tồn tại của cặp sẽ hòa mọi so sánh và đạt đúng 0,5. Khi mỗi bộ ba có trọng số như nhau trong fold, tần suất fit vượt R4 trên cả mười fold. Khi cho các loại trọng số bằng nhau, R4 vượt tần suất ở cả năm fold v2.0, trung bình cao hơn 0,07618. Trên v3.2, R4 thấp hơn trung bình 0,01287 và cao hơn ở một trong năm fold.

Ảnh hưởng của thành phần tập test cũng hiện rõ khi tách theo việc tập fit có bộ ba dương khác của cùng cặp hay chưa. Trên các cặp **chưa có loại nào trong fit**, điểm cân bằng theo loại của R4 và tần suất lần lượt là 0,59903 và 0,50392 ở v2.0, 0,54757 và 0,51051 ở v3.2. Với các cặp **đã có loại khác trong fit**, số tương ứng là 0,53684 và 0,59426 ở v2.0, 0,49651 và 0,63975 ở v3.2. Đây là đối chiếu mô tả các nhóm trong bộ chia theo bộ ba. Nó chưa đo hiệu ứng nhân quả của việc cặp xuất hiện trong fit.

**Kết luận cho tái hiện.** ROC-AUC toàn tập ứng viên của R4 là 0,92635 và 0,88220. Hai số đó so sánh bộ ba qua nhiều cặp khác nhau. Khi cố định cặp, kết quả phụ thuộc rõ vào cách cân trọng số các loại. Vì vậy, không thể dùng ROC-AUC Bảng 4 để suy ra recall Top-1 ở Bảng 3. Phép kiểm này chưa xác định scorer hoặc split của tác giả. Trạng thái tái hiện giữ ở mức một phần.

Lệnh chấm là `.venv/Scripts/python -B paper_repro/check_r4_within_pair.py`. Mã kiểm hash đầu vào, độ phủ ID, điểm từng lượt đã lưu và đối chiếu đếm thắng/hòa với thứ hạng trung bình khi có điểm bằng nhau. Phép duyệt độc lập từng bộ ba khớp mọi nhóm của mười fold, hai lần chạy sinh cùng SHA-256. [Mã chấm](../paper_repro/check_r4_within_pair.py) · [Số đếm, kết quả từng fold và từng loại](../paper_repro/evidence/table4-within-pair.json)

### Bảng 4 · chọn đầu ra nào để chấm bộ ba?

Bài báo mô tả bộ dự đoán song tuyến tính cho cả sự tồn tại của liên kết và loại liên kết. Phương trình 33 dùng xác suất loại trong loss, còn mục Evaluation settings mô tả cách chia bộ ba dương và lấy mẫu chưa ghi nhận. Các mô tả này chưa xác định giá trị đưa vào scorer của lần công bố. Mã R4 ở hàm evaluate lấy điểm tồn tại nhân xác suất loại và đánh dấu lựa chọn đó là một giả định. [Bài báo, phương trình 33 và Evaluation settings](https://link.springer.com/article/10.1186/s12859-026-06436-w) · [Mã R4](../faithful_repro/code/faithful_r4.py)

Đã chạy lại đúng mười fold tại epoch đã lưu, đọc trực tiếp hai đầu ra trước phép nhân. Tích khớp từng ô của cả mười tensor điểm trong kho. Điểm validation và 11 lượt test của mỗi fold cũng khớp theo ID. Chấm riêng điểm tồn tại, điểm của loại được hỏi và tích hai điểm. Mỗi cách có một ngưỡng F1 riêng chọn trên cùng validation ở từng fold. Bảng dưới lấy trung bình đều mười lượt test bổ sung trong mỗi fold rồi trung bình đều năm fold. AUPR dùng tích phân hình thang.

| HMDD | Điểm dùng để xếp hạng | ROC-AUC | AUPR | F1 ở ngưỡng validation |
|---|---|---:|---:|---:|
| v2.0 | Tồn tại × loại | 0,92475 | 0,92053 | 0,84823 |
| v2.0 | Tồn tại | 0,92559 | 0,92321 | 0,85003 |
| v2.0 | Loại | 0,63295 | 0,55741 | 0,69275 |
| v2.0 | Bảng 4 công bố (ngưỡng chưa biết) | 0,96690 | 0,97380 | 0,92780 |
| v3.2 | Tồn tại × loại | 0,88167 | 0,87412 | 0,80665 |
| v3.2 | Tồn tại | 0,87663 | 0,87590 | 0,80217 |
| v3.2 | Loại | 0,54613 | 0,51105 | 0,67278 |
| v3.2 | Bảng 4 công bố (ngưỡng chưa biết) | 0,91810 | 0,92710 | 0,86740 |

**Cận F1 trên các điểm đã lưu.** Với mỗi lượt, duyệt mọi ngưỡng của cả ba cách đọc và giữ F1 cao nhất. Trên mười lượt thông thường, dù được chọn lại cả cách đọc và ngưỡng sau khi biết nhãn test, F1 trung bình tối đa là 0,86240 ở v2.0 và 0,81107 ở v3.2. Nếu còn được chọn lượt thuận lợi nhất trong 11 lượt riêng cho từng fold, cận tăng tới **0,87465** và **0,81647**. Vẫn thiếu lần lượt **0,05315** và **0,05093** so với F1 công bố. Các cận mô tả lựa chọn hồi cứu trên cùng điểm, ID, nhãn và cách gộp năm fold. Một đầu ra và một ngưỡng được dùng chung cho mọi mẫu trong mỗi lượt.

**Quyết định.** Khép giả thuyết chỉ đổi giữa ba đầu ra hoặc thay ngưỡng là đủ để khớp chính xác F1 Bảng 4 trên các lượt R4 này. R4 vẫn đạt dung sai tuyệt đối 0,1 với cách chấm ban đầu ở cả hai bộ. Phép kiểm không xác định cách tác giả xử lý fold, huấn luyện hay tính F1. Trước khi chạy thêm một mô hình, bằng chứng có khả năng phân biệt là danh sách ID kèm nhãn hoặc điểm của một fold gắn với lần công bố.

Từ gốc repo, chạy `.venv/Scripts/python -B paper_repro/check_r4_score_heads.py score --dataset v2.0` và thay phiên bản bằng `v3.2` để chấm trực tiếp mười tệp đầu ra. Dùng `capture --dataset VERSION --fold N` để tái tạo một tệp theo cấu hình CPU đã ghi ở mục toàn bộ ứng viên của phiên bản tương ứng. Mỗi tệp lưu hai mảng điểm cùng thứ tự ID của kho R4, lần lượt cho validation dương/âm, test dương, rồi 11 lượt test âm. Kiểm độc lập bằng đếm thắng/hòa, tích phân đường precision–recall và duyệt các ngưỡng phân biệt đã khớp cả 330 tổ hợp đầu ra và lượt test. [Kết quả v2.0](../paper_repro/evidence/table4-v20/r4-score-heads.json) · [Kết quả v3.2](../paper_repro/evidence/table4-v32/r4-score-heads.json) · [Mã chấm](../paper_repro/check_r4_score_heads.py)

### Bảng 3 v3.2 · đổi đơn vị chấm Top-1 trên cùng điểm R4

**Đổi đơn vị chấm từ bộ ba test sang cặp test làm macro-recall thay đổi đúng 0.** Với R4 v3.2 seed 1234, recall là 0,25750 cho cả hai cách. Khoảng cách đến Bảng 3 (0,9421) là 0,68460 và đến Hình 4a (0,5253) là 0,26780. Chỉ riêng recall đã nằm ngoài dung sai tuyệt đối 0,1 ở cả hai đích.

Giữ nguyên điểm của năm mô hình đã fit theo bộ ba. Lấy loại có điểm cao nhất trong năm kênh cho mỗi cặp, không có trường hợp hòa ở vị trí đầu. Khi chấm theo bộ ba, mỗi dòng test có một nhãn đúng. Khi chấm theo cặp, gộp tất cả loại **thuộc phần test của fold** cho cùng miRNA và bệnh, giữ một dự đoán. Nhãn chỉ có trong fit hoặc validation không được tính đúng. Cột số lượt là tổng qua năm fold. Có 8.735 cặp phân biệt toàn tập, một cặp có thể đóng góp ở nhiều fold của phép chia bộ ba.

| Đơn vị | Trạng thái của cặp trong tập dương fit | Số lượt | Macro-P | Macro-R | Macro-F1 theo loại | F1 điều hòa macro-P/R |
|---|---|---:|---:|---:|---:|---:|
| Bộ ba | Toàn bộ | 11.748 | 0,23634 | 0,25750 | 0,14276 | 0,24612 |
| Cặp trong fold | Toàn bộ | 10.984 | 0,24801 | 0,25750 | 0,14726 | 0,25237 |
| Bộ ba | Đã có loại khác | 4.214 | 0,20646 | 0,23709 | 0,13010 | 0,21983 |
| Cặp trong fold | Đã có loại khác | 3.789 | 0,22468 | 0,23709 | 0,13611 | 0,22984 |
| Bộ ba | Chưa có loại nào | 7.534 | 0,23396 | 0,24049 | 0,13945 | 0,23627 |
| Cặp trong fold | Chưa có loại nào | 7.195 | 0,24265 | 0,24049 | 0,14267 | 0,24074 |

Tính mỗi chỉ số trong từng fold rồi lấy trung bình đều năm fold. Macro-P dùng 0 khi một loại không được dự đoán. Macro-F1 theo loại là trung bình của năm F1 riêng. Hai nhóm có cơ cấu loại khác nhau, nên macro-recall toàn bộ không phải trung bình theo số lượt của hai hàng nhóm.

| Loại | Số nhãn test thật | TP của cả hai cách | Số dự đoán theo bộ ba | Số dự đoán theo cặp |
|---|---:|---:|---:|---:|
| Genetics | 1.155 | 71 | 673 | 613 |
| Epigenetics | 403 | 227 | 4.487 | 4.026 |
| Circulation | 2.293 | 1.207 | 4.980 | 4.834 |
| Target | 3.997 | 242 | 582 | 543 |
| Tissue | 3.900 | 338 | 1.026 | 968 |

Bảng số đếm cộng năm fold để đọc quy mô. Bất biến TP và support còn được kiểm trong từng fold, từng loại và từng nhóm fit. Với một cặp chỉ dự đoán một loại, cặp có thể khớp tối đa một trong các bộ ba test của nó. Vì thế gộp dòng giữ nguyên TP và support theo loại, dù số lượt dự đoán giảm. Nhận xét này phụ thuộc vào việc giữ tất cả nhãn test khi gộp.

**Đối chiếu với lượt chia theo cặp thực sự.** Log R4 CV theo cặp sẵn có ở cùng seed cho P/R/F1 = 0,34448 / 0,25703 / 0,28818. Scorer R4 lấy P bằng tỷ lệ cặp mà dự đoán thuộc tập nhãn thật, R bằng macro-recall và F1 bằng điều hòa hai số trong fold. Dùng chính cách chấm đó trên các cặp gộp từ CV bộ ba cho 0,18974 / 0,25750 / 0,21745. Lượt chia theo cặp thay cả dữ liệu fit và tập test, nên chênh lệch giữa hai lượt không đo riêng hiệu ứng của phép gộp. [Log CV theo cặp](../faithful_repro/results_r4/v3.2_ref_MDAv3.2-3_type_none_s1234.json)

**Quyết định.** Khép giả thuyết chỉ đổi đơn vị chấm trên điểm R4 đã lưu. Không hàng nào đạt đồng thời P/R/F1 trong dung sai của Bảng 3 hoặc Hình 4a. Kết luận áp dụng khi mỗi cặp nhận đúng một dự đoán, giữ nguyên nhãn test và tính recall theo loại trong fold. Quy tắc chọn một nhãn tham chiếu duy nhất cho cặp đa nhãn hoặc một tập ID khác đòi hỏi bằng chứng riêng. Chưa có căn cứ chạy thêm seed cho giả thuyết này.

Lệnh chấm là `.venv/Scripts/python -B paper_repro/check_r4_top1_units.py`. Kết quả lưu TP, support thật, số dự đoán và P/R/F1 theo fold và nhóm, cùng độ lệch từng chỉ số đến hai đích. Số đo từng loại được đối chiếu với scikit-learn. [Kết quả đầy đủ](../paper_repro/evidence/table3-v32/r4-top1-units.json) · [Mã chấm](../paper_repro/check_r4_top1_units.py)

### Bảng 3 v3.2 · cận recall khi chọn một nhãn thật cho mỗi cặp test

Giữ nguyên dự đoán Top-1 của R4, seed 1234. Mỗi cặp trong mỗi fold phải giữ đúng một nhãn thuộc phần test. Trên CV theo bộ ba, 712/10.984 lượt cặp có nhiều nhãn test để chọn, các lượt còn lại có duy nhất một nhãn. Một cặp có thể xuất hiện ở các fold khác nhau. Macro-recall lấy trung bình đều năm loại trong từng fold rồi trung bình đều năm fold. Mọi loại đều có cặp chỉ mang nhãn đó trong mỗi fold.

| Phân hoạch | Quy tắc nhãn | Macro-recall |
|---|---|---:|
| CV bộ ba, chấm theo cặp trong fold | Giữ mọi nhãn test (mốc trước) | 0,25750 |
| Cùng dự đoán và ID | Chọn một nhãn theo thứ tự ưu tiên chung, đủ 120 thứ tự | 0,24607–0,26578 |
| Cùng dự đoán và ID | Chọn nhãn thuận lợi nhất riêng cho từng cặp và từng fold, có biết dự đoán | **0,27919**, cực đại đạt được |
| CV theo cặp thực sự | Recall đa nhãn trong log R4 | 0,25703 |
| CV theo cặp thực sự | Cận trên với mọi cách giữ một nhãn thật, suy ra từ số đếm của log | **≤ 0,45049**, làm tròn lên |

**Vì sao 0,27919 là cực đại.** Nếu dự đoán thuộc các nhãn cho phép của cặp, gán nhãn đó thành nhãn tham chiếu luôn có lợi hoặc giữ nguyên recall của từng lớp liên quan. Sau bước này, TP của mỗi loại đã cố định. Các cặp còn lại đều bị dự đoán sai, nên chỉ còn quyết định phân một FN vào loại nào trong số nhãn thật của chúng. Với TP cố định, tổng của các tỷ số TP/(TP+FN) là hàm lồi theo vector FN. Có thể cho phép phân FN theo tỷ lệ để xét miền khả thi lồi. Tại một cực đại, hàm tuyến tính tiếp xúc theo gradient cũng đạt cực đại ở đó; mọi nghiệm tối ưu của hàm tuyến tính này đều tối ưu cho bài toán ban đầu theo bất đẳng thức tiếp tuyến. Tối ưu tuyến tính chỉ cần chọn loại có hệ số lớn nhất trong các loại cho phép của từng cặp. Vì thế có nghiệm nguyên tối ưu dùng một thứ tự ưu tiên chung cho **các cặp bắt buộc sai** trong mỗi fold. Duyệt đủ 120 thứ tự cho bước này cho cực đại năm fold nêu trên. Các lớp có TP bằng 0 đóng góp hằng 0 vì luôn có support dương. Phép kiểm liệt kê trực tiếp mọi cách chọn nhãn trên các ví dụ nhỏ cho cùng kết quả.

**Vì sao còn có thể kết luận cho CV theo cặp.** Dựng lại năm fold của log R4 với 8.735 cặp. Với lớp k, số TP ban đầu lấy từ recall lớp nhân support, kiểm ra số nguyên từng fold và kiểm tổng TP bằng số dự đoán trúng. Nếu có S cặp chỉ mang nhãn k thì ít nhất max(0, S−TP) cặp như vậy vẫn bị sai dù chọn lại nhãn các cặp đa nhãn. Do đó recall sau chọn nhãn không thể vượt TP/[TP+max(0, S−TP)]. Trung bình các cận cho 0,45048221. Phép nới lỏng không đòi các lớp cùng đạt cận nên chưa khẳng định giá trị này đạt được.

**Quyết định.** Recall Bảng 3 là 0,9421; biên dưới dung sai tuyệt đối 0,1 là 0,8421. Cả hai giao thức R4 trên đều nằm dưới biên ngay cả khi được chọn nhãn sau khi biết dự đoán. Vì vậy khép hướng chỉ đổi nhãn tham chiếu ở bước chấm trên các ID này. Với Hình 4a (recall 0,5253), cực đại 0,27919 cũng loại dung sai của hình cho nhánh CV bộ ba; cận 0,45049 của CV theo cặp chưa loại được biên 0,4253. Việc chọn nhãn trước huấn luyện có thể thay trọng số học được. Phép kiểm này không xác định nhãn, phân hoạch hay mô hình trong lượt công bố.

Lệnh chấm là `.venv/Scripts/python -B paper_repro/check_r4_scalar_choices.py`. [Số liệu 120 thứ tự, cực đại từng fold và số đếm dùng cho cận CV cặp](../paper_repro/evidence/table3-v32/r4-scalar-choices.json)

### Bảng 3 v3.2 · dùng đúng một nhãn loại khi huấn luyện R4 năm loại

Khóa trước quy tắc ở commit `a012844`. Chia theo cặp, seed 1234, giữ năm loại và 8.735 cặp, trong đó 2.110 cặp có nhiều nhãn. Chọn một nhãn theo mã lớn nhất của bản port cho thứ tự ưu tiên tissue, genetics, target, epigenetics, circulation. Đây là giả thuyết về tiền xử lý của lần công bố. Hai nhánh dùng đúng cùng ID, cùng nhãn scalar ở validation và test. Đối chứng giữ mọi nhãn của cặp fit, nhánh thử chỉ giữ một nhãn. Trọng số lớp trong loss được tính từ nhãn fit của từng nhánh. Tập cặp tồn tại, đầu vào ban đầu, khởi tạo và siêu tham số được ghép cặp. Epoch chọn độc lập bằng cùng scorer validation của R4.

| Fold (chỉ số từ 0) | Cặp test | Recall fit đa nhãn | Recall fit một nhãn | Epoch đã chọn (đa / một) | Số cặp đổi dự đoán |
|---|---:|---:|---:|---:|---:|
| 0 | 1.747 | 0,21912 | 0,28791 | 30 / 60 | 940 |
| 1 | 1.747 | 0,22542 | 0,32363 | 50 / 170 | 1.209 |

Trên hai fold đã đo, macro-P/macro-R/F1 điều hòa của hai giá trị này trong fold chuyển từ **0,23096 / 0,22227 / 0,22649** sang **0,27094 / 0,30577 / 0,28704**. Macro-F1 tính theo từng lớp chuyển từ 0,16118 lên 0,21622. Mức tăng recall lần lượt là 0,06879 và 0,09820. Phép đối chứng đo tác động của thay nhãn fit cùng thay đổi trọng số lớp và checkpoint do quy trình R4 dẫn ra.

**Dừng sau hai fold theo giao thức.** Dù ba fold còn lại đạt recall 1, trung bình năm fold của nhánh một nhãn chỉ có thể lên đến **(0,28790534 + 0,32362517 + 3)/5 = 0,72230610**. Giá trị này thấp hơn biên dưới đã nới do làm tròn 0,84205 và cách recall công bố 0,9421 ít nhất 0,21979. Ma trận nhầm lẫn dựng độc lập trên 3.494 ID test phân biệt và phép tính TP/support bằng phân số cho cùng cận. Ba fold cuối chưa được đo; không suy rộng hiệu số hai fold thành cải thiện trung bình năm fold. Kết luận chỉ áp dụng cho seed, quy tắc ưu tiên, split và cách chấm đã khóa.

Lệnh chấm lại từ điểm đã lưu là `.venv/Scripts/python -B paper_repro/run_r4_scalar_fit.py --score-only`. Bốn lượt huấn luyện đã lưu điểm trước khi bước xuất báo cáo gặp lỗi chuyển kiểu boolean NumPy sang JSON. Đã sửa bước xuất và chấm lại từ bốn tệp đã lưu. [Giao thức](../paper_repro/evidence/r4-scalar-fit/protocol.md) · [TP, support, số dự đoán và kết quả từng fold](../paper_repro/evidence/r4-scalar-fit/results.json)

### Bảng 3 v3.2 · bộ lọc ít nhất hai liên kết và nguồn nhãn HMDD

Bài DHGCMDA mô tả loại các miRNA và bệnh có dưới hai liên kết thực nghiệm. Kiểm hai cách đếm (cặp miRNA–bệnh phân biệt hoặc bộ ba có loại phân biệt), lọc đồng thời hai trục một lượt hoặc lặp đến ổn định. Dùng năm tệp loại của từng bộ HMDD, ghép tên sau khi bỏ khoảng trắng hai đầu và chuẩn hóa hoa/thường, không gộp tên đồng nghĩa. So các bộ ba khi chiếu lên hai danh sách ID SPLD đã biết gồm 411 miRNA và 271 bệnh. “Chiếu” ở đây đã dùng từ điển đích; phép này chưa giải thích nguồn gốc hai danh sách ID. [Mô tả tập dữ liệu của bài báo](https://link.springer.com/article/10.1186/s12859-026-06436-w)

| Nguồn trên hai trục SPLD, trước khi lọc bậc | Cặp có liên kết | Bộ ba có loại | Thiếu so với SPLD | Dư so với SPLD |
|---|---:|---:|---:|---:|
| Tensor SPLD | 8.735 | 11.748 | 0 | 0 |
| Năm tệp CUILab không tiền tố | 8.736 | 11.749 | **0** | **1** |
| Năm tệp HMDD tiền tố v3_ | 8.015 | 10.767 | 999 | 18 |

**Bộ ba dư duy nhất của bộ không tiền tố** là hsa-mir-93 / Prolactinoma / tissue, tại chỉ số SPLD từ 0 là (201, 245, 4). Dòng 4139 trong `tissue.txt` mang category `tissue_expression_ns`, PMID 25064468, cũng có trong `alldata.txt` và bộ có tiền tố. Khi chỉ bỏ category này khỏi tệp tissue không tiền tố, **1.057** bộ ba tissue có trong SPLD cũng mất hết dòng nguồn hỗ trợ. Do đó quy tắc bỏ cả category chưa giải thích được sai khác một ô. Đối chiếu độc lập bằng dựng ma trận boolean từ ID tên cho đúng một ô dư và không thiếu ô. Đây là bằng chứng tương thích về nội dung trên cùng trục, chưa chứng minh bộ tệp tác giả DHGCMDA dùng.

**Thứ tự lọc.** Lọc trên toàn bộ bảng CUILab không tiền tố rồi chiếu lên trục SPLD vẫn cho 11.749 bộ ba ở cả bốn cách lọc. Chỉ riêng bậc ≥ 2 trên bảng thô giữ 783–784 miRNA và 638–647 bệnh, còn xa kích thước công bố. Khi chiếu trước rồi lọc, hai miRNA hsa-mir-1179 và hsa-mir-1244 mất khỏi tập vì chỉ còn một bệnh trên các bộ ba đã chiếu. Trong bảng thô không tiền tố chúng lần lượt có 6 và 5 bệnh. Áp dụng cùng bốn cách lọc trực tiếp trên tensor SPLD đều giữ 8.733 cặp và 11.746 bộ ba; hai bộ ba bị bỏ đều thuộc tissue. Quan sát hai miRNA bậc một trong tensor cuối chưa đủ để suy ra tác giả bỏ qua điều kiện lọc trên nguồn trước đó.

| Tập chấm trên điểm CPU đã lưu | Số cặp test dùng lại trong 5 fold | Recall K* | Recall T* |
|---|---:|---:|---:|
| SPLD gốc | 7.855 | 0,432163 | 0,455297 |
| SPLD sau lọc bậc ≥ 2 | 7.853 | 0,432142 | 0,455279 |
| Nhãn không tiền tố trên trục SPLD | 7.855 | 0,432163 | 0,455297 |
| Nhãn có tiền tố trên trục SPLD | 7.204 | 0,423898 | 0,447158 |

Mỗi fold dùng cùng điểm và giữ nguyên ID có nhãn trong nguồn so sánh. Khi có nhiều loại, dùng cách lấy mã lớn nhất như bản port; chấm macro-recall theo năm loại rồi trung bình đều năm fold. Bộ không tiền tố giữ nguyên mọi nhãn scalar của 7.855 ID test gốc. Bộ có tiền tố loại 651 ID và thay nhãn scalar trên 96 ID còn lại. Nếu chỉ loại 651 ID và giữ nhãn SPLD, recall đạt 0,428747 / 0,451330; đổi sang nhãn có tiền tố trên cùng ID mới cho hàng cuối của bảng. Các số đo có điều kiện trên những ID đã được chấm ở lượt gốc.

**Quyết định.** Khép giả thuyết rằng chỉ lọc lại bậc hoặc đổi giữa hai nguồn nhãn khi chấm là đủ để đạt recall 0,9421 trên các dự đoán K*/T* này. Không huấn luyện lại chỉ vì một ô sai khác. Hướng dữ liệu còn khả năng giải thích giao thức là xác định điều kiện chọn 411 miRNA và 271 bệnh từ tập ban đầu mà không dùng sẵn danh sách SPLD. Quy tắc bậc ≥ 2 riêng lẻ chưa làm được việc đó.

Chạy `.venv/Scripts/python -B paper_repro/check_v32_degree_cohort.py`. [Số liệu từng cách lọc và từng fold](../paper_repro/evidence/table3-v32/degree-cohort.json) · [Mã so khớp và chấm](../paper_repro/check_v32_degree_cohort.py)

### 07/12/2026 · Nguồn thứ tự ID và giới hạn của phép lọc theo bậc trên v3.2

**Thứ tự đã tái hiện được khi biết tên.** Trong `faithful_repro/lit/cuilab_old/alldata.txt`, lấy lần xuất hiện đầu tiên của mỗi tên sau khi bỏ khoảng trắng hai đầu và chuẩn hóa hoa/thường. Giữ các tên thuộc SPLD cho đúng 411/411 vị trí miRNA và 271/271 vị trí bệnh. Tên cuối cùng của hai trục xuất hiện ở hạng 602 và 882 trong nguồn. Bản `alldata_bak210505.txt` cho cùng kết quả. Trên hai trục này, cả hai bản có đủ 11.748 bộ ba và cùng dư một bộ ba hsa-mir-93 / Prolactinoma / tissue. Với `v3_alldata.txt`, kết quả tương ứng là 3/411 và 5/266 vị trí trùng khi so trong số tên hiện diện, thiếu thêm 5 tên bệnh. Thứ tự cung cấp bằng chứng để chọn bản dữ liệu cho nghiên cứu tiếp. Phép so này dùng danh sách tên đích.

**Tự chọn tên từ nguồn thô.** Dùng năm loại thực nghiệm, danh sách miRNA từ nguồn đã tái dựng MISIM 2.0, tên chuẩn MeSH-C năm 2022 và một biến thể cho phép tên HMDD khớp qua từ điển UI đã lưu. Với biến thể sau, chỉ cần một heading ánh xạ thuộc C để tên gốc đủ điều kiện; giữ nguyên ID tên HMDD khi đếm. Mỗi ô dưới đây ghi số ID hoặc bộ ba trùng SPLD trên tổng số do quy tắc chọn. Ba hàng đầu đều lọc đồng thời hai trục sau khi áp dụng danh mục. Danh sách đích chỉ được dùng khi chấm các phương án này. [Giao thức và Bảng 1 của SPLD](https://academic.oup.com/bib/article/23/6/bbac390/6720405)

| Quy tắc | miRNA trùng / chọn | Bệnh trùng / chọn | Bộ ba trùng / chọn |
|---|---:|---:|---:|
| Tên chuẩn MeSH-C, bậc bộ ba ≥ 3 một lượt | 389 / 488 | 206 / 232 | 8.883 / 9.564 |
| Thêm ánh xạ tên, bậc bộ ba ≥ 3 một lượt | 409 / 598 | 262 / 437 | 11.367 / 16.763 |
| Thêm ánh xạ tên, bậc bộ ba ≥ 2 một lượt | 411 / 738 | 262 / 507 | 11.370 / 17.173 |
| Bản xấp xỉ cũ trên nguồn có tiền tố, ngưỡng 4/7 | 320 / 406 | 173 / 266 | 8.467 / 11.970 |

**Vì sao riêng từ điển bệnh không thể giải quyết sai khác này.** Cố ý cấp đúng 271 tên bệnh SPLD, giữ các miRNA thuộc MISIM và lặp phép loại nút có dưới 3 láng giềng phân biệt đến khi ổn định. Còn 271 bệnh và 529 miRNA. Trong đó 401 miRNA thuộc SPLD và **128 miRNA nằm ngoài SPLD**. Ví dụ, hsa-mir-1202 vẫn có ba bệnh trong đồ thị cuối gồm carcinoma, hepatocellular; glioma; ovarian neoplasms. Hai cách tính riêng bằng tập bộ ba và ma trận kề boolean cho cùng tập cặp.

Mọi nút trong đồ thị cuối đều có ít nhất ba láng giềng ngay trong đồ thị đó. Mở rộng danh mục bệnh mà vẫn giữ 271 bệnh đích chỉ có thể thêm cạnh. Đếm theo bộ ba thay cho cặp, giảm ngưỡng xuống 2 hoặc dừng sau một lượt cũng giữ toàn bộ đồ thị con này. Vì vậy **128 là cận dưới cho số miRNA dư** trên nguồn CUILab không tiền tố, với danh mục MISIM đã dùng, cùng cách giữ ID và cạnh. Một bộ lọc loại cả tên bệnh đích đã sai ngay ở trục bệnh. Nếu gộp ID, đổi nguồn cạnh hoặc áp thêm tiêu chí chọn miRNA, cận này cần được tính lại.

**Hai tiêu chí bổ sung đã kiểm.** Cả 411 miRNA SPLD đều hiện diện trong `circulation.txt`. Thêm điều kiện này trước phép kiểm với 271 bệnh thật vẫn còn 62 miRNA ngoài đích trong đồ thị cuối. Yêu cầu tên phải khớp nguyên dạng một tiền chất miRBase v22 lại loại 71/411 tên đích ngay trước bước đếm bậc. Giới hạn này áp dụng cho đối chiếu tên trực tiếp; quy đổi họ miRNA sang các locus là giả thuyết riêng. [Phiên bản miRBaseConverter dùng cho đối chiếu](https://github.com/taoshengxu/miRBaseConverter/tree/78153c95bd3547ac1e115e43a240371dc7b3adcd)

**Quyết định nghiên cứu.** Bảng 1 SPLD ghi 11.182 bộ ba cho v3.2-2 và 11.748 cho v3.2-3. Nếu cả hai xuất phát từ cùng tập cạnh, cùng cách đếm và chỉ tăng ngưỡng từ 2 lên 3 thì tập sau phải là tập con của tập trước. Số công bố tăng 566. Chưa xác định được điều kiện nào khác nhau hoặc liệu bảng có sai số ghi chép. Dùng tensor SPLD đã phục hồi cho các phép chấm cần đúng ID. Chỉ mở tiếp nhánh dựng cohort từ thô khi có một nguồn đầu vào, danh sách ID trung gian hoặc quy tắc ánh xạ miRNA có căn cứ để thử trên cả tên giữ và tên loại. Kết quả này không ước lượng recall của DHGCMDA. [Bảng 1 và mô tả hai tập](https://academic.oup.com/bib/article/23/6/bbac390/6720405)

Lệnh tái kiểm là `.venv/Scripts/python -B paper_repro/check_v32_axis_selection.py <R/sysdata.rda>` với thư viện `rdata` và archive miRBaseConverter đã khóa như phần S4. [Số liệu và danh sách 128 miRNA kèm từng bệnh](../paper_repro/evidence/table3-v32/axis-selection.json) · [Mã đối chiếu](../paper_repro/check_v32_axis_selection.py)

### Bảng 3 v3.2 · sửa phép so trong báo cáo CPU

Tính lại trên 5 tệp dự đoán mỗi cấu hình, 7.855 ID cặp dương phân biệt. Theo quy tắc Top-1 năm loại của bản port, K* đạt P/R/F1 là 0,27715 / 0,43216 / 0,33712 và T* đạt 0,32438 / 0,45530 / 0,37869. Recall phát hiện cặp có liên kết của hai lượt tương ứng là 0,84025 và 0,83427. Dòng đối chiếu T* cũ trong báo cáo CPU dùng nhầm recall tồn tại nên báo thiếu 0,1078 so với 0,9421. Khi so theo loại, T* thiếu 0,4868 và K* thiếu 0,5099. Đã sửa mã sinh báo cáo. Tệp G3 cũ ghi lại quyết định vận hành lúc chạy. Kiểm tra Git công khai của tác giả vẫn cho duy nhất nhánh main ở `06f9ba3`, chưa thấy ref mới cung cấp fold công bố. [Báo cáo CPU đã sửa](../paper_repro/evidence/cpu-plan/THESIS_RESULTS.md) · [Mã phát hành được kiểm](https://github.com/CDMBlab/DHGCMDA/tree/06f9ba3eed92e334d9a2b8003fc06d83596e5614)

### C1 v2.0 · hoán vị loại của cặp test ở bước dự đoán

Câu hỏi là liệu dự đoán loại của C1 có thay đổi khi chỉ đổi mã loại của cặp test trong đầu vào. Khóa fold 1, seed huấn luyện 1234, đủ 650 bước AdamW và 268 ID test dương. Lượt chính hoán vị 268 nhãn bằng NumPy PCG64 seed 1234, giữ tổng số nhãn từng loại, trạng thái tồn tại của tất cả các cặp, nhãn tham chiếu để chấm, trọng số và danh sách cạnh HGT cuối huấn luyện. Dựng lại hai bộ đặc trưng nút, bốn ma trận siêu đồ thị và tính lại embedding ở chế độ eval. Chạy thêm 19 hoán vị (seed 1235–1253) trên cùng fold để đo độ nhạy với cách xáo. Điều kiện diễn giải là khôi phục được ID, nhãn và điểm gốc của cả cặp dương lẫn cặp chưa ghi nhận. Báo riêng thay đổi argmax khi chỉ đổi thuộc tính cạnh HGT, chỉ đổi đặc trưng nút, chỉ đổi siêu đồ thị và khi đổi đồng thời. Đếm số cặp chuyển sang nhãn vừa gán trên các cặp thực sự đổi nhãn. Mọi chỉ số hiệu năng đều chấm với nhãn gốc.

**Đường đi trong mã.** Release chuyển ma trận loại toàn tập sang `md_p`, cũng dùng làm `md_true`. Khi chấm, giữ riêng `md_true` ban đầu và bản sao ma trận dùng làm đầu vào. Mã loại trong ma trận đầu vào đi vào đặc trưng HGCN qua phép nối và đi vào cả bốn ma trận siêu đồ thị qua phép tìm láng giềng. HGT dùng chỉ số cạnh và đặc trưng nút đã học. Đổi riêng giá trị thuộc tính trên hai chiều cạnh liên kết giữ nguyên từng điểm trong cả 268 cặp dương và 33.854 cặp chưa ghi nhận.

| Đầu vào tại cùng trạng thái cuối C1, fold 1 | Cặp đổi dự đoán / 268 | Macro-recall loại | F1 loại |
|---|---:|---:|---:|
| Gốc, khớp điểm lưu | 0 | 0,60590 | 0,52946 |
| Chỉ đổi đặc trưng nút | 18 | 0,61734 | 0,54092 |
| Chỉ dựng lại bốn siêu đồ thị từ nhãn đã hoán vị | 51 | 0,57802 | 0,49500 |
| Đổi đồng thời, seed 1234 | 64 | 0,56021 | 0,47128 |

Trong lượt chính, 179 cặp nhận mã loại khác sau hoán vị. Có 40 cặp trong số đó đổi dự đoán, 14 chuyển sang mã vừa gán và 6 rời mã vừa gán. Thêm 24 cặp giữ nguyên nhãn đầu vào cũng đổi dự đoán. So với nhãn thật, 27 dự đoán đúng thành sai và 10 sai thành đúng. Số đúng của mã 4 giảm từ 34 xuống 18 trên 132 cặp. Toàn bộ 268 hàng điểm dương thay đổi. Điều này phù hợp với việc cập nhật đầu vào của một đồ thị dùng chung giữa nhiều cặp.

Trong 20 lần hoán vị, có 47–70 cặp đổi dự đoán mỗi lần. Macro-recall nằm trong khoảng 0,50546–0,57844, trung vị 0,53801, thấp hơn mốc 0,60590 ở cả 20 lần. Đây là độ nhạy với hoán vị trên cùng fold và cùng trọng số. Nhãn loại test thực sự ảnh hưởng đến dự đoán C1 v2.0 ở bước suy luận, và nhãn đúng cho macro-recall cao hơn các hoán vị đã thử. Chưa đo mức sai lệch so với mô hình huấn luyện và chấm khi đã che nhãn test từ đầu. Phép này cũng chưa xác định tác giả có dùng đường đi này cho Bảng 3, hay nguyên nhân của 0,9421 trên v3.2.

Đếm lại bằng ma trận nhầm lẫn theo ID và khôi phục đầu vào gốc sau can thiệp đều khớp. Chạy `.venv/Scripts/python -B paper_repro/check_c1_test_types.py score paper_repro/runs/cpu/c1-cpu/fold1-final-eval.pt` trên workspace hiện tại. Trạng thái cuối đã lưu cục bộ. Chế độ `capture` dựng lại trạng thái từ release nếu cần. [Số liệu theo lớp, từng hoán vị và dự đoán theo ID](../paper_repro/evidence/v20-view-routing/test-type-permutation.json) · [Mã đối chứng](../paper_repro/check_c1_test_types.py)

### C1 v2.0 · che cặp test trước suy luận và trước huấn luyện

So ba phép đo trên cùng ID. A dùng release nguyên bản. B dùng trọng số A, xóa các cặp dương test khỏi ma trận loại, dựng lại hai bộ đặc trưng và bốn siêu đồ thị, xóa cạnh liên kết cả hai chiều trong HGT cuối. Các cạnh tương đồng HGT của B vẫn phản ánh lịch sử huấn luyện A. C xóa cùng các ô ngay trước bước dựng đồ thị đầu tiên, giữ nguyên 650 bước, khởi tạo, ID fit và nhãn tham chiếu. Cả ba dùng bốn ma trận tương đồng đóng gói. Chỉ che các cặp dương trong fold test hiện tại. B/C giữ nguyên cơ chế của release xử lý ô 0 trong loss tương phản. Chỉ số chính là macro-recall trên bốn loại. Chấm thêm P (tỷ lệ đúng), F1 điều hòa theo fold, recall từng mã lớp và số chuyển đúng/sai theo từng ID.

Quyết định mở rộng được đặt trước khi đọc kết quả C. Chạy đủ năm fold nếu A và C khác trạng thái trong/ngoài dung sai ±0,1 ở bất kỳ ô P/R/F1 nào của Bảng 3 v2.0, hoặc nếu độ lớn chênh lệch macro-recall đạt 0,05 trên fold 1. Ngưỡng 0,05 là lựa chọn nghiên cứu của lần thử này, bằng một nửa dung sai đã dùng. Giá trị fold 1 chỉ dùng quyết định có đo tiếp. Khi mở rộng, báo trung bình đều năm fold và báo chiều tác động ở bốn fold còn lại.

**Fold 1.** Điểm A khớp kho lưu cho toàn bộ 268 cặp dương và 33.854 cặp chưa ghi nhận. Macro-recall A/B/C lần lượt là 0,60590 / 0,38910 / 0,55973. F1 là 0,52946 / 0,32556 / 0,49054. Dung sai của F1 công bố 0,5970 có biên dưới 0,4970, nên kết quả A và C ở hai phía của biên. Đây là lý do mở rộng theo giao thức đã khóa tại commit `f130057`. Đổi nhãn nguồn của cả 268 cặp test trước khi che cho cùng đầu vào, loss 19,17860794 và cùng trạng thái trọng số sau bước AdamW đầu tiên. [Kết quả fold 1](../paper_repro/evidence/v20-pair-mask/summary-1.json)

**Kết quả đủ năm fold.** Chấm 1.340 cặp dương phân biệt, 268 cặp mỗi fold. Bảng lấy trung bình đều năm fold, gồm cả F1 tính riêng trong từng fold. Cột cuối đếm các ô P/R/F1 có sai lệch tuyệt đối tối đa 0,1 so với hàng DHGCMDA ở Bảng 3.

| HMDD v2.0 | Top-1 P | Macro-recall | Top-1 F1 | Số ô trong dung sai |
|---|---:|---:|---:|---:|
| Bảng 3 công bố | 0,58420 | 0,63410 | 0,59700 | — |
| A · C1 gốc | 0,50896 | 0,60245 | 0,55145 | 3/3 |
| B · Che ở suy luận, dùng trọng số A | 0,35970 | 0,43022 | 0,39109 | 0/3 |
| C · Che từ đầu huấn luyện đến suy luận | 0,45149 | 0,54384 | 0,49324 | 1/3 (recall) |

So C với A, macro-recall giảm 0,05861 và F1 giảm 0,05821. Cả hai chỉ số đều giảm trên **5/5 fold**. Khi chỉ lấy bốn fold sau quyết định mở rộng, mức giảm lần lượt là 0,06173 và 0,06303. Có 458 cặp đổi dự đoán, gồm 195 cặp đúng thành sai, 118 sai thành đúng và 145 sai thành loại sai khác. Theo thứ tự mã 1–4 của release, recall trung bình theo fold đổi từ 0,65970 / 0,78970 / 0,65847 / 0,30193 sang 0,51980 / 0,74240 / 0,65778 / 0,25536. Mã 1 giảm nhiều nhất, mã 3 gần như giữ nguyên. Mã số giữ cách đọc của release vì còn nghi vấn về tên sinh học của mã 3 và 4.

So B với A, macro-recall giảm 0,17223. Huấn luyện lại trong điều kiện đã che (C so với B) tăng macro-recall 0,11362. Vì vậy dùng trực tiếp mức giảm A→B để ước lượng mức giảm của mô hình đã huấn luyện với đồ thị che sẽ phóng đại hiệu ứng trên cấu hình này. C thấp hơn F1 công bố 0,10376, tức thấp hơn biên chấp nhận 0,4970 thêm 0,00376. Khoảng cách P là 0,13271 và khoảng cách recall là 0,09026.

**Phạm vi.** C loại 268 ô khỏi 1.498 cặp dương mỗi fold. Còn 1.230 cặp trên đồ thị, gồm 1.072 cặp fit và 158 cặp ngoài phần CV này. Bốn ma trận tương đồng đóng gói và các hằng số trọng số lớp của release vẫn được dùng. Trong loss tương phản, các ô vừa che đi vào mẫu số dành cho ô 0. Đó là một phần của tác động khi áp dụng cách che này cho C1. Nghiên cứu đo tác động trên C1 seed 1234 ở cùng phân hoạch; việc tác giả dùng đầu vào nào khi lập Bảng 3 vẫn chưa được xác định.

Cả năm lần kiểm thay nhãn test đều khớp loss, đầu vào forward và trạng thái sau cập nhật đầu. A khớp điểm release theo từng ID ở cả năm fold. Tính độc lập TP/support từ điểm của cả 15 lượt, dùng phân số cho P/R/F1, cho sai số dưới 10⁻¹⁵ so với bảng tổng hợp. Chạy `.venv/Scripts/python -B paper_repro/check_c1_pair_mask.py summary --fold 5` để đọc kết quả từ điểm đã lưu. [Kết quả từng fold, từng mã lớp và chuyển đúng/sai](../paper_repro/evidence/v20-pair-mask/summary-5.json) · [Mã phép thử](../paper_repro/check_c1_pair_mask.py)

### C1 v2.0 · tách ảnh hưởng của đặc trưng nút, siêu đồ thị và cạnh HGT ở bước dự đoán

Giữ nguyên năm checkpoint A đã kiểm chứng và chấm cùng 1.340 ID. Trong mỗi fold, xóa 268 ô test khỏi ma trận liên kết dùng để tạo đầu vào mới. Thử đủ tám tổ hợp của ba thay đổi: dùng đặc trưng nút đã che, dựng lại bốn siêu đồ thị HGCN từ ma trận đã che và xóa cạnh miRNA–bệnh test theo cả hai chiều trong HGT. Các cạnh tương đồng của HGT giữ nguyên trạng thái cuối huấn luyện. Hai tổ hợp biên tái tạo đúng từng điểm dương và âm đã lưu cho A và B trên năm fold. Chấm lại các dự đoán gốc sau tám tổ hợp cho cùng điểm ban đầu.

| Thành phần nhận đầu vào đã che | Top-1 P | Macro-recall | Top-1 F1 | Số cặp đổi loại so với A |
|---|---:|---:|---:|---:|
| Đầu vào gốc (A) | 0,50896 | 0,60245 | 0,55145 | 0 |
| Chỉ cạnh HGT | 0,48507 | 0,56094 | 0,52012 | 177 |
| Chỉ đặc trưng nút HGCN | 0,43881 | 0,53822 | 0,48237 | 316 |
| Chỉ bốn siêu đồ thị HGCN | 0,41418 | 0,50567 | 0,45477 | 426 |
| Đặc trưng nút và bốn siêu đồ thị HGCN | 0,35896 | 0,44224 | 0,39539 | 552 |
| Toàn bộ ba thành phần (B) | 0,35970 | 0,43022 | 0,39109 | 576 |

Khi cạnh HGT còn nguyên, che hai đầu vào HGCN làm macro-recall giảm 0,16021. Khi cạnh HGT đã bị xóa, cùng thao tác làm giảm 0,13072. Mức giảm xuất hiện ở cả năm fold theo cả hai thứ tự. Xét riêng từng đầu vào từ A, dựng lại siêu đồ thị làm recall giảm nhiều hơn đổi đặc trưng nút trên cả năm fold. Che riêng cạnh HGT làm giảm trung bình 0,04151; khi HGCN đã che, che thêm cạnh HGT làm giảm 0,01202. Hiệu tương tác cộng trên thang recall là +0,02949 (B − chỉ HGCN − chỉ HGT + A). Vì hiệu ứng phụ thuộc trạng thái của nhánh còn lại, các chênh lệch này không cho một tỷ lệ đóng góp duy nhất.

Chỉ xóa cạnh HGT vẫn cho **3/3 ô** trong dung sai ±0,1 của Bảng 3 v2.0, dù đã đổi 177 dự đoán. Precision ở tổ hợp đó là 0,485075, cao hơn biên dưới 0,4842 khoảng 0,000875. Chỉ dựng lại siêu đồ thị từ ma trận đã che làm cả ba ô ra ngoài dung sai. Kết quả định vị ảnh hưởng trực tiếp ở bước suy luận của C1. Thí nghiệm C trước đó mới đo tác động khi huấn luyện lại, và lần chạy của tác giả vẫn thiếu hiện vật để đối chiếu.

Lệnh `.venv/Scripts/python -B paper_repro/check_c1_mask_components.py` dùng các checkpoint C1 cuối fold đã lưu cục bộ. Tệp điểm dương lưu đủ 1.340 ID cho tám tổ hợp để tính lại P/R/F1 theo từng fold. [Số liệu tám tổ hợp](../paper_repro/evidence/v20-pair-mask/components.json) · [Điểm và ID](../paper_repro/evidence/v20-pair-mask/component-scores.npz) · [Mã đối chứng](../paper_repro/check_c1_mask_components.py)

### Bảng 3 v3.2 · cận Top-1 khi cho đổi thang điểm riêng từng loại

Câu hỏi là liệu chỉ cần đổi cách so sánh năm kênh điểm của K*/T* mới có thể đạt Bảng 3. Giữ seed 1234, nhãn scalar đã chấm, 7.855 ID dương và năm fold gốc. Cho mỗi kênh một hàm tăng nghiêm ngặt bất kỳ, dùng chung cho mọi cặp trong fold, rồi lấy đúng một loại có điểm lớn nhất. Hàm được phép khác giữa các fold. Mở rộng thêm bằng cách thử đủ 120 phép gán năm kênh cho năm nhãn, kể cả cho phép mỗi fold chọn phép gán riêng. Không học hàm hay chọn điểm mới từ nhãn test.

**Một trường hợp bắt buộc sai.** Trong K* fold 1, cặp ID (100, 66) có nhãn 2 và cặp (402, 105) có nhãn 4 (ID hai trục tính từ 0). Điểm kênh 2 của hai cặp lần lượt là 0,426758 và 0,779553. Điểm kênh 4 tương ứng là 0,085692 và 0,023018. Kênh 2 xếp cặp mang nhãn 4 cao hơn cặp mang nhãn 2, đồng thời kênh 4 xếp cặp mang nhãn 2 cao hơn cặp mang nhãn 4. Nếu sau biến đổi, kênh 2 thắng kênh 4 ở cặp thứ nhất thì nó cũng thắng nghiêm ngặt ở cặp thứ hai. Do đó ít nhất một trong hai dự đoán phải sai, kể cả khi có năm kênh để so.

Ghép các trường hợp như trên thành nhóm hai cặp test không dùng lại ID trong fold. Với nhãn a,b và support tương ứng là nₐ,nᵦ, mỗi nhóm buộc mất ít nhất 1/[5 × max(nₐ,nᵦ)] macro-recall và 1/N tỷ lệ đoán đúng, với N là số cặp test của fold. Lấy trung bình điều hòa của hai cận P và R cho cận F1 từng fold, sau đó lấy trung bình đều năm fold. Cách ghép ưu tiên hai lớp có support nhỏ, rồi lấy matching hai phía lớn nhất trên các cặp chưa dùng. Một tập nhóm hợp lệ đã đủ để chứng minh cận; chưa xác định cực đại thực sự đạt được.

| Trên cùng nhãn scalar và ID của K*/T* | Top-1 P | Macro-recall | Top-1 F1 |
|---|---:|---:|---:|
| Bảng 3 công bố | 0,79150 | 0,94210 | 0,86000 |
| Biên dưới dung sai tuyệt đối 0,1 | 0,69150 | 0,84210 | 0,76000 |
| K* quan sát | 0,27715 | 0,43216 | 0,33712 |
| K* cận trên, tên kênh cố định | 0,66990 | 0,77063 | 0,71673 |
| K* cận trên, cho hoán vị kênh trong từng fold | 0,67894 | 0,77063 | 0,71943 |
| T* quan sát | 0,32438 | 0,45530 | 0,37869 |
| T* cận trên, tên kênh cố định | 0,66659 | 0,76932 | 0,71427 |
| T* cận trên, cho hoán vị kênh trong từng fold | 0,67792 | 0,76932 | 0,71777 |

Các cận trong bảng làm tròn lên. Ở các dòng hoán vị, mỗi chỉ số còn được phép chọn ánh xạ thuận lợi riêng. Dù vậy, **mỗi chỉ số đều nằm ngoài dung sai**, kể cả khi nới thêm 0,00005 do làm tròn số công bố. Với tên kênh cố định, có 2.593 nhóm xung đột trên K* và 2.619 nhóm trên T*. ID, nhãn và recall quan sát đã đối chiếu với mười tệp điểm và hai bản completion. Kiểm độc lập từng nhóm đã lưu bằng chỉ số hàng và tính tổng tổn thất recall bằng phân số cho cùng cận.

**Quyết định.** Khép hướng đổi tên kênh hoặc hiệu chỉnh thang điểm theo lớp trên các điểm này. Các kênh vẫn có khả năng phân biệt khác nhau: AUC một loại so với các loại còn lại trên cặp dương, trung bình đều năm fold, là 0,7947 / 0,7777 / 0,5647 / 0,6670 / 0,6871 trên K* và 0,8031 / 0,7830 / 0,5607 / 0,6799 / 0,7047 trên T* (circulation, epigenetics, target, genetics, tissue). Các AUC này chỉ mô tả thứ tự theo từng kênh. Cận trên áp dụng khi mỗi kênh giữ thứ tự điểm giữa các cặp. Một hàm trộn nhiều kênh, thay checkpoint, đổi nhãn hoặc mẫu số của lần công bố là các giả thuyết khác. Giao thức tác giả cho 0,9421 vẫn chưa xác định.

Lệnh `.venv/Scripts/python -B paper_repro/check_v32_score_order.py` đọc điểm đã lưu. [Cận từng fold và từng chỉ số](../paper_repro/evidence/table3-v32/score-order-bounds.json) · [Chỉ số hàng của các nhóm xung đột](../paper_repro/evidence/table3-v32/score-order-witnesses.npz) · [Mã kiểm](../paper_repro/check_v32_score_order.py)

### Bảng 3 v3.2 · chọn nhãn scalar thuận lợi nhất và bổ sung 880 cặp còn thiếu

Giữ nguyên dự đoán argmax năm loại của K*/T*, seed 1234, cùng ID và fold của 7.855 cặp đã chấm. Tensor SPLD cho 1.890 cặp trong số này mang nhiều nhãn. Khi cho mỗi cặp chọn một nhãn thật sau khi biết dự đoán, K* vẫn sai bắt buộc trên 5.252 cặp và T* trên 4.889 cặp, vì loại được dự đoán nằm ngoài tất cả nhãn thật của cặp đó. Nếu chỉ dùng một trong 120 thứ tự ưu tiên chung cho tất cả cặp và fold, khoảng macro-recall đạt được là 0,36734–0,44083 cho K* và 0,38337–0,46346 cho T*.

| Giả thiết chấm | K* P | K* R | K* F1 | T* P | T* R | T* F1 |
|---|---:|---:|---:|---:|---:|---:|
| Nhãn scalar của port, 7.855 cặp | 0,27715 | 0,43216 | 0,33712 | 0,32438 | 0,45530 | 0,37869 |
| Nhãn thật thuận lợi nhất theo từng cặp đã chấm | 0,33138 | 0,52197 | 0,40498 | 0,37759 | 0,54527 | 0,44613 |
| Cận khi thêm 880 cặp, cho đoán đúng tất cả và tự chọn lớp | ≤ 0,39875 | ≤ 0,57580 | ≤ 0,47095 | ≤ 0,44030 | ≤ 0,60093 | ≤ 0,50818 |

P là tỷ lệ đoán trúng loại, R là macro-recall và F1 là điều hòa của P và R trong từng fold trước khi lấy trung bình đều năm fold. Ở hàng cuối, giữ nguyên 1.571 ID đã chấm trong từng fold và bổ sung 176 suất để đủ 1.747 cặp/fold, tổng 8.735 cặp. Cho mọi suất bổ sung đúng và tự do chọn lớp, kể cả khi lớp đó khác nhãn thật trong SPLD. Các số ở hàng này làm tròn lên và chỉ là cận cho dữ liệu thực. Các cận thấp hơn cả ba biên dưới dung sai 0,1 (P 0,6915, R 0,8421, F1 0,7600).

**Cách tính.** Chọn nhãn trùng dự đoán cho tất cả các lượt có thể trúng. Điều này đồng thời tối đa số trúng và không làm giảm recall lớp nào. Với các lượt còn lại, phân bổ một FN vào một trong các loại thật của cặp. Khi giữ cố định số TP bổ sung mỗi lớp, tổng TP/(TP+FN) là hàm lồi theo các FN. Có nghiệm tối ưu dùng một thứ tự ưu tiên chung cho các cặp buộc sai, như phép kiểm R4 ở trên. Với mỗi thứ tự trong số 120 thứ tự, thêm một TP cho lớp có mức tăng recall lớn nhất ở mỗi lượt. Với support s và FN f, mức tăng recall lớp là f/[s(s+1)], giảm dần khi thêm TP. So các mức tăng bằng phân số và lấy tốt nhất trên tất cả thứ tự. Do số đúng cố định sau bước chọn nhãn thuận lợi, cùng nghiệm tối đa được P, R và F1.

**Kiểm độc lập.** Từ điểm và ID gốc, dựng lại nhãn theo nghiệm lưu và tính TP/support bằng phân số cho cùng recall trên cả mười fold. Trên ví dụ nhỏ có năm lớp, thử mọi cách gán từng nhãn và ba suất bổ sung cho cùng cực đại 13/20. Một cận thô hơn chỉ dùng lỗi bắt buộc trên cặp đơn nhãn, đồng thời cho *mỗi lớp* đủ cả 176 TP bổ sung, vẫn chỉ cho R ≤ 0,69956 ở K* và ≤ 0,71893 ở T*. Kết luận vì vậy cũng đứng vững với phép kiểm đơn giản này.

**Quyết định.** Trên các dự đoán K*/T* đã lưu, việc chọn một nhãn thật khác khi chấm và tăng độ phủ test từ 7.855 lên 8.735 cặp theo cách trên vẫn chưa đủ để đạt Bảng 3. Phép kiểm giữ nguyên bố trí fold và dự đoán trên ID cũ. Nếu đổi nhãn trước huấn luyện, đổi phân hoạch hoặc đồng thời đổi cả thứ tự dự đoán và nhãn tham chiếu, cần một phép kiểm khác. [Kết quả và nghiệm từng fold](../paper_repro/evidence/table3-v32/scalar-coverage.json) · [Mã tính cận](../paper_repro/check_v32_scalar_coverage.py)

### Bảng 3 v3.2 · kênh tồn tại, seed lấy mẫu và khả năng trùng số công bố

Giả thuyết là ba số P/R/F1 0,7915 / 0,9421 / 0,8600 xuất phát từ bài toán phát hiện cặp có liên kết. Giữ điểm kênh 0 của K*/T* và năm fold của từng cấu hình. Mỗi fold có 1.571 cặp dương và 18.475 cặp chưa ghi nhận đủ điều kiện làm mẫu âm. Một lượt dùng toàn bộ 1.571 cặp dương và lấy 1.571 cặp âm phân biệt trong cùng fold. Các phép dưới đây đều tính P/R/F1 nhị phân từng lượt rồi trung bình đều 25 lượt (5 lượt/fold).

| Câu hỏi trên kênh tồn tại | K* | T* |
|---|---:|---:|
| F1 trung bình tối đa trên 25 lượt gốc, cho chọn ngưỡng riêng từng lượt | 0,80968 | 0,79522 |
| P/R/F1 trên các lượt gốc khi dùng cùng ngưỡng minh họa 0,3 | 0,74446 / 0,87320 / 0,80367 | 0,71511 / 0,87715 / 0,78781 |
| Cận xác suất F1 trung bình ≥ 0,85995 khi lấy mẫu đều không hoàn lại | < 6,01 × 10⁻³⁰ | < 1,96 × 10⁻⁴⁸ |
| P/R/F1 khi chọn mẫu âm theo điểm để dựng phản ví dụ | 0,7915004 / 0,9420751 / 0,8600069 | 0,7915018 / 0,9420751 / 0,8599996 |

**Cận xác suất.** Ở ngưỡng t, đặt n = 1.571, N = 18.475 và K là số cặp âm đủ điều kiện có điểm ≥ t. Với mẫu đều, số dương giả FP có phân phối siêu bội (N,K,n). Để F1 đạt ngưỡng làm tròn 0,85995 = 17.199/20.000, cần FP ≤ ⌊40.000 TP/17.199⌋ − n − TP. Chỉ cần xét các ngưỡng bằng điểm dương phân biệt vì nâng ngưỡng tới điểm dương kế tiếp giữ nguyên TP và chỉ có thể giảm FP. Cộng xác suất đuôi trái qua các ngưỡng, năm fold và năm lượt cho cận trên của biến cố có ít nhất một lượt đạt đích. Đây là điều kiện cần để trung bình đạt đích và không yêu cầu 25 lượt độc lập. Tính tổng xác suất bằng SciPy và kiểm bằng cận trên tổ hợp với số nguyên: với b là ngưỡng FP, chặn tổng các khối xác suất tới b bằng cấp số nhân theo tỉ số khối tại b−1 và b khi tỉ số dưới 1. Đã kiểm cận tổ hợp trên mọi bộ tham số N ≤ 16. Với năm seed cố định của release, F1 thực đã biết; cận xác suất mô tả **một đợt lấy mẫu đều mới**, có điều kiện trên kho điểm và ID này.

**Phản ví dụ chọn mẫu.** Chọn ngưỡng chung trong từng cấu hình sao cho dự đoán đúng 7.400/7.855 cặp dương. Ngưỡng là 0,238411665 với K* và 0,239612952 với T*. Ở từng fold, chọn số cặp âm có điểm trên hoặc bằng ngưỡng lần lượt là [493, 292, 392, 391, 392] và [503, 286, 387, 389, 396]. Phần còn lại lấy từ các cặp âm dưới ngưỡng. Mã dùng thứ tự ID trong kho và dịch một vị trí mỗi lượt, tạo đủ 5 mẫu/fold, từng mẫu chấm đúng 1:1. Các chỉ số được tính lại từ những cặp đã chọn, cả ba cùng làm tròn đúng hàng công bố. Cách dựng dùng nhãn test và các con số đích một cách hồi cứu.

**Quyết định.** Đổi seed lấy mẫu đều trên các điểm này rất khó giải thích việc khớp chính xác F1 nhị phân 0,8600. Ngược lại, cả ba chỉ số nhị phân có thể vào dung sai ±0,1 trên lượt gốc, thậm chí có thể khớp bốn chữ số nếu chọn mẫu theo điểm. Do đó độ gần của hàng số chưa xác định được tác giả dùng kênh nào. Kết luận Top-1 năm loại và hiện trạng tái hiện một phần giữ nguyên. Để phân biệt hai cơ chế, cần ID dương/âm của một lượt công bố cùng điểm và quy tắc chấm, hoặc bộ đếm theo từng loại và mẫu số thực tế. [Kết quả từng fold và cách dựng mẫu](../paper_repro/evidence/table3-v32/binary-draw-bounds.json) · [Mã kiểm](../paper_repro/check_v32_binary_draws.py)

### C1 v2.0 · Hoán đổi mã 3 và 4 riêng trong đồ thị

Giữ nguyên nhãn đã chọn cho từng cặp, chỉ tiêu chấm, bốn cột đầu ra và trọng số lớp. Trên fold 1, seed 1234, hoán đổi độ lớn 3 và 4 của 974 ô đã có liên kết trước khi tạo đặc trưng và đồ thị. Hai view miRNA có 194 và 247 siêu cạnh đổi thành viên; hai view bệnh có 170 và 199. ID và trạng thái có liên kết của mọi cặp giữ nguyên. Khi khôi phục mã gốc, điểm khớp kho lưu.

| C1 fold 1, cùng 268 cặp test | Top-1 P | Macro-recall | F1 | Số cặp đổi dự đoán |
|---|---:|---:|---:|---:|
| Mã gốc | 0,47015 | 0,60590 | 0,52946 | 0 |
| Đổi mã lúc suy luận, cố định trọng số gốc | 0,45522 | 0,58078 | 0,51040 | 76 |
| Đổi mã từ trước huấn luyện, cùng khởi tạo và 650 bước | 0,48507 | 0,63344 | 0,54942 | 83 |

Trên cùng 1.072 ID fit, macro-recall gốc là 0,71150 và sau huấn luyện với mã đổi là 0,72034. Trên test, số đúng theo mã gốc chuyển từ 29/21/42/34 sang 44/19/43/24 sau huấn luyện. Cả hai lượt giữ nguyên support 60/24/52/132. Mã số ảnh hưởng hàng xóm và dự đoán trong C1, ngay cả khi ý nghĩa lớp trong loss và scorer không đổi. Hiệu ứng recall khác chiều giữa đổi riêng ở suy luận và đổi từ đầu. Đây là pilot một fold. [Kết quả theo lớp](../paper_repro/evidence/type-graph/v20-inference-1.json) · [Điểm fit/test theo ID](../paper_repro/evidence/type-graph/v20-fold1-recode.npz)

### K* v3.2 · Giai đoạn đầu của loss loại trên fold 1

Ở 50 và 100 bước AdamW, cùng một mô hình ở chế độ eval chọn epigenetics cho toàn bộ 6.284 ID fit và 1.571 ID test. Tất cả ID dương đi vào loss loại đều được kiểm ở mỗi bước. Macro-recall là 0,20 ở hai tập; số đúng là 114/6.284 và 29/1.571. Các điểm tạm thời này được tính bằng cách đọc checkpoint và đánh giá ngoài tiến trình huấn luyện.

Một đối chứng giải tích giới hạn decoder phát đúng cùng một vector cho mọi cặp. Do cross-entropy của port nhận vector xác suất p, softmax bên trong cross-entropy tác động lên p lần nữa. Với n là số ID fit của từng loại, N là tổng số ID fit, w là trọng số thực tế và ε là hệ số làm trơn nhãn, phân bố đích hiệu dụng q tỉ lệ với w·[(1−ε)n + εN/5]. Nếu tất cả tọa độ dương, nghiệm chung tối ưu là p = log(q) − mean(log(q)) + 1/5. Với ε=0,1, thành phần epigenetics của p đạt 0,75521 và lớn nhất. Khi đặt ε=0 trong phép tính đối chứng, cả năm thành phần nằm trong [0,1817; 0,2139], tissue cao nhất sát epigenetics. Đã kiểm gradient tại hai nghiệm bằng chính hàm loss loại của port. Phép tính giải thích vì sao đầu ra ít phân biệt cặp có thể ưu tiên epigenetics. Nó chưa quy hiện tượng quan sát được cho riêng cơ chế làm trơn. [Bước 50](../paper_repro/evidence/type-graph/v32-intermediate-A-50.json) · [Bước 100](../paper_repro/evidence/type-graph/v32-intermediate-A-100.json) · [Nghiệm và gradient](../paper_repro/evidence/type-graph/v32-constant-loss-fold1.json)

### Bảng 3 v3.2 · So ID học loại với ID giữ lại trong K* fold 1

Sau 650 cập nhật, sáu mảng ID, nhãn và điểm dương/âm khớp từng byte với kho K*. Đọc hai tập ID từ cùng mô hình cuối, scorer giữ nguyên trên cả hai. Macro-recall fit 0,51372, test 0,47487, chênh 0,03885. P (tỷ lệ trúng loại) là 0,32813 và 0,32845. F1 lần lượt 0,40047 và 0,38832. Fit có 6.284 ID đi vào loss loại ở cả 650 bước. Test có 1.571 ID riêng. Nhãn đa loại đã gộp theo thứ tự mã của port.

| Loại | Fit · TP / support | Test · TP / support |
|---|---:|---:|
| Circulation | 586 / 930 | 162 / 266 |
| Epigenetics | 113 / 114 | 23 / 29 |
| Target | 98 / 1.887 | 25 / 452 |
| Genetics | 296 / 537 | 82 / 139 |
| Tissue | 969 / 2.816 | 224 / 685 |

Ở bước 300, TP khác 0 chỉ có ở circulation và epigenetics. Ở bước 500, cả năm loại có TP, trong đó target chỉ đúng 6 cặp fit và 2 cặp test. Đến bước 650, target vẫn chỉ được chọn 214 lần trên fit và 65 lần trên test. Khoảng cách đến 0,9421 đã hiện diện khi chấm ngay các cặp dùng để học. Các tỷ lệ này mô tả một checkpoint và một fold của bản port. Trên 1.185 cặp test đơn nhãn, macro-recall đạt 0,48305; trên 386 cặp đa nhãn, còn ba mã có support và macro-recall là 0,30614. Nếu giới hạn cùng ba lớp đó ở hai nhóm, kết quả là 0,33770 và 0,30614. [Số liệu fit và test theo ID](../paper_repro/evidence/type-graph/fold1-A.npz) · [Ma trận nhầm lẫn](../paper_repro/evidence/type-graph/v32-fit-test-1.json)

Khi giữ nguyên trọng số A, seed hoán vị 1234 làm 408/1.571 cặp test đổi dự đoán và macro-recall còn 0,42181. Cả 20 seed cố định 1234–1253 đều cho recall thấp hơn A, khoảng 0,38776–0,43912, trung vị 0,41309. Che hẳn 1.571 ô test làm 622 dự đoán đổi, recall còn 0,38009 dù tổng số đúng tăng 5. Chuyển giá trị số trong đồ thị từ thứ tự port sang thứ tự của tensor SPLD sau khi đã cố định nhãn scalar làm 490 cặp đổi, recall còn 0,37638. Phép thử dùng cùng nhãn chấm, cùng trạng thái cuối và cố định các cạnh tương đồng HGT đã học. [Can thiệp ở suy luận](../paper_repro/evidence/type-graph/v32-inference-1.json)

**Đóng góp theo lớp và gradient trên fit.** Trong hiệu macro-recall fit trừ test là 0,03884 (tính từ giá trị chưa làm tròn), riêng epigenetics đóng góp +0,03962. Bốn loại kia khi lấy trung bình đều đạt 0,39434 trên fit và 0,39532 trên test. Các số tổng hợp vì thế che khuất mức khác biệt giữa các lớp. Đã tính gradient của đúng loss loại trên 6.284 ID fit ở trạng thái cuối đối với logits sau chia nhiệt độ, kiểm lại bằng đạo hàm giải tích với sai số lớn nhất 9,98×10⁻¹¹. Cả 1.789 cặp fit target bị đoán sai đều có gradient theo chiều làm tăng logit target khi lấy bước giảm dốc trực tiếp trên logits. Xác suất target trung bình trên 1.887 cặp thật chỉ 0,09164. Trung bình chuẩn gradient theo hàng là 9,68×10⁻⁶ ở target và 4,77×10⁻⁵ ở epigenetics. Các giá trị đo riêng loss loại và đầu ra decoder ở một trạng thái; bước AdamW thực tế còn phụ thuộc đạo hàm qua trọng số chung và các loss khác. [Gradient theo lớp](../paper_repro/evidence/type-graph/v32-final-fit-gradients.json)

### Bảng 3 v3.2 · Chỉ xét lỗi trên cặp có duy nhất nhãn target

Trên năm fold K*/T* gốc, 7.855 ID test phân biệt có 2.057 cặp chỉ mang loại target trong tensor SPLD trước khi gộp nhãn. Mỗi fold có đủ năm lớp và cùng 1.571 cặp. Thứ hạng được tính trong năm kênh loại của từng cặp. Không có điểm hòa với kênh target trên 2.057 cặp này.

| Loại thực là target và chỉ có nhãn đó | Hạng 1 | Hạng 2 | Hạng 3 | Hạng 4 | Hạng 5 |
|---|---:|---:|---:|---:|---:|
| K* | 79 | 293 | 1.001 | 633 | 51 |
| T* | 152 | 349 | 916 | 574 | 66 |

K* xếp target ở hạng 3–5 trên 81,92% số cặp đơn nhãn target. T* có tỷ lệ 75,64%. Loại thường đứng đầu nhất khi nhãn thật chỉ có target là epigenetics, 821 cặp với K* và 776 cặp với T*. Trên 1.668 cặp fit chỉ mang target của K* fold 1, số đúng Top-1 là 91 và 1.290 cặp nằm ở hạng 3–5. Phần lớn lỗi ở nhóm này đã cách vị trí đầu ít nhất hai bậc.

**Cận riêng một lớp.** Cố định bộ nhãn scalar, ID và cách gộp recall của năm fold đã lưu. Cho phép đúng tất cả dự đoán ngoài nhóm target đơn nhãn, kể cả cặp đa nhãn gộp thành target. Nếu trong fold còn e lỗi ở nhóm này và n cặp scalar target, recall tốt nhất là (4 + (n−e)/n)/5. Với n theo fold bằng 452, 450, 469, 498 và 470, trung bình đều năm cận đạt **0,8310183 ở K*** và **0,8371751 ở T***, đều thấp hơn biên 0,84205 (đã nới làm tròn). Phép dựng bộ dự đoán lạc quan từ ID và tính TP/support bằng phân số khớp công thức trong mỗi fold. Riêng việc cứu mọi cặp target đang xếp thứ hai nâng cận lên 0,85621 và 0,86700; cận này chỉ nói rằng vượt biên dung sai vẫn khả thi theo số đếm.

Nếu các dự đoán ngoài nhóm đã hoàn hảo, vẫn phải sửa tối thiểu **125 lỗi target đơn nhãn ở K*** hoặc **55 ở T*** để đạt biên dung sai. Để đạt recall 0,94205, con số tối thiểu là **1.272** và **1.201**. Xếp thay đổi theo lợi ích lớn nhất 1/(25n) để tính số tối thiểu. Với K*, ngay cả khi dùng hết 293 cặp hạng hai, ít nhất 979 lượt sửa còn phải đến từ các cặp target hạng ba trở xuống. Các cận này gắn với hai kho điểm và cách chấm đã nêu. [Kết quả từng fold và cận phân số](../paper_repro/evidence/type-graph/single-target-ranks.json) · [Mã kiểm](../paper_repro/check_v32_single_target.py)

### K* v3.2 · Đổi chéo mã đồ thị sau khi huấn luyện với mã gốc hoặc mã hoán vị

Cùng fold 1, seed huấn luyện 1234, giữ cố định toàn bộ nhãn chấm và 6.284 ID fit. Hai nhánh được huấn luyện đủ 650 bước và có cùng khởi tạo, trạng thái RNG ban đầu, trọng số lớp, ID và nhãn đi vào loss loại. A dùng ma trận gốc, B hoán vị mã giữa đúng 1.571 ID test bằng PCG64 seed 1234, giữ vị trí các cặp và số lượng từng mã. B đạt macro-recall 0,49516 trên fit và 0,41860 trên test, so với 0,51372 và 0,47487 của A. Tổng số đoán đúng trên test giảm từ 516 còn 435. Có 497 dự đoán đổi, gồm 87 cặp sai thành đúng, 168 đúng thành sai và 242 đổi giữa hai loại sai.

Đánh giá chéo hai ma trận trên mỗi trạng thái cuối. Với mỗi mô hình, giữ trọng số và các cạnh tương đồng HGT cuối huấn luyện của chính lượt đó. Dựng lại các đầu vào HGCN và thuộc tính hai chiều của cạnh liên kết theo ma trận cần thử. Các ma trận tương đồng nguồn và nhãn tham chiếu dùng chung. Kết quả A/A khớp kho điểm gốc. Từ checkpoint B bước 650, kết quả B/B khớp lại toàn bộ điểm test dương và hash điểm test chưa ghi nhận của lần huấn luyện B. Dòng A/B khớp phép đo suy luận đã lưu trước đó.

| Mã khi huấn luyện | Mã khi suy luận | P | Macro-recall | F1 | Đúng trên 389 cặp chỉ mang target |
|---|---|---:|---:|---:|---:|
| Gốc | Gốc | 0,32845 | 0,47487 | 0,38832 | 21 |
| Gốc | Hoán vị | 0,28262 | 0,42181 | 0,33847 | 21 |
| Hoán vị | Gốc | 0,27307 | 0,39151 | 0,32174 | 9 |
| Hoán vị | Cùng hoán vị đã huấn luyện | 0,27689 | 0,41860 | 0,33331 | 10 |

Với trọng số A, chuyển từ mã gốc sang hoán vị làm macro-recall giảm 0,05306. Với trạng thái cuối B, cùng chuyển đổi làm tăng 0,02709. Riêng trên B, 19 hoán vị khác (seed 1235–1253) cho recall 0,37160–0,42277, trung bình 0,39005. Hoán vị dùng khi huấn luyện cao hơn 18/19 lượt này. Phép đối chiếu bổ sung có tính thăm dò, dùng chung checkpoint và tập test. Trên 389 cặp chỉ mang target, so A/A với B/B có 3 cặp được sửa, 14 cặp mất dự đoán đúng và 102 cặp chuyển giữa hai loại sai. Kết quả cho thấy sự phụ thuộc giữa trạng thái huấn luyện và cách biểu diễn đồ thị khi suy luận trên fold này. Đường huấn luyện tạo ra cả trọng số lẫn các cạnh tương đồng HGT cuối. Phép đo chưa tách riêng hai thành phần ấy và chưa xác định cách lập Bảng 3 của tác giả. [Bốn phép đo, số chuyển theo ID và 19 hoán vị](../paper_repro/evidence/type-graph/v32-crossover-B.json) · [Điểm fit và test của B](../paper_repro/evidence/type-graph/fold1-B.npz)

**Tách trọng số và đồ thị HGT cuối trong cùng pilot.** Chấm đủ tám tổ hợp giữa bộ trọng số A/B, đồ thị tương đồng HGT cuối A/B và ma trận loại đầu vào gốc/hoán vị. Hai chiều cạnh liên kết có cùng 8.735 tọa độ và đặc trưng nút bằng nhau; thuộc tính cạnh liên kết được đặt lại theo ma trận đang chấm. Các đồ thị thật sự khác nhau. Ở miRNA, A và B có lần lượt 16.928 và 17.882 cạnh tương đồng có hướng, chung 10.468. Ở bệnh, hai số là 736 và 774, chung 218.

| Trọng số | Đồ thị tương đồng HGT | Recall với mã gốc | Recall với mã hoán vị |
|---|---|---:|---:|
| A | A | 0,47487 | 0,42181 |
| A | B | 0,46922 | 0,42278 |
| B | A | 0,39868 | 0,42967 |
| B | B | 0,39151 | 0,41860 |

Với trọng số A, mã gốc cho recall cao hơn ở cả hai đồ thị; với trọng số B, cùng hoán vị đã dùng trong huấn luyện cho recall cao hơn ở cả hai đồ thị. Chỉ đổi đồ thị tương đồng làm 75–93/1.571 cặp đổi dự đoán tùy điều kiện, hiệu recall tuyệt đối lớn nhất 0,01108. Chiều tác động của mã ở suy luận đi cùng bộ trọng số trong bốn so sánh này. Lịch sử cập nhật HGT trong huấn luyện vẫn có thể ảnh hưởng qua chính trọng số đã học. [Số liệu tám tổ hợp](../paper_repro/evidence/type-graph/v32-crossover-B.json)

### Bảng 3 v3.2 · Cùng một ID khi vào fit ở bốn fold và khi vào test ở fold còn lại

Trên K* seed 1234, đã đối sánh đủ 7.855 ID dương. Mỗi ID xuất hiện đúng một lần ở test và bốn lần ở fit, với cùng nhãn scalar trong cả năm lần. Điểm test của cả năm mô hình khớp từng phần tử với kho K* gốc. Top-1 là loại có điểm cao nhất trong năm cột loại. Phép đối chiếu này đo độ lặp của lỗi giữa các mô hình dùng chung nhiều dữ liệu huấn luyện.

| Fold | Đúng/tổng trên fit chỉ mang target | Đúng/tổng trên test chỉ mang target | Số ID test chỉ mang target mà cả năm mô hình đều sai |
|---|---:|---:|---:|
| 1 | 91/1.668 | 21/389 | 340 |
| 2 | 63/1.660 | 11/397 | 352 |
| 3 | 94/1.638 | 17/419 | 368 |
| 4 | 8/1.608 | 2/449 | 392 |
| 5 | 129/1.654 | 28/403 | 351 |

Cùng 2.057 ID chỉ mang target, K* đoán đúng 79/2.057 lần trên test (3,84%) và 385/8.228 lượt trên fit (4,68%). Trong 79 ID đúng trên test, 22 ID sai ở cả bốn lần trên fit. Tỷ lệ cả năm mô hình đều sai là 1.803/2.057 (87,65%) ở target, 899/2.141 (41,99%) ở tissue, 311/1.196 (26,00%) ở circulation, 94/441 (21,32%) ở genetics và 0/130 ở epigenetics. Target là lớp có lỗi lặp nhiều nhất trên các ID đơn nhãn. So sánh này chưa tách được tác động nhân quả của việc đưa một ID vào fit.

Nếu cho phép biết nhãn thật và chọn riêng cho mỗi ID một trong năm dự đoán Top-1, bốn lựa chọn đến từ mô hình đã học chính ID đó. Chỉ giữ 1.803 lỗi target bắt buộc và giả định mọi ID khác đều đúng cho cận macro-recall 0,84588. Cận riêng lớp này còn cao hơn biên dung sai 0,84205. Khi tính đúng các lỗi bắt buộc của **tất cả** 7.855 ID, cực đại đạt 0,64260 (từng fold 0,65362 / 0,64553 / 0,63764 / 0,62678 / 0,64942). Mỗi ID được tính là đúng nếu có ít nhất một dự đoán trùng nhãn. Lấy trung bình recall năm loại trong từng fold rồi trung bình đều năm fold. Đã kiểm riêng bằng cách gom theo ID, dựng trực tiếp năm vector dự đoán và gọi recall_score. Cực đại thấp hơn biên dung sai 0,19945 và thấp hơn số công bố 0,9421 khoảng 0,29950. Kết quả loại được giả thuyết chọn nhầm giữa năm bộ dự đoán Top-1 đã lưu, trong phạm vi bộ ID, nhãn scalar và cách gộp đang xét. Các trọng số ở epoch khác, cách chấm khác và giao thức tác giả vẫn là những câu hỏi riêng. [Bảng chéo và cận theo fold](../paper_repro/evidence/type-graph/single-target-ranks.json) · [Mã tính](../paper_repro/check_v32_single_target.py)

### Bảng 3 v3.2 · Có thể giải thích recall công bố bằng thời điểm chọn mô hình không?

**Bài báo và đường chạy phát hành.** Bản công bố chính thức, trang 13, mô tả Adam, điều chỉnh tốc độ học và dừng sớm theo kết quả validation. Trang 14 mô tả bốn phần train và một phần test cho CV theo cặp. Hai đoạn này chưa cho biết ID validation nội bộ, chỉ số, chu kỳ đánh giá, số lượt chờ hoặc epoch được chọn cho mỗi fold Bảng 3. Bản Article in Press trang 22 cũng có mô tả dừng sớm. Tại commit phát hành `06f9ba3`, `--validation=5` là số fold, `--epoch=650` là số vòng mặc định. Vòng CV dùng bốn phần train, một phần test. Mã có dựng một tập mang tên independent trong bộ nạp, nhưng đường gọi trainer và evaluator của vòng CV không dùng nó để chọn epoch. Trainer kiểm NaN, cập nhật AdamW, rồi chấm trạng thái hiện tại sau khi thoát vòng lặp. Hàm gọi tạo ReduceLROnPlateau với patience=50 thành biến cục bộ. Trainer chỉ gọi scheduler nếu optimizer mang thuộc tính scheduler. Cả năm trạng thái K* A lưu epoch 650, lr cuối 0,0001 và trường scheduler bằng None. Tệp completion cũng ghi đúng 650 bước AdamW cho từng fold. [Bản công bố chính thức](https://doi.org/10.1186/s12859-026-06436-w) · [Vòng huấn luyện và lần gọi test](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3/main_experiments_hetero1.py#L771-L913) · [Khởi tạo optimizer và gọi trainer](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3/main_experiments_hetero1.py#L1375-L1388) · [Kết quả K*](../paper_repro/evidence/cpu-plan/v32-K_star-1234-cpu/completion.json)

**Các mốc thực sự quan sát được.** Trên fold 1 K*, đã tính lại macro-recall từ đường chéo ma trận nhầm lẫn và support của 1.571 cặp test. Năm mốc 50, 100, 300, 500 và 650 cho lần lượt 0,20000, 0,20000, 0,30964, 0,38894 và 0,47487. Bốn mốc đầu chỉ còn bảng chấm fit/test trong kho bằng chứng, bộ lưu trạng thái để chạy tiếp đã ghi đè sang epoch 650. Các bảng này không chứa điểm validation theo epoch. Chọn mốc bằng cách nhìn điểm test sẽ không tái hiện được thao tác dừng sớm mô tả trong bài. [Mốc 50](../paper_repro/evidence/type-graph/v32-intermediate-A-50.json) · [Mốc 100](../paper_repro/evidence/type-graph/v32-intermediate-A-100.json) · [Mốc 300](../paper_repro/evidence/type-graph/v32-intermediate-A-300.json) · [Mốc 500](../paper_repro/evidence/type-graph/v32-intermediate-A-500.json) · [Mốc 650](../paper_repro/evidence/type-graph/v32-fit-test-1.json)

**Mức thay đổi cần thiết trên K*.** Giữ ID, nhãn scalar và cách chấm. Tính recall mỗi fold trực tiếp bằng argmax năm cột loại trên điểm test gốc. Nếu cho phép thay checkpoint ở k fold và giả định mỗi fold thay đạt recall bằng 1, cận thuận lợi nhất bằng (k + tổng recall của 5−k fold giữ lại tốt nhất) / 5. Duyệt tất cả tập con cho cùng kết quả.

| Số fold cho phép thay checkpoint | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Macro-recall lớn nhất nếu các fold thay đều hoàn hảo | 0,43216 | 0,55334 | 0,66862 | 0,78296 | 0,89497 | 1,00000 |

Vì vậy, để đạt biên dung sai 0,84205, thời điểm chọn mô hình phải mang lại thay đổi ở ít nhất bốn fold. Nếu giữ fold 1 ở mốc tốt nhất đã quan sát (0,47487), bốn fold còn lại cần đạt trung bình ít nhất 0,93384. Để số năm fold làm tròn thành 0,9421, cả năm phải thay đổi. Cận này không xác định điểm của các epoch chưa đo và cũng không áp dụng khi thay bộ ID hoặc cách chấm.

**Đối chiếu với nhánh đã dùng validation.** R4 CV theo cặp trên v3.2 tham chiếu tách 10% từ phần train của mỗi fold, đánh giá Top-1 F1 trên validation mỗi 10 epoch, lưu trạng thái tốt nhất và dừng sau 10 lần đánh giá liên tiếp không tăng. Đối chiếu 15 dòng dừng trong log với 15 bản ghi kết quả ở ba seed cho thấy epoch được chọn và F1 validation khớp đến độ chính xác của log. Cả 15 lần đều dừng sau mốc tốt nhất 100 epoch. Recall test dưới đây lấy trung bình qua năm loại rồi qua năm fold theo cách chấm đa nhãn của R4.

| Seed R4 | Epoch do validation chọn theo thứ tự fold | Macro-recall test |
|---|---|---:|
| 1234 | 30, 450, 30, 420, 10 | 0,25703 |
| 1 | 40, 10, 490, 10, 30 | 0,23707 |
| 2 | 10, 110, 10, 330, 40 | 0,25158 |

R4 xác nhận có thể triển khai dừng sớm và truy được quyết định ở từng fold. Dữ liệu đa nhãn, phân hoạch, đồ thị, hàm loss và optimizer khác K*, nên hiệu số recall giữa hai nhánh chưa đo được tác động riêng của việc chọn epoch. Hiện tái hiện được quy tắc lấy trạng thái cuối của release. Việc tác giả đã dùng checkpoint nào cho Bảng 3 vẫn bỏ ngỏ. [Mã chọn trạng thái R4](../faithful_repro/code/faithful_r4.py) · [Seed 1234](../faithful_repro/results_r4/v3.2_ref_MDAv3.2-3_type_none_s1234.json) · [Seed 1](../faithful_repro/results_r4/v3.2_ref_MDAv3.2-3_type_none_s1.json) · [Seed 2](../faithful_repro/results_r4/v3.2_ref_MDAv3.2-3_type_none_s2.json)

### Bảng 3 v3.2 · Thử trực tiếp thời điểm dừng trên cùng quỹ đạo K*

Quy tắc được chốt ở commit `ebf45a9` trước khi có điểm test của checkpoint được chọn. Dùng 880 cặp dương ngoài toàn bộ năm fold K* để chọn epoch, giữ nguyên 6.284 ID đi vào loss loại và 1.571 ID test mỗi fold. Tập validation có lần lượt 115, 12, 274, 80 và 399 cặp theo thứ tự circulation, epigenetics, target, genetics, tissue. Các ID validation và test vẫn có mã loại trong đồ thị toàn tập. Cách tách này giữ nguyên đường huấn luyện để đo riêng quyết định dừng. Quy tắc chọn F1 validation của scorer K* sau mỗi 10 bước và dừng khi đã qua 10 lần đánh giá liên tiếp không tăng. Đây là lựa chọn của nghiên cứu này. [Quy tắc trước khi chạy](../paper_repro/evidence/v32-epoch-selection/protocol.md)

| Fold | Epoch chọn / epoch dừng | F1 validation tại epoch chọn / 650 | Macro-recall test tại epoch chọn / 650 | Đổi từ sai thành đúng / từ đúng thành sai khi dùng epoch chọn |
|---|---:|---:|---:|---:|
| 1 | 10 / 110 | 0,08432 / 0,36144 | 0,21263 / 0,47487 | 33 / 437 |
| 2 | 10 / 110 | 0,05532 / 0,28826 | 0,20617 / 0,39413 | 26 / 314 |

Từ epoch 20 đến 110, ở cả mười lần kiểm tra của mỗi fold, toàn bộ 880 cặp validation được dự đoán là epigenetics. Chỉ 12 cặp có nhãn scalar đó. Điều này giải thích vì sao F1 đứng ở 0,02553 suốt thời gian chờ. Cả hai fold đều giữ epoch 10. F1 validation ở epoch 650 được chấm sau khi khóa quyết định. Nó cho thấy cả hai mô hình về sau đã vượt mốc khiến quy tắc dừng chọn epoch 10.

**Quyết định theo cận.** Sau fold 1, nếu bốn fold còn lại hoàn hảo thì trung bình recall có thể đạt 0,842526, vẫn trên ngưỡng dung sai 0,84205. Sau fold 2, ngay cả khi cho ba fold còn lại recall bằng 1, cận còn **0,683761**. Dừng ở hai fold theo quy tắc đã khóa. Đây là cận trên cho năm fold ở cấu hình đã thử. Điểm thực đo chỉ gồm 3.142 cặp test của hai fold. Các lựa chọn khác về tập validation, chỉ số hoặc số lượt chờ vẫn có thể chọn epoch khác. [Số liệu fold 1](../paper_repro/evidence/v32-epoch-selection/fold1.json) · [Số liệu fold 2](../paper_repro/evidence/v32-epoch-selection/fold2.json) · [Cận bằng phân số và kết quả kiểm validation ở epoch 650](../paper_repro/evidence/v32-epoch-selection/decision.json)

**Kiểm tra đường huấn luyện.** Lượt thử kỹ thuật ban đầu lệch loss ở epoch 50 do thao tác deepcopy của PyG Linear khởi tạo một lớp tạm và tiêu thụ RNG. Lượt đó đã dừng trước khi chấm test. Bản sửa bảo toàn RNG quanh cả thao tác sao chép và chấm validation. Ở hai fold đã báo cáo, khởi tạo, RNG đầu và hash các đầu vào khớp đối chứng. Tất cả thành phần loss ghi ở epoch 1, 50 và 100 khớp đến bốn số thập phân. Chạy trainer gốc đến epoch 10 mà không gắn phép đo validation cho lại đúng từng phần tử của ma trận 1.571 × 6 điểm test ở mỗi fold. Chấm lại checkpoint 650 trên tập validation và test ghép chung cũng trả về điểm test khớp kho gốc. Ma trận nhầm lẫn của các trạng thái được chọn, số chuyển đúng/sai và cận phân số đã được tính lại từ các tệp điểm. [Mã chạy](../paper_repro/check_v32_epoch_selection.py) · [Kiểm epoch 10 fold 1](../paper_repro/evidence/v32-epoch-selection/native-prefix-1.json) · [Kiểm epoch 10 fold 2](../paper_repro/evidence/v32-epoch-selection/native-prefix-2.json)

### Bảng 3 v3.2 · Chấm trực tiếp đủ 8.735 cặp dương với năm checkpoint K* cuối

Lần trước 880 cặp còn thiếu được đưa vào bằng một cận giả định. Lần này chấm cả 880 cặp bằng từng checkpoint K* epoch 650. Cùng lần suy luận đó, điểm của 1.571 cặp test gốc trong từng fold khớp từng phần tử với kho đã lưu. Đối chiếu với tensor đa nhãn cho đủ 8.735 cặp và 11.748 nhãn dương. Trong 880 cặp bổ sung có 660 cặp đơn nhãn và tổng cộng 1.192 nhãn. Các cặp bổ sung nằm ngoài loss loại của cả năm mô hình, nhưng đồ thị đầu vào vẫn chứa mã loại toàn tập.

Giữ cố định 7.855 lượt dự đoán test gốc. Để mỗi cặp bổ sung chỉ đóng góp một lần, sắp ID theo tọa độ tensor rồi dùng PCG64 seed 1234 hoán vị 880 vị trí gán fold, đúng 176 vị trí mỗi fold. Mỗi fold hoàn chỉnh có 1.747 ID khác nhau, tách khỏi 6.284 ID fit của mô hình tương ứng. Đây là phép chấm mở rộng trên checkpoint đã có. Một lượt huấn luyện CV trên đủ 8.735 cặp sẽ có 6.988 ID ở bốn fold train, nên phép đo này chưa tái hiện cách huấn luyện đó.

| Chỉ số, trung bình đều qua năm fold | 7.855 cặp gốc | 8.735 cặp đầy đủ |
|---|---:|---:|
| K* · tỷ lệ đúng một nhãn scalar | 0,27715 | 0,27487 |
| K* · macro-recall năm loại | 0,43216 | 0,43056 |
| K* · F1 điều hòa hai chỉ số trong fold | 0,33712 | 0,33495 |
| SPLD đa nhãn · tỷ lệ cặp trúng ít nhất một nhãn thật | 0,33138 | 0,32833 |
| SPLD đa nhãn · số cặp trúng / tổng nhãn thật | 0,24647 | 0,24396 |
| SPLD đa nhãn · trung bình theo cặp của trúng / số nhãn thật | 0,26436 | 0,26217 |

Cả hai phép chấm dùng cùng điểm dự đoán. Đối chiếu thứ tự kênh với tensor trước khi chấm. Mọi hàng điểm dùng cho bảng có loại đứng đầu duy nhất. 2.177/7.855 cặp gốc có dự đoán trùng nhãn scalar, và 224/880 cặp bổ sung trùng nhãn theo cách gán đã chọn.

**Độ nhạy với việc phân 880 cặp.** Số cặp được đúng 0, 1, 2, 3, 4 và 5 mô hình đoán trúng lần lượt là 471, 106, 79, 66, 66 và 92. Cho phép biết nhãn thật để phân cặp thuận lợi hoặc bất lợi nhất, vẫn buộc đủ 176 cặp mới mỗi fold. Bài toán gán nguyên đạt từ 92 đến 409 cặp mới đúng. Một phép ghép cặp hai phía độc lập cho cùng hai đầu mút. Vì vậy **tỷ lệ đúng scalar trên toàn bộ cặp chỉ có thể nằm trong [0,25976; 0,29605]**. Đây là hai cực trị đạt được.

Riêng macro-recall, đối với từng lớp trong từng fold, gọi h và n là TP và support gốc, g là số cặp bổ sung của lớp mà checkpoint đoán đúng, chặn g ở 176. Cho phép lớp nhận cả g cặp đúng và bỏ qua mọi lỗi thêm cho cận (h+g)/(n+g). Lấy trung bình qua năm lớp và năm fold cho **cận trên 0,50679** với mọi cách gán cân bằng, thấp hơn biên dung sai 0,84205. Đây là cận nới lỏng vì các lớp và các fold có thể cùng đòi một suất gán. Việc tính lại từ vector nhãn và dự đoán trên từng ID cho cùng cả ba chỉ số SPLD và macro-recall scalar. Kết quả chốt phần thiếu ID ở khâu chấm K*; tác động khi đưa các ID vào huấn luyện theo phân hoạch mới vẫn là câu hỏi riêng. [Điểm của 5 mô hình trên 880 ID và cách gán](../paper_repro/evidence/type-graph/complete-pair-scores.npz) · [Số từng fold và các cận](../paper_repro/evidence/type-graph/complete-pairs.json) · [Mã kiểm](../paper_repro/check_v32_complete_pairs.py)

### Bảng 3 v3.2 · Huấn luyện K* trên 6.988 cặp dương trong mỗi fold

Đã hoàn tất hai fold, mỗi fold đủ 650 bước AdamW. So với K* gốc, mỗi fold bổ sung 704 cặp dương vào cả loss tồn tại và loss loại, giữ 62.840 ID âm, cùng khởi tạo và ma trận đầu vào. Hai mô hình được chấm trên cùng 1.747 ID test trong mỗi fold. Có tổng cộng 3.494 ID test phân biệt. Với từng fold, tập train và test rời nhau và hợp của chúng bằng đúng 8.735 cặp dương của tensor. Việc giữ số mẫu âm cố định làm tỷ lệ âm/dương ở loss tồn tại đổi từ 10 xuống khoảng 8,99. Mã loại của các cặp test vẫn xuất hiện trong đồ thị toàn tập như K* gốc. Cách phân 880 cặp bổ sung và điều kiện dừng đã khóa ở commit `7632f04`. [Giao thức](../paper_repro/evidence/v32-complete-fit/protocol.md)

| Fold | Số cặp dương train | Tỷ lệ trúng trên test | Macro-recall | F1 |
|---|---:|---:|---:|---:|
| 1 | 6.284 | 0,32627 | 0,47667 | 0,38739 |
| 1 | 6.988 | 0,30738 | 0,45091 | 0,36557 |
| 2 | 6.284 | 0,21637 | 0,39026 | 0,27839 |
| 2 | 6.988 | 0,16485 | 0,38888 | 0,23155 |

Trên 1.571 cặp test gốc, macro-recall giảm 0,02388 và 0,00099 ở hai fold. Trên 176 cặp bổ sung, giảm tương ứng 0,03420 và 0,02286. Xét toàn bộ test, fold 1 có 63 cặp sai thành đúng và 96 cặp đúng thành sai. Fold 2 có 29 cặp sai thành đúng và 119 cặp đúng thành sai. Ở fold 2, số dự đoán đúng tissue giảm từ 114 xuống 28 trên 782 cặp, trong khi epigenetics tăng từ 24 lên 28 trên 32 cặp. Macro-recall cho mỗi lớp cùng trọng số, nên mức giảm của tỷ lệ trúng theo cặp lớn hơn mức giảm của macro-recall ở fold này.

**Dừng sau fold 2.** Cho ba fold còn lại recall bằng 1 thì trung bình năm fold tối đa là (0,45091423 + 0,38887799 + 3) / 5 = **0,76795845**, dưới biên dung sai 0,84205. Đã đối chiếu lại nhãn từ tensor, ma trận nhầm lẫn, số cặp đổi đúng/sai và cận bằng phân số từ các điểm theo ID. Hai phép thử liên tiếp đã kiểm việc bổ sung các cặp bị bỏ ở bước chấm và ở bước học có giám sát. Trong cấu hình K* và phân hoạch đã khóa, chúng chưa giải thích được recall 0,9421. Các số thực đo chỉ bao phủ hai fold của phép huấn luyện mới. [Điểm fold 1](../paper_repro/evidence/v32-complete-fit/fold1.npz) · [Điểm fold 2](../paper_repro/evidence/v32-complete-fit/fold2.npz) · [Đối chiếu từng nhóm và cận](../paper_repro/evidence/v32-complete-fit/result.json)

### Bảng 3 v2.0 · Có thể khớp đồng thời ba số với chính hàm chấm phát hành không?

**Câu trả lời phụ thuộc vào phân hoạch.** Xét một lượt năm fold, mỗi cặp dương cho một dự đoán và một nhãn scalar, P là tỷ lệ đúng, R là trung bình recall các lớp hiện diện, F1 lấy điều hòa P và R trong fold. Lấy trung bình đều qua năm fold. Số công bố là 0,5842 / 0,6341 / 0,5970. [Bảng 3](../_pdf_text/p28.txt) · [Hàm chấm tại commit phát hành](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3/Calculate_Metrics.py#L263-L375)

| Bộ cặp và cách gộp | Kiểm khớp bốn chữ số |
|---|---|
| C1 gốc, 5 × 268 cặp | P có dạng H/1.340 với H nguyên. Hai mức kề mục tiêu là 782/1.340 = 0,58358 và 783/1.340 = 0,58433. Không mức nào làm tròn thành 0,5842. |
| Đủ 1.498 cặp, cộng số đúng trước khi chia tổng | Khoảng 1.498 × [0,58415; 0,58425] không chứa số nguyên. |
| Đủ 1.498 cặp, chấm riêng 300/300/300/299/299 rồi lấy trung bình | Có bộ dự đoán giả định cho 0,584216 / 0,634089 / 0,597039 trên đúng nhãn và ID đã lưu. Cả ba số làm tròn khớp Bảng 3. |
| C1 thực đo trên cùng 1.498 cặp với cách gộp ở hàng trên | 0,514045 / 0,596094 / 0,551791. Cả ba ô trong dung sai 0,1. |

Gọi A và B là tổng số đúng trong nhóm ba fold có 300 cặp và nhóm hai fold có 299 cặp. P = (A/300 + B/299)/5. Duyệt nguyên cho hai khả năng để P làm tròn đúng. Khi A+B = 875, B phải thuộc 367–411. Khi A+B = 876, B phải thuộc 68–112. Từ 770 dự đoán scalar đúng của C1 cần tăng ròng ít nhất 105 để đạt P công bố. Ngay cả khi cho từng cặp đa nhãn chọn nhãn thật thuận lợi nhất sau khi biết dự đoán, chỉ có 825/1.498 dự đoán trùng bất kỳ nhãn thật nào của cặp. Vì thế vẫn cần ít nhất 50 cặp đang đoán trượt toàn bộ nhãn chuyển thành trúng để đạt P. Hai số này là điều kiện cần cho P.

**Điều kiện kiểm tra được nếu có điểm từng fold.** Ký hiệu d = (P−R)/(P+R) trong mỗi fold, lấy trọng số tỉ lệ P+R. Từ H(P,R) = (P+R)(1−d²)/2 suy ra phương sai có trọng số của d bằng 2 × [H(P̄,R̄) − F̄] / (P̄+R̄). Khi tính cả biên làm tròn, ba ô công bố đòi hỏi độ lệch chuẩn có trọng số ít nhất **0,134545**. C1 đủ cặp cho **0,021046**. Bốn lượt fork seed 0/1/42/1234 đã ghi đủ ba trung bình trong log, tương ứng **0,03431 / 0,00898 / 0,05395 / 0,03352** theo cùng giả thiết về scorer. Các lượt này chỉ dùng làm mốc so sánh mô tả. Độ phân tán cần thiết chưa xác định được độ phân tán thực của tác giả.

Các số TP giả định được tìm sau khi biết đích công bố. Đã dựng dự đoán bốn loại cho từng ID, gọi trực tiếp hàm Top-1 phát hành, kiểm công thức gộp bằng phân số và tính lại từ nhãn bằng scikit-learn. Kết quả chứng minh khả năng đồng thời của ba ô trên phân hoạch đủ cặp; chưa có căn cứ gán ma trận nhầm lẫn này cho lần công bố. [TP theo lớp và số liệu từng fold](../paper_repro/evidence/table3-v20-coverage/joint-feasibility.json) · [Mã kiểm](../paper_repro/check_v20_table3_feasibility.py)

### Bảng 3 v2.0 · Sai khác còn lại có thể do làm tròn điểm trước khi lấy Top-1 không?

Trên 1.498 cặp của C1 đủ năm fold, dùng bốn xác suất loại ở đầu ra, bỏ kênh tồn tại. Giữ nhãn scalar cuối CSV, ID và cách tính trung bình đều qua năm fold. Thử làm tròn từng xác suất đến số chữ số thập phân nêu dưới đây rồi mới gọi scorer gốc. Cột cuối cho phép biết nhãn thật và tùy chọn bất kỳ lớp đồng hạng đầu nào cho từng cặp.

| Số chữ số thập phân giữ lại | Cặp hòa hạng đầu | P theo scorer phát hành | P cao nhất nếu phá hòa thuận lợi |
|---|---:|---:|---:|
| Điểm gốc | 0 | 0,514045 | 0,514045 |
| 4 | 0 | 0,514045 | 0,514045 |
| 3 | 1 | 0,514045 | 0,514713 |
| 2 | 7 | 0,514045 | 0,516713 |
| 1 | 57 | 0,507378 | 0,528060 |

**Mức chênh tối thiểu nếu chỉ yêu cầu P khớp.** Gọi g là chênh lệch giữa xác suất cao nhất của một cặp và xác suất gốc của loại được chọn cho cặp đó. Cho tự chọn một loại với g ≤ δ trên từng cặp. Để P trung bình làm tròn đúng thành 0,5842, δ nhỏ nhất là **0,2969203591**. Với cùng δ, một cách chọn có P/R/F1 là 0,584152 / 0,653167 / 0,616520. Ngay trước mốc này, hai fold 299 cặp chỉ có thể đúng tối đa 188 + 178 = 366 cặp; tới mốc này có thể đúng 189 + 178 = 367. Nhánh tổng 875 lần trúng cần ít nhất 367 lần trúng ở hai fold đó, còn nhánh 876 đòi nhiều nhất 112, dưới cả số trúng bắt buộc ở đây. Vì thế ngưỡng này dành cho việc làm tròn **đúng ô P**; vượt đơn thuần giá trị P công bố là một bài toán khác.

**Mức chênh cần thiết để cả ba ô khớp.** Khi cố định cùng nhãn và scorer, ít nhất một cặp phải chuyển sang loại có xác suất thấp hơn hạng đầu **ít nhất 0,7953346223** (giá trị gốc 0,7953346222639084). Đây là cận dưới. Một cách chọn cụ thể dùng các số TP đã dựng ở phép kiểm trước đạt đủ ba ô với δ = 0,992253. Các lựa chọn sử dụng nhãn thật và chỉ dùng để kiểm khả năng số học. Khoảng giữa hai cận chưa xác định được ngưỡng tối ưu đồng thời.

Cách kiểm cận dưới dùng đặc tính F1 của release. Trong fold j, đặt pⱼ là tỷ lệ trúng, rⱼ là macro-recall và H là trung bình điều hòa. Với D = (P̄−R̄)/(P̄+R̄), hiệu H(P̄,R̄)−F̄ bằng trung bình của [(pⱼ−rⱼ)−D(pⱼ+rⱼ)]²/[2(pⱼ+rⱼ)], quy ước 0 khi cả hai bằng 0. Ba ô đã in đòi hiệu này ít nhất 0,011027996 sau khi nới biên làm tròn. Ở mỗi δ, đếm theo lớp số ID bắt buộc đúng và số ID có thể đúng. Các TP nằm trong tích bốn khoảng đếm. Vì biểu thức bình phương chia cho hàm tuyến tính dương là hàm lồi của pⱼ,rⱼ khi giữ D, chỉ cần kiểm 16 đỉnh mỗi fold để chặn trên. Với mỗi đỉnh, kiểm hai đầu mút D do biên làm tròn cho phép. Tổng hợp các cực đại độc lập làm cận thuận lợi hơn cho giả thuyết. Ngay dưới δ = 0,7953346222639084, cận trên cho hiệu chỉ đạt 0,010976484. Đã kiểm lại các cực trị theo lớp và hai phía của ngưỡng P bằng phép đếm riêng. [Mã kiểm](../paper_repro/check_v20_score_margins.py) · [Số từng fold và các ngưỡng](../paper_repro/evidence/table3-v20-coverage/score-margins.json)

C1 vẫn đạt dung sai 0,1 ở cả ba chỉ số khi dùng điểm gốc. Phép kiểm loại sai khác do làm tròn hoặc phá hòa đã xét như lời giải thích cho **khớp bốn chữ số** của Bảng 3 trên các điểm đó. Nó chưa cho biết tác giả dùng những điểm hay phân hoạch nào.

### Bảng 3 · Giữ số hàng xóm của từng nút và đổi các cặp nối trong HGT

Bài báo mô tả HGT tổng hợp thông tin từ các nút lân cận qua hai tầng. Ta có thể kiểm trực tiếp ở bước suy luận xem danh tính các nút lân cận có ảnh hưởng tới dự đoán loại khi giữ số hàng xóm cố định. Trên cả năm checkpoint C1 và năm checkpoint K* của seed huấn luyện 1234, chạy lại mô hình gốc đã khớp từng phần tử với kho ID, nhãn và điểm của cả cặp dương lẫn cặp chưa ghi nhận. Hai tầng HGTConv trên cả mười checkpoint đều có tám head mỗi tầng. Bản xuất bản ghi bốn head mỗi tầng ở trang 12. [Bài báo](https://doi.org/10.1186/s12859-026-06436-w)

Chỉ thay các cạnh liên kết miRNA–bệnh ở đầu vào HGT cuối. Trong từng nhóm cùng mã loại scalar, lấy hai cạnh, đổi hai đầu bệnh, bỏ lượt tạo cạnh trùng và cập nhật cả chiều ngược. Như vậy từng miRNA và từng bệnh giữ đúng số cạnh của **từng mã loại**. Giữ toàn bộ cạnh tương đồng, đặc trưng nút, siêu đồ thị, nhãn chấm và trọng số. Thử 10 lượt đổi trên mỗi cạnh, dùng cùng ba seed 1234/1235/1236 cho hai phiên bản. Đây là ba đồ thị thay thế trên cùng một bộ trọng số mỗi fold. Đối chứng chỉ đảo thứ tự duyệt cạnh liên kết cho **0** cặp đổi Top-1 trên cả 10 fold, độ lệch điểm lớn nhất dưới 0,000002.

| Kết quả trên cặp dương test | C1 · HMDD v2.0 | K* · HMDD v3.2 |
|---|---:|---:|
| Số ID riêng qua năm fold | 1.340 | 7.855 |
| Cạnh gốc được thay trong mỗi đồ thị | 1.129–1.134 / 1.498 | 5.814–5.851 / 8.735 |
| Số ID đổi Top-1 mỗi lượt | 343–373 | 2.082–2.189 |
| Macro-recall gốc → sau đổi | 0,60245 → 0,55085–0,55969 | 0,43216 → 0,39045–0,39670 |
| F1 gốc → sau đổi | 0,55145 → 0,49679–0,50825 | 0,33712 → 0,29764–0,30232 |

Mỗi chỉ số trong bảng là trung bình đều của năm fold. Khoảng là min–max của ba lượt đổi. Macro-recall giảm trong từng fold ở cả ba lượt trên cả hai phiên bản. Do đó các cạnh nối đúng cặp cung cấp thông tin mà chỉ giữ bậc nút theo mã loại chưa bảo toàn được ở bước suy luận. Cả hai đồ thị gốc chứa cặp test, vì vậy kết quả còn gồm tác động của thông tin cặp test đã đi vào đồ thị. Phép kiểm này chưa định lượng đóng góp của HGT khi huấn luyện lại hoặc khả năng dự đoán trên cặp mới. Riêng v3.2, macro-recall gốc vẫn thấp hơn mức 0,9421 công bố tới 0,50994. Hướng kiểm kế tiếp là tách cấu hình bốn và tám head trên cùng fold, giữ các thành phần còn lại cố định và ghi cả kích thước ẩn thực tế do release tự căn theo số head. [Mã kiểm](../paper_repro/check_hgt_neighbors.py) · [Kết quả từng fold v2.0](../paper_repro/evidence/type-graph/v20-degree-swaps.json) · [Kết quả từng fold v3.2](../paper_repro/evidence/type-graph/v32-degree-swaps.json)

### Bảng 3 · Bốn head HGT trong mô tả kiến trúc

**Đối chiếu v2.0 trước khi chạy.** Hai log `def1` và `head4` đã ghi đủ năm fold × 650 epoch từ mã phát hành. Cả hai đều in kích thước ẩn [256, 256]. Trung bình Top-1 P/R/F1 từ log lần lượt là 0,51194/0,60290/0,55334 ở tám head và 0,51866/0,61171/0,56112 ở bốn head. F1 tăng ở hai fold, giảm ở ba fold. Chênh trung bình +0,00779 và F1 bốn head còn cách ô 0,5970 của Bảng 3 khoảng 0,03588. Đây là hai lượt lịch sử cùng môi trường của bộ log đó. [Log tám head](../faithful_repro/round1_upstream/logs/def1.log) · [Log bốn head](../faithful_repro/round1_upstream/logs/head4.log)

**Phép kiểm v3.2.** Chọn trước fold 1 và 2 của K*, seed 1234, cùng bộ dữ liệu chuẩn. Mỗi fold bắt đầu từ trạng thái ngẫu nhiên ngay trước khi dựng mô hình tám head đối chứng. Tạo thử mô hình tám head rồi so khớp toàn bộ tensor khởi tạo và trạng thái PyTorch với bản lưu, khôi phục trạng thái trước dựng mô hình rồi tạo bản bốn head theo đúng constructor. Kiểm hash tất cả đầu vào fold, huấn luyện đủ 650 bước AdamW và chấm cùng bộ ID ở bước cuối. Hai nhánh có hai tầng HGTConv thật, cùng 256 kênh mỗi tầng. Chuyển 8 → 4 head làm bề rộng mỗi head tăng 32 → 64 và thay đổi số tham số lẫn chuỗi số ngẫu nhiên tiêu thụ khi khởi tạo. Vì vậy hiệu đo được bao gồm các hệ quả này của lựa chọn kiến trúc. Fold 2 dùng trạng thái ngẫu nhiên tại ranh giới fold từ nhánh tám head để ghép cặp.

Đếm tham số trên mô hình v3.2 cho **2.347.461 ở tám head và 2.478.501 ở bốn head**. Trong mỗi tầng, các tensor trọng số `k_rel` và `v_rel` đổi kích thước từ [32, 32, 32] thành [16, 64, 64], còn hệ số quan hệ `p_rel` có bốn thay vì tám phần tử mỗi loại cạnh. Hai tầng cộng lại tăng 131.040 tham số.

Chấm Top-1 trên năm kênh loại bằng cùng hàm của bản port, lấy trung bình recall trên các lớp hiện diện trong từng fold. Với R₁, R₂ thực đo, cận trên cho trung bình đều năm fold của thiết kế ghép cặp này là (R₁ + R₂ + 3)/5. So với 0,84205, đầu dưới thuận lợi khi áp dụng dung sai tuyệt đối 0,1 và tính cả biên làm tròn của 0,9421. Quy tắc này cho phép dừng phép thử giả thuyết về recall nếu ba fold hoàn hảo cũng chưa đủ. [Mã phép kiểm](../paper_repro/check_v32_hgt_heads.py)

| Fold HMDD v3.2 | Số head | P | Macro-recall | F1 |
|---|---:|---:|---:|---:|
| 1 | 8 | 0,32845 | 0,47487 | 0,38832 |
| 1 | 4 | 0,32718 | 0,42939 | 0,37138 |
| 2 | 8 | 0,21897 | 0,39413 | 0,28153 |
| 2 | 4 | 0,21770 | 0,39269 | 0,28011 |

Trên 3.142 ID dương riêng biệt, đổi số head làm 350/1.571 và 464/1.571 ID đổi loại dự đoán. Mỗi fold mất ròng hai lần trúng. Macro-recall giảm 0,04548 ở fold 1 và 0,00144 ở fold 2 vì các lần trúng chuyển giữa các loại có support khác nhau. Chẳng hạn ở fold 1, lớp tissue tăng từ 224 lên 252 lần trúng trên 685 cặp, trong khi lớp epigenetics giảm từ 23 xuống 19 trên 29 cặp. Đã đối chiếu lại ID và nhãn với kho Git của K*, kiểm SHA-256 từng mảng và tính lại ma trận nhầm lẫn, macro-recall cùng F1 từ điểm thô.

**Quyết định.** Recall bốn head trung bình hai fold là **0,41104**. Ngay cả khi cả ba fold còn lại đạt 1, trung bình năm fold tối đa **0,76442**, thấp hơn biên 0,84205 tới **0,07763**. Dừng phép thử số head trên cấu hình K* ghép cặp này. Cận dùng đúng hai fold, trạng thái khởi tạo và scorer nêu trên. Giao thức tác giả và kết quả nếu huấn luyện liên tiếp năm fold bốn head với chuỗi ngẫu nhiên riêng vẫn chưa xác định. [Số liệu fold 1](../paper_repro/evidence/type-graph/fold1-four-heads.json) · [Điểm theo ID fold 1](../paper_repro/evidence/type-graph/fold1-four-heads.npz) · [Số liệu fold 2](../paper_repro/evidence/type-graph/fold2-four-heads.json) · [Điểm theo ID fold 2](../paper_repro/evidence/type-graph/fold2-four-heads.npz)

### Bảng 3 v3.2 · Thay riêng AdamW bằng Adam trên K*

Trang 13 của bản xuất bản mô tả Adam, điều chỉnh learning rate và dừng sớm. Phép kiểm này cô lập riêng lựa chọn optimizer trên K* tám head, seed 1234, cùng khởi tạo, fold, luồng ngẫu nhiên đầu huấn luyện và scorer năm loại. Giữ nguyên learning rate 0,0001, weight decay 0,00001, hệ số β (0,9 và 0,999), ε = 10⁻⁸, hạng L2 trong loss, ngưỡng cắt gradient 1,0 và lịch 650 bước cố định của đường chạy K*. Việc giữ các giá trị này là lựa chọn để so ghép cặp. Chưa có hiện vật cho biết tác giả đã dùng tổ hợp nào để tạo Bảng 3. [Bản xuất bản](https://doi.org/10.1186/s12859-026-06436-w)

**Kiểm tại bước đầu.** Dùng một lượt lan truyền ngược và cùng gradient sau cắt cho cả hai optimizer. Với Adam, weight decay được cộng vào gradient trước khi tính các moment. Với AdamW, weight decay tác động trực tiếp lên trọng số. Đối chiếu toàn bộ trọng số sau cập nhật với công thức bước đầu có hiệu chỉnh độ lệch cho cả hai nhánh. Một lần chạy AdamW trực tiếp bằng trainer gốc cũng khớp SHA-256 toàn bộ trọng số và điểm loại lẫn điểm tồn tại trên các ID dương với nhánh AdamW của phép kiểm ở cả hai fold. Khi thử ban đầu, thao tác sao chép mô hình đã tiêu thụ trạng thái ngẫu nhiên của PyTorch. Các số dưới đây dùng lượt đã cô lập thao tác sao chép và vượt kiểm tra với trainer gốc. [Mã kiểm](../paper_repro/check_v32_optimizer.py)

| Bước 1 | Fold 1 | Fold 2 |
|---|---:|---:|
| Phần tử trọng số khác nhau trên 2.347.461 phần tử | 1.006.173 | 1.004.748 |
| Chuẩn L2 của chênh hai cập nhật / chuẩn L2 cập nhật AdamW | 17,42% | 17,35% |
| Sai khác tuyệt đối lớn nhất ở xác suất loại trên cặp test dương | 0,00000831 | 0,00000893 |
| Số cặp đổi Top-1 trên 1.571 ID | 1 | 0 |

**Quyết định trước khi có điểm cuối.** Mức chênh của cập nhật đủ lớn để đo trực tiếp ở bước 650 trên hai fold. Khóa so sánh Adam với checkpoint cuối AdamW trên cùng ID, kiểm bằng hash rằng lượt dài đi qua đúng trọng số Adam ở bước 1. Với macro-recall thực đo R₁, R₂ của Adam, cận trên năm fold ghép cặp là (R₁ + R₂ + 3)/5. Dừng kiểm giả thuyết nếu cận này thấp hơn 0,84205, biên dưới thuận lợi cho recall công bố 0,9421 với dung sai 0,1. [Bước 1 ở fold 1](../paper_repro/evidence/v32-optimizer/fold1-step1.json) · [Bước 1 ở fold 2](../paper_repro/evidence/v32-optimizer/fold2-step1.json)

| Fold | Optimizer ở bước 650 | P | Macro-recall | F1 |
|---|---|---:|---:|---:|
| 1 | AdamW | 0,32845 | 0,47487 | 0,38832 |
| 1 | Adam | 0,33291 | 0,47027 | 0,38984 |
| 2 | AdamW | 0,21897 | 0,39413 | 0,28153 |
| 2 | Adam | 0,20178 | 0,39130 | 0,26626 |

Đã xác minh đủ 650 bước mỗi fold, ID và nhãn test dương/âm khớp kho K*, hai tập test dương không trùng nhau và không giao với tập fit của chính fold. Tính lại từ điểm thô cho đúng ma trận nhầm lẫn, P, macro-recall và F1 của cả hai optimizer. Fold 1 đổi 143 dự đoán Top-1, gồm 37 cặp từ sai thành đúng và 30 cặp từ đúng thành sai. Fold 2 đổi 178 dự đoán, tương ứng 33 và 60 cặp. Hai lượt chạy song song đầu tiên gặp lỗi thư viện PyTorch trên Windows. Kết quả cuối lấy từ hai lượt chạy lần lượt hoàn tất và qua kiểm hash bước đầu. [Fold 1](../paper_repro/evidence/v32-optimizer/fold1-step650.json) · [Điểm theo ID fold 1](../paper_repro/evidence/v32-optimizer/fold1-adam.npz) · [Fold 2](../paper_repro/evidence/v32-optimizer/fold2-step650.json) · [Điểm theo ID fold 2](../paper_repro/evidence/v32-optimizer/fold2-adam.npz)

**Quyết định sau hai fold.** Macro-recall của Adam trung bình **0,43079**, so với **0,43450** của AdamW. Ngay cả khi ba fold còn lại đều đạt 1, trung bình năm fold của thiết kế Adam ghép cặp này chỉ có thể đạt **0,77231**, thấp hơn biên chấp nhận **0,06974**. Dừng thử riêng optimizer trên K* tám head. Cận áp dụng cho hai trạng thái khởi tạo đã ghép với K* ở seed 1234, với dữ liệu và giao thức chấm đã nêu.

**Liên hệ với lịch validation đã chạy.** Lấy chuỗi F1 validation của AdamW ở epoch 10, 20, …, 110 trên hai fold, gọi `ReduceLROnPlateau` của PyTorch 2.5.1 với mode min, factor 0,8, patience 50 và chỉ số 1 − F1. Mỗi fold có 11 lần gọi, dừng với 10 lượt không cải thiện, learning rate luôn bằng 0,0001. Với đúng nhịp chấm và điều kiện dừng này, nối bộ điều chỉnh vào validation sẽ giữ nguyên learning rate đến lúc dừng. Bài báo chưa cho biết nhịp gọi thực tế. [Lịch validation fold 1](../paper_repro/evidence/v32-epoch-selection/fold1.json) · [Fold 2](../paper_repro/evidence/v32-epoch-selection/fold2.json)

### Bảng 3 v3.2 · Tác động đồng thời của số head HGT và optimizer

Bài báo ghi bốn head HGT mỗi tầng ở trang 12 và Adam ở trang 13. Hai phép kiểm riêng từng yếu tố còn bỏ ngỏ khả năng Adam có tác động khác khi dùng bốn head. Chạy ô còn thiếu, 4 head + Adam, trên K* fold 1 và 2, 650 bước mỗi fold, cùng 256 kênh mỗi tầng. So hash trạng thái khởi tạo, trạng thái ngẫu nhiên của PyTorch và các tensor đầu vào với lượt 4 head + AdamW trước khi huấn luyện. Giữ learning rate, weight decay, scorer, epoch cuối, dữ liệu và giao thức ghép fold như hai phép kiểm trước. Ba ô còn lại dùng điểm đã lưu. [Mã chạy](../paper_repro/check_v32_hgt_heads.py)

Trước khi có điểm mới, chọn macro-recall làm chỉ số chính. Trong mỗi fold, tính tương tác bằng mức thay đổi recall khi đổi AdamW sang Adam ở bốn head trừ đi mức thay đổi tương ứng ở tám head. Mô tả riêng hai fold vì chúng dùng cùng một seed huấn luyện. Với ô kết hợp, tính cận trên theo quy tắc (R₁ + R₂ + 3)/5 và so với biên 0,84205.

Để kiểm mức độ bù lỗi, một phép tính bổ sung cho phép biết nhãn thật và chọn một trong bốn dự đoán Top-1 trên từng ID. Trong mỗi loại, đếm số ID ít nhất một cấu hình đoán đúng và chia cho support của loại đó. Trung bình năm tỷ lệ là macro-recall cao nhất có thể đạt nếu chỉ được chọn giữa bốn nhãn Top-1 đã xuất cho từng ID. Phép tính này giới hạn đúng họ lựa chọn đã nêu. Phối hợp xác suất hoặc huấn luyện lại có thể sinh ra nhãn Top-1 khác. [Mã chấm bốn cấu hình](../paper_repro/score_v32_head_optimizer.py)

| Cấu hình | Macro-recall fold 1 | Macro-recall fold 2 | Trung bình hai fold |
|---|---:|---:|---:|
| 8 head + AdamW | 0,47487 | 0,39413 | 0,43450 |
| 4 head + AdamW | 0,42939 | 0,39269 | 0,41104 |
| 8 head + Adam | 0,47027 | 0,39130 | 0,43079 |
| 4 head + Adam | 0,41835 | 0,38953 | 0,40394 |

Đã kiểm đủ 650 bước ở mỗi ô, ID/nhãn và hash mảng điểm so với bản lưu của từng lượt. Tương tác trên thang macro-recall là −0,00644 ở fold 1 và −0,00033 ở fold 2. Tại cả hai fold đã đo, dùng Adam cùng bốn head vẫn cho recall thấp hơn cả ba cấu hình đối chứng. Cận trên năm fold cho chính cấu hình kết hợp là **0,76158**, còn thiếu 0,08047 so với 0,84205. [Điểm thô fold 1](../paper_repro/evidence/v32-optimizer/fold1-adam-four-heads.npz) · [Điểm thô fold 2](../paper_repro/evidence/v32-optimizer/fold2-adam-four-heads.npz)

**Cận khi được chọn cấu hình theo từng cặp.** Cấu hình mới đoán trúng 16 ID ở fold 1 và 10 ở fold 2 mà cả ba cấu hình cũ đều trượt. Cả bốn cùng trượt 942 và 1.091 ID, tổng cộng **2.033/3.142**. Ở lớp target, chỉ 29/452 và 27/450 ID được ít nhất một cấu hình đoán đúng. Macro-recall tốt nhất nếu biết nhãn thật để chọn là 0,53752 và 0,47602. Cho ba fold còn lại recall bằng 1, trung bình năm fold tối đa **0,80271**, thấp hơn biên chấp nhận 0,03934. Đã đếm lại theo từng ID bằng cách đọc riêng bốn mảng xác suất, lấy argmax và tính hai cận bằng phân số. [TP, support và số liệu từng cấu hình](../paper_repro/evidence/v32-optimizer/head-optimizer-summary.json)

**Quyết định.** Khép phép kiểm số head × optimizer cho mục tiêu recall Bảng 3 trên bản port K* năm loại, seed 1234 và thiết kế ghép cặp này. Chạy thêm ba fold không thể đảo ngược kết luận về dung sai với hai fold đã cố định. Giao thức tạo số 0,9421 của tác giả vẫn chưa xác định.

### K* v3.2 · Khoảng cách điểm của loại target và so sánh giữa các cặp cùng bệnh

**Thứ hạng tốt nhất trên cùng một ID.** Lấy 902 cặp test có nhãn scalar target ở fold 1 và 2. Với từng cặp, xét hạng của target trong năm kênh loại, rồi lấy hạng tốt nhất qua bốn cấu hình số head × optimizer. Số cặp từ hạng 1 đến 5 lần lượt là **56, 250, 434, 156 và 6**. Ngay cả khi được biết nhãn thật để chọn cấu hình, 596 cặp vẫn chỉ đạt hạng 3–5. Khi chỉ giữ 786 cặp có duy nhất nhãn target trong tensor SPLD, các số tương ứng là 49, 226, 373, 132 và 6. Không có hòa điểm với target trên các ID đang xét.

Trên 846 cặp mà cả bốn cấu hình cùng đoán sai, lấy khoảng cách nhỏ nhất giữa xác suất loại thắng và xác suất target qua bốn cấu hình, riêng cho từng ID. Chỉ **1/846** có khoảng cách không quá 0,01 và **17/846** không quá 0,05. Trung vị của khoảng cách nhỏ nhất là 0,44667 ở fold 1 và 0,45545 ở fold 2. Các số mô tả đầu ra softmax đã lưu. Chúng cho biết mức chênh khi chọn Top-1, chưa cho biết nguyên nhân sinh ra mức chênh.

**Điểm target có xếp đúng khi giữ cùng bệnh?** Chỉ giữ cặp test có đúng một loại được ghi nhận trong tensor SPLD. So mỗi cặp target với các cặp đối chứng mang một loại khác trong cùng fold. Chỉ đưa cặp target vào phân tích nếu có cả đối chứng cùng miRNA lẫn đối chứng cùng bệnh. Trên cùng tập ID target đủ điều kiện, tính tỷ lệ điểm target thắng (hòa tính ½) theo ba cách chọn đối chứng. Tính trung bình đều theo ID target trong từng fold, rồi trung bình đều các fold. Mốc 0,5 biểu thị hai phía có xác suất thắng bằng nhau. Các cặp đối chứng có thể được dùng nhiều lần.

| Fold K* 8 head + AdamW | Target đơn nhãn đủ đối chứng / tổng | Tất cả đối chứng | Cùng miRNA | Cùng bệnh | Tất cả bệnh, giữ tỷ lệ loại đối chứng của bệnh đang xét |
|---|---:|---:|---:|---:|---:|
| 1 | 289/389 | 0,56663 | 0,50317 | 0,47764 | 0,57134 |
| 2 | 318/397 | 0,55171 | 0,61016 | 0,50099 | 0,55681 |
| 3 | 298/419 | 0,58131 | 0,56333 | 0,57072 | 0,58448 |
| 4 | 315/449 | 0,57198 | 0,59107 | 0,52984 | 0,57759 |
| 5 | 287/403 | 0,56162 | 0,57525 | 0,54216 | 0,56846 |
| Trung bình đều năm fold | 1.507/2.057 cộng dồn | **0,56665** | **0,56860** | **0,52427** | **0,57174** |

Ở hai fold đầu, cả bốn cấu hình đều cho xác suất thắng thấp hơn khi cố định bệnh so với dùng tất cả đối chứng. Sau đó khóa câu hỏi về chiều thay đổi và kiểm trên fold 3–5 của K* gốc bằng điểm đã lưu. Cả ba đều giảm, nhưng trung bình chỉ từ 0,57164 xuống 0,54757, và từng fold vẫn trên 0,5. Khi thay tập đối chứng cùng bệnh bằng đối chứng từ tất cả bệnh, nhưng giữ nguyên tỷ lệ từng loại đối chứng riêng cho mỗi ID target, xác suất thắng cao hơn so cùng bệnh ở cả năm fold. Sự khác biệt mô tả này vẫn còn sau khi kiểm soát thành phần loại đối chứng. Chưa thể quy nguyên nhân cho đặc trưng bệnh, nhánh HGT hay cách thu thập dữ liệu. Phép đo chỉ gồm các cặp có liên kết đã biết và đủ đối chứng, với mã loại test còn trong đồ thị K*.

Kết luận cho Bảng 3 vẫn là tái hiện một phần. Khoảng cách điểm và thứ hạng cho thấy việc xử lý các cặp gần hòa có phạm vi rất hẹp đối với lỗi target. Xác suất thắng khi so hai cặp ở trên là chỉ số chẩn đoán riêng, không thay cho macro-recall Top-1 công bố. Đã kiểm thứ tự kênh theo tensor SPLD, ID, hash mảng điểm, các số hạng cũ của K* và tính lại các tỷ lệ thắng bằng cách sắp điểm đối chứng rồi đếm thắng/hòa. [Mã kiểm](../paper_repro/check_v32_target_neighbors.py) · [Số liệu theo fold và cấu hình](../paper_repro/evidence/v32-optimizer/target-neighbors.json)

### K* v3.2 · Tách phần riêng của từng nút và phần tương tác trong bộ dự đoán loại

**Phép đo.** Trên năm checkpoint K* tám head + AdamW ở bước 650, lấy hai vector 128 chiều ngay sau phép chiếu cuối của miRNA và bệnh. Với loại c, logit trước softmax là tổng theo chiều của tích giữa vector miRNA, vector bệnh và vector quan hệ của c, chia cho nhiệt độ đã học. Đã chấm lại đúng toàn bộ ID, nhãn và điểm gốc của cả tập test dương và tập chưa ghi nhận. Dựng lại năm xác suất loại từ hai vector thu được khớp từng phần tử trên 7.855 ID dương.

Với mỗi vector nút, viết nó thành vector trung bình cộng độ lệch khỏi trung bình. Khai triển tích ở trên cho bốn số hạng: hằng số, hiệu ứng riêng của miRNA, hiệu ứng riêng của bệnh và tích giữa hai độ lệch. Đối chứng cộng giữ ba số hạng đầu rồi áp dụng cùng softmax năm loại. Mỗi checkpoint có hai cách tính trung bình: trọng số đều trên 411 miRNA và 271 bệnh, hoặc trọng số mỗi nút theo số lần xuất hiện trong 6.284 cặp dương fit của fold. Đã kiểm đẳng thức khôi phục logit và đối chiếu logit cộng bằng trung bình theo hàng và cột của ma trận logit đầy đủ cho từng loại. Đây là phép tách ở bộ dự đoán cuối. Mỗi vector nút đã chứa thông tin từ đồ thị sau huấn luyện.

| Thành phần dùng để chấm | Xác suất xếp đúng target trong cùng bệnh | Macro-recall Top-1 năm loại | Số cặp target đoán đúng / 2.339 |
|---|---:|---:|---:|
| Hằng số + hiệu ứng miRNA, trọng số nút đều | 0,51168 | 0,25927 | 15 |
| Hằng số + hiệu ứng bệnh, trọng số nút đều | 0,50000 | 0,35806 | 0 |
| Cộng cả hai hiệu ứng nút, trọng số nút đều | 0,52251 | 0,39138 | 8 |
| Cộng cả hai hiệu ứng nút, trọng số theo tần suất fit | 0,52561 | 0,40462 | 21 |
| Mô hình đầy đủ, gồm tương tác | **0,52427** | **0,43216** | **87** |

Hai cột tỷ lệ dùng trung bình đều năm fold. Cột xếp đúng dùng 1.507 cặp target đơn nhãn đủ đối chứng như phép kiểm trước, tổng cộng 9.460 so sánh cùng bệnh. Cột số trúng tính trên toàn bộ cặp test có nhãn scalar target. Khi chỉ giữ hiệu ứng bệnh, mọi cặp cùng bệnh có cùng điểm nên mỗi so sánh nhận ½.

**Tác động lên Top-1.** Với trọng số nút đều, khôi phục tương tác làm 80 cặp target từ sai thành đúng và 1 cặp từ đúng thành sai. Với trọng số theo tần suất fit, các số tương ứng là 69 và 3. Macro-recall đủ năm loại tăng trên từng fold ở cả hai cách tính trung bình.

**Tác động lên xếp hạng trong cùng bệnh.** Với trọng số nút đều, giá trị trung bình của phần thắng thêm là 0,09028, phần thắng bị mất là 0,08852, hiệu ròng +0,00176. Với trọng số theo tần suất fit, hai phần là 0,07479 và 0,07613, hiệu ròng −0,00134. Mỗi cặp target có trọng số bằng nhau trong fold, điểm hòa tính ½. Tương tác đủ sức đảo nhiều so sánh theo cả hai chiều và giúp một số cặp vượt lên hạng nhất giữa năm loại. Mức tăng ròng về khả năng phân biệt target giữa hai cặp cùng bệnh đổi dấu theo cách chọn mốc trung bình. Chưa thể quy nguyên nhân của recall thấp cho HGT, cho dữ liệu đầu vào hoặc cho toàn bộ quá trình huấn luyện từ phép tách này. [Mã kiểm](../paper_repro/check_v32_decoder_terms.py) · [Số liệu từng fold và từng lớp](../paper_repro/evidence/v32-optimizer/decoder-terms.json)

### K* v3.2 · Đổi hàng xóm liên kết riêng ở từng tầng HGT

Trên năm checkpoint cuối của K* tám head + AdamW, dùng lại ba đồ thị thay thế với seed 1234/1235/1236. Mỗi miRNA và mỗi bệnh giữ nguyên số cạnh liên kết theo từng loại scalar. Các cạnh tương đồng, đặc trưng đầu vào, trọng số và nhãn chấm giữ nguyên. Tầng 1 và tầng 2 lần lượt nhận cạnh gốc hoặc cạnh thay thế. Khi chỉ đổi ở một tầng, đã dựng lại theo hai chiều: bắt đầu với đồ thị gốc và thay tầng đang xét, rồi bắt đầu với đồ thị đã đổi và khôi phục tầng kia. Điểm dương lẫn điểm âm khớp từng phần tử. Khi đổi cả hai tầng, cả 15 bộ điểm dương/âm khớp hash của phép kiểm đồ thị trước. [Mã kiểm](../paper_repro/check_v32_hgt_layer_swaps.py)

| Vị trí nhận cạnh thay thế | Số cặp đổi Top-1 / 7.855 | Macro-recall năm loại | Số cặp target đoán đúng / 2.339 | Xác suất xếp đúng target trong cùng bệnh |
|---|---:|---:|---:|---:|
| Đồ thị gốc | 0 | 0,43216 | 87 | 0,52427 |
| Chỉ tầng 1 | 1.007–1.082 | 0,41656 | 73–83 | 0,52856 |
| Chỉ tầng 2 | 1.819–1.898 | 0,40739 | 82–84 | 0,51920 |
| Cả hai tầng | 2.082–2.189 | 0,39368 | 72–75 | 0,51936 |
| Chỉ tầng 2, chiều miRNA → bệnh | 839–914 | 0,42132 | 89–96 | 0,52288 |
| Chỉ tầng 2, chiều bệnh → miRNA | 1.404–1.445 | 0,41993 | 79–83 | 0,52247 |

Hai cột đếm là min–max của tổng theo năm fold ở mỗi seed hoán đổi. Hai tỷ lệ là trung bình đều của năm fold và ba seed hoán đổi trên cùng các trọng số đã huấn luyện. Chỉ số trong cùng bệnh dùng 1.507 ID target đơn nhãn đủ đối chứng và 9.460 so sánh. Đã tính lại độc lập cả macro-recall và số thắng/hòa từ Top-1 và điểm target đã lưu cho 80 trường hợp, gồm năm mốc gốc và 75 lượt thay cạnh.

**Tầng nhạy nhất phụ thuộc vào chỉ số.** Đổi riêng tầng 2 làm nhiều cặp đổi Top-1 hơn đổi riêng tầng 1 trong 15/15 phép so cùng fold và seed. Macro-recall cũng thấp hơn tầng 1 ở 10/15 phép so. Với tầng 2, lớp genetics giảm recall 0,07187, đóng góp 0,01437 vào mức giảm macro-recall 0,02478. Lớp target chỉ giảm recall 0,00184. Chỉ số xếp target trong cùng bệnh của tầng 2 tăng ở hai fold và giảm ở ba fold sau khi lấy trung bình ba lượt đổi trong từng fold.

**Tách hai chiều ở tầng 2.** Phép kiểm bổ sung chỉ đổi cạnh đi vào một loại nút ở tầng cuối. Đã xác minh vector của đầu kia tại bộ dự đoán giữ nguyên từng phần tử. Ghép hai vector đã thay độc lập tái tạo chính xác toàn bộ điểm dương của nhánh đổi hai chiều. Đổi thông tin bệnh → miRNA làm recall lớp genetics giảm 0,05884, còn chiều miRNA → bệnh giảm 0,01896. Toàn bộ năm loại cho chênh macro-recall giữa hai chiều nhỏ và đổi dấu theo fold. Với target, cả hai chiều riêng cho xác suất xếp trong cùng bệnh gần 0,523. Phép can thiệp cho biết các dự đoán ở bước suy luận nhạy ra sao với danh tính hàng xóm. Đồ thị gốc chứa ID test, và phép thử dùng một seed huấn luyện. Các số này chưa xác định nguyên nhân của recall target thấp hoặc giao thức Bảng 3 của tác giả. [Kết quả theo lớp, fold và seed](../paper_repro/evidence/type-graph/v32-layer-swaps.json) · [Top-1 và điểm target theo ID](../paper_repro/evidence/type-graph/v32-layer-swaps.npz)

### Bảng 3 v3.2 · Chia cặp ngẫu nhiên có đủ để đạt dung sai recall khi giữ mọi nhãn thật?

Trang 14 mô tả chọn một loại có điểm cao nhất cho mỗi cặp. Đoạn CV theo cặp ghi bốn loại, trong khi Bảng 1–2 ghi năm loại cho v3.2. Mẫu số recall khi một cặp có nhiều nhãn và cách lấy trung bình qua lớp chưa được nêu rõ. Ở đây chỉ xét tensor SPLD v3.2 gồm 8.735 cặp có 11.748 nhãn thật, cả năm loại, chia đều ngẫu nhiên thành năm fold (1.747 cặp/fold), mỗi cặp dự đoán một loại, và macro-recall là trung bình đều theo lớp rồi theo fold. [Bản xuất bản, trang 13–16](https://doi.org/10.1186/s12859-026-06436-w)

**Cận hữu hạn trên xác suất đạt dung sai.** Cho phép người dự đoán biết mọi nhãn thật, biết cả số mẫu từng loại trong fold và chỉ cần tối đa hóa recall. Xác suất trên phép chia fold để đạt ít nhất **0,84205** vẫn **dưới 7,207 × 10⁻¹⁰**. Đây là biên dưới thuận lợi của dung sai 0,1 quanh số làm tròn 0,9421. Kết quả tính bằng số đếm tổ hợp. Nó bổ sung cho 10.000 phân hoạch mô phỏng trước đây và không đòi các fold độc lập. Cận không cho biết xác suất tác giả sử dụng giao thức này. Phân hoạch chủ động gom cặp đa nhãn theo nhãn vẫn có thể vượt ngưỡng, như ví dụ ở đầu báo cáo.

**Vì sao có cận.** Trong một fold có đủ năm loại, muốn tối đa hóa macro-recall chỉ cần chọn nhãn thật có support nhỏ nhất của từng cặp. Xét biến cố sau: trong mỗi fold, số cặp của 10 nhóm đã định nằm trong các khoảng có hai xác suất đuôi không quá 10⁻¹¹ mỗi phía. Năm nhóm đầu đếm support epigenetics, genetics, circulation, tissue và target. Các khoảng lần lượt là [33,137], [150,319], [351,571], [656,905] và [675,925]. Do đó thứ tự support của ba loại đầu và vị trí của chúng trước hai loại cuối đã cố định. Riêng thứ tự tissue và target có thể đảo.

Ngoài các cặp chỉ mang đúng hai nhãn tissue và target, ta biết trước nhãn nào tối đa hóa recall. Tổng số nhãn buộc bỏ lỡ ở genetics, circulation, tissue, target lần lượt là 76, 336, 901, 1.094. Có thêm 606 cặp chỉ mang hai nhãn cuối, mỗi cặp buộc bỏ lỡ một trong hai. Tổng là 3.013. Năm số đếm theo fold tương ứng tạo thành năm nhóm còn lại trong phép kiểm xác suất.

Với một nhóm bỏ lỡ có tổng M, gọi mᶠ là số trong fold f và sᶠ là support của loại bị bỏ lỡ (lấy support lớn hơn của tissue và target cho nhóm 606 cặp). Mức mất macro-recall do nhóm này là tổng mᶠ/sᶠ chia 25. Bất đẳng thức Cauchy cho tổng mᶠ/sᶠ ≥ M² / tổng(mᶠsᶠ). Để chặn trên mẫu số, mỗi vector số đếm có năm phần tử, biết tổng và bị chặn trong một khoảng. Tại đỉnh của miền này, nhiều nhất một phần tử nằm giữa hai biên. Với nhóm một loại, xếp hai vector đỉnh cùng chiều cho tích vô hướng lớn nhất. Với nhóm hai loại, lấy cực đại theo từng fold của hai support rồi duyệt các hoán vị đỉnh. Hàm mục tiêu lồi theo từng vector support khi giữ các vector khác, nên phép duyệt bao phủ một cực đại. Đã kiểm riêng cực đại này bằng cách duyệt 32 cách chọn loại cung cấp mẫu số ở năm fold.

Gộp năm mức mất cho cận recall **0,84183544** bên trong các khoảng, thấp hơn 0,84205. Muốn đạt dung sai, phải có ít nhất một số đếm nằm ngoài khoảng. Với mỗi nhóm và mỗi fold, số đếm có phân phối siêu bội chính xác. Đếm đuôi bằng tổ hợp số nguyên, cộng các xác suất hai phía cho 10 nhóm × 5 fold cho cận 7,2060928 × 10⁻¹⁰ (làm tròn). Đã tính lại cả 20 đuôi biên bằng cách đếm trực tiếp mọi giá trị có thể của số mẫu mỗi nhóm. [Mã và các bước kiểm](../paper_repro/bound_v32_random_pair_recall.py) · [Khoảng số đếm, phân số cận và xác suất](../paper_repro/evidence/table3-v32/split-review/random-recall-certificate.json)

**Kiểm riêng hai ô P và R cho bất kỳ cách chia đều nào.** Nếu P là tỷ lệ cặp đoán trúng một nhãn thật, P làm tròn thành 0,7915 buộc đúng 6.914/8.735 cặp theo số nguyên. Khi đó ít nhất 4.834 trong 11.748 nhãn không được thu hồi. Support mỗi loại trong một fold tối đa là 1.747 nên R không vượt **1 − 4.834/(25 × 1.747) = 0,88931883**. Cận này loại khớp chính xác *đồng thời* hai ô dưới cách tính trên, kể cả với phân hoạch do người nghiên cứu chọn.

**Quyết định.** Dừng tìm seed chia đều ngẫu nhiên cho giả thuyết năm loại giữ đủ nhãn. Với cách chỉ giữ một nhãn thật trên mỗi cặp, một dự đoán đúng có thể thu hồi toàn bộ nhãn chấm của cặp. Vì vậy cả hai cận trên không áp dụng cho cách chấm scalar. Chưa có bằng chứng xác định tác giả dùng cách nào.

### Bảng 3 v3.2 · Đổi đồng thời nhãn scalar, thứ tự kênh và lựa chọn điểm K*/T*

Khi giữ đúng một nhãn thật cho mỗi cặp, đã có ví dụ toán học tạo được cả ba số Bảng 3 với dự đoán giả định trên một phân hoạch dựng riêng. Câu hỏi ở đây là liệu **điểm đã huấn luyện thật** có đạt dung sai nếu nới đồng thời quy tắc chọn dự đoán và nhãn dùng để chấm. Dùng hai kho CPU K*/T* seed 1234, năm fold cùng ID, kiểm hash cả mười tệp và tensor nhãn SPLD. Chấm P bằng tỷ lệ cặp đoán đúng, R bằng trung bình recall năm loại, F1 bằng điều hòa P/R trong từng fold, rồi trung bình đều qua fold. Dùng công thức của scorer phát hành được áp cho năm loại trong bản port.

Với mỗi cặp, cho chọn tùy ý trọng số w từ 0 đến 1, rồi lấy argmax của năm xác suất loại trong (1−w)K* + wT*. Loại kênh tồn tại và cho chọn mọi kết quả đồng hạng. Trong mỗi fold, cho chọn một trong 120 hoán vị để gán chung năm kênh của hai kho điểm cho năm loại. Trên mỗi cặp test, cho chọn **bất kỳ nhãn thật** của cặp để làm nhãn scalar, kể cả sau khi thấy dự đoán. Các quyền chọn này chỉ nhằm tìm giới hạn thuận lợi nhất. Mỗi chỉ số còn được phép dùng hoán vị thuận lợi riêng khi tính cận.

| Bộ cặp | P tối đa trong phép kiểm | Cận trên macro-R | Cận trên F1 |
|---|---:|---:|---:|
| 7.855 cặp có điểm | 4.230/7.855 ≈ 0,53851 | 0,59362 | 0,52897 |
| 8.735 cặp, tặng đủ 880 dự đoán còn thiếu đều đúng | 5.110/8.735 ≈ 0,58500 | 0,68613 | 0,63152 |
| Biên dưới dung sai 0,1 quanh số in, kể cả biên làm tròn | 0,69145 | 0,84205 | 0,75995 |

Các cận R và F1 trong bảng làm tròn lên. Trên 7.855 ID gốc, số cặp có thể đoán trúng nhiều nhất lần lượt là 886, 852, 834, 822 và 836 trên 1.571 cặp/fold. Nếu giữ tên kênh gốc, tổng chỉ đạt 3.250. Có 84 ID xuất hiện thêm một ứng viên Top-1 ở giữa đoạn phối điểm so với hai đầu đoạn. Khi mở rộng đủ cặp, giữ nguyên fold và điểm của các ID cũ, tặng 176 TP mỗi fold và cho tự chọn loại của từng TP bổ sung. Mức P ở hàng thứ hai là cực đại của giả thiết thuận lợi đó.

**Cách kiểm.** Trên từng cặp, hiệu điểm giữa hai loại là hàm tuyến tính của w. Với mỗi loại, giao bốn bất đẳng thức với [0,1] để biết loại đó có thể đứng đầu hay không. Dùng phân số chính xác từ số thực đã lưu, rồi kiểm độc lập bằng cách xét hai đầu đoạn cùng mọi giao điểm của hai đường điểm. Với từng hoán vị, đếm số cặp có ít nhất một nhãn thật nằm trong tập ứng viên. Để chặn recall của từng loại, cấp TP cho mọi cặp có thể vừa mang nhãn đó vừa đoán trúng nó, kể cả khi cùng cặp được cấp cho nhiều loại. Chỉ bắt buộc FN trên cặp đơn nhãn không thể đoán trúng. Cận vì vậy nới lỏng cả tử số và mẫu số theo hướng thuận lợi. Phân bổ 176 TP bổ sung theo lợi ích cận biên giảm dần của TP/(TP+FN) và lấy điều hòa hai cận trong cùng fold. Một phép kiểm thô hơn cấp cả 176 TP cho **từng** loại cùng lúc vẫn cho macro-R ≤ 0,77826. Đã đối chiếu số trúng tối đa và cận thô theo từng fold bằng phép tính riêng. [Mã kiểm](../paper_repro/check_v32_joint_top1.py) · [Kết quả, phân số và ánh xạ từng fold](../paper_repro/evidence/table3-v32/joint-top1-choices.json)

**Quyết định.** Trên hai kho xác suất và các fold đã xác minh, đổi nhãn scalar khi chấm, hoán vị cùng từ điển kênh và trộn hai vector xác suất theo từng ID vẫn không đạt dung sai của Bảng 3 v3.2. Việc thay nhãn trước huấn luyện, biến đổi phi tuyến riêng từng kênh hoặc dùng tensor điểm của một lần chạy khác nằm ngoài phép kiểm này. Cách chấm thực của tác giả vẫn chưa xác định.


### Bảng 3 v3.2 · Đổi thứ tự gộp nhãn trước huấn luyện K*

Trên 8.735 cặp của bản dựng v3.2, giữ dòng cuối trong CSV triplet cục bộ làm 287 cặp đổi nhãn so với giữ dòng cuối sau khi sắp theo mã loại K*. Cả hai cách đều chọn một trong các nhãn có thật của cặp. Mã SPLD phục hồi đọc riêng năm ma trận và lưu đủ nhãn. Thứ tự dòng của CSV cục bộ chưa xác định được quy tắc tác giả DHGCMDA dùng.

Chọn trước hai fold đầu, seed 1234, 650 bước AdamW mỗi fold. Thay nhãn đích ở hàm loss loại trên 192/6.284 và 205/6.284 cặp fit. Giữ cùng các ID, hash khởi tạo, trạng thái ngẫu nhiên ban đầu, đồ thị và trọng số lớp của đối chứng. Đồ thị K* vẫn chứa mã loại gốc ở cả cặp test. Chấm trên hai tập test rời nhau, mỗi tập 1.571 cặp dương. P là tỷ lệ đoán đúng trên cặp, R lấy trung bình recall qua năm loại, F1 lấy điều hòa của P và R trong từng fold. Các hàng dưới là trung bình đều hai fold.

| Nhãn khi huấn luyện | Nhãn khi chấm | P | R | F1 |
|---|---|---:|---:|---:|
| K* gốc | K* gốc | 0,27371 | 0,43450 | 0,33492 |
| K* gốc | Thứ tự CSV | 0,26162 | 0,43751 | 0,32646 |
| Thứ tự CSV | K* gốc | 0,39529 | 0,42484 | 0,40952 |
| Thứ tự CSV | Thứ tự CSV | 0,40643 | 0,43377 | 0,41965 |

Khi cố định nhãn chấm K*, số dự đoán Top-1 đổi là 658 và 776. Riêng lớp target, số cặp đúng tăng từ 25 lên 137 ở fold 1 và từ 14 lên 89 ở fold 2. Với genetics, số cặp đúng giảm từ 82 xuống 14 và từ 65 xuống 8. Macro-recall giảm 0,03522 ở fold 1 nhưng tăng 0,01588 ở fold 2. Đã dựng nhãn lại trực tiếp từ tensor năm loại và kiểm độc lập cả tám bộ P/R/F1 trên đúng ID test.

**Quyết định theo điều kiện đã khóa.** Với nhãn CSV ở cả huấn luyện và chấm, hai fold đạt R lần lượt 0,45751 và 0,41003. Tặng recall 1 cho cả ba fold còn lại cho cận trung bình năm fold **0,77351**. Chấm bằng nhãn K* gốc cho cận **0,76994** (đều làm tròn lên). Hai cận đều thấp hơn biên 0,84205 của recall Bảng 3 với dung sai 0,1 và sai số làm tròn. Dừng ba fold còn lại của phép thay riêng nhãn loss.

**Kiểm tra mở rộng sau thí nghiệm.** Giữ nguyên dự đoán và tên kênh của hai fold đã huấn luyện lại. Cho chọn bất kỳ nhãn thật nào cho mỗi cặp sau khi biết dự đoán. Với từng loại, cấp TP cho mọi cặp có thể trúng loại đó và chỉ bắt buộc FN trên các cặp đơn nhãn dự đoán sai. Khi đó TP/(TP+FN) chặn trên recall của loại. Tặng ba fold chưa chạy điểm 1 vẫn chỉ cho macro-recall năm fold **≤ 0,80522** (làm tròn lên). Bởi vậy đổi tiếp quy tắc gộp nhãn khi chấm cũng không cứu được cấu hình huấn luyện này. Kết luận giới hạn ở ID, đồ thị, trọng số lớp, tên kênh và cách lấy trung bình đã kiểm. Ảnh hưởng của việc đổi mã loại ngay từ lúc dựng đồ thị vẫn là một câu hỏi riêng. [Thiết kế và lệnh](../paper_repro/evidence/v32-source-order-fit/README.md) · [Fold 1](../paper_repro/evidence/v32-source-order-fit/fold1.json) · [Fold 2](../paper_repro/evidence/v32-source-order-fit/fold2.json) · [Cận và số đếm từng lớp](../paper_repro/evidence/v32-source-order-fit/summary.json)


### Bảng 3 v3.2 · Mã loại ở đầu vào đồ thị, cách sinh fold và giới hạn của scorer

**Huấn luyện trên ID K* cố định.** Dùng quy tắc giữ dòng cuối của tệp triplet cục bộ ở cả ma trận dựng đồ thị lẫn nhãn của loss loại, seed 1234, 650 bước AdamW/fold. Hai lần chạy dùng cùng khởi tạo, trạng thái ngẫu nhiên ban đầu, ID và trọng số lớp với đối chứng. Bộ chạy thực hiện cả bước cập nhật đồ thị HGT. Đã kiểm mã liên kết trong đặc trưng miRNA, đặc trưng bệnh và thuộc tính cạnh hai chiều ở lần đánh giá cuối. Bảng dưới chấm hai mô hình với cùng nhãn CSV trên 3.142 cặp test rời nhau. P là tỷ lệ Top-1 đúng, R là macro-recall năm lớp, F1 là điều hòa trong từng fold.

| Nơi dùng mã CSV | P trung bình | R fold 1 | R fold 2 | R trung bình | F1 trung bình |
|---|---:|---:|---:|---:|---:|
| Chỉ nhãn loss loại | 0,40643 | 0,45751 | 0,41003 | 0,43377 | 0,41965 |
| Đồ thị và nhãn loss loại | 0,37333 | 0,46041 | 0,40849 | 0,43445 | 0,40157 |

Dùng mã CSV cho cả đồ thị làm 336 và 223 cặp đổi dự đoán. So với thay riêng nhãn loss, hai fold lần lượt tăng 79 và 48 lượt đúng nhưng mất 137 và 94 lượt đúng. Ngay cả khi ba fold còn lại có recall bằng 1, trung bình năm fold vẫn **≤ 0,77379** với nhãn CSV và **≤ 0,76868** với nhãn K* gốc. Cho phép chọn bất kỳ nhãn thật nào của từng cặp sau khi xem dự đoán vẫn cho cận **≤ 0,80045**, với tên kênh cố định và ba fold còn lại hoàn hảo. Cả ba cận đều thấp hơn biên dung sai 0,84205. Dừng huấn luyện ba fold còn lại trên cấu hình này. [Điểm theo ID, kết quả theo lớp và cận](../paper_repro/evidence/v32-source-order-graph/summary.json)

**Đường truyền ảnh hưởng ở các checkpoint gốc.** Trên 7.855 cặp của năm fold, điểm dương và âm với đầu vào gốc khớp kho K*. Đổi riêng ma trận đặc trưng ghép làm 255 cặp đổi Top-1. Đổi riêng bốn ma trận lan truyền KNN làm 1.016 cặp đổi. Đổi cả hai làm 1.092 cặp đổi, trong đó 1.057 cặp có cùng nhãn scalar dưới hai quy tắc. Khi giữ đầu vào mới cố định, thay thuộc tính loại trên cạnh liên kết HGT cho cùng điểm trên cả tập dương và âm. Các phép này giữ nguyên cạnh tương đồng HGT và trọng số của checkpoint cuối. Các số đếm ở các phép thay riêng có thể trùng ID.

Khi chỉ sửa giá trị ở ô test có nhãn thay đổi (56/43/46/52/51 ô theo fold), có 484 dự đoán đổi, trong đó 458 ở ID giữ nguyên nhãn. Sửa riêng những ô nằm ngoài tập test của từng fold làm 1.008 dự đoán đổi. Kết quả xác nhận mã loại ở vị trí test có thể ảnh hưởng cả cặp khác thông qua đầu vào chung. Thí nghiệm giữ cơ chế nhìn thấy mã test của K*. [Thiết kế, lệnh và năm kết quả checkpoint](../paper_repro/evidence/v32-source-order-graph/README.md)

**Nạp lại từ CSV làm thay đổi cả phân hoạch.** Bộ nạp v3.2 chạy trên hai tệp liên kết với cache riêng. Hash của mọi tensor đầu vào theo cách nạp gốc khớp bản lưu của cả năm fold. Bốn view chính và các ID âm đều khớp sau khi đổi thứ tự dòng. Hai view tương đồng tích hợp dự phòng đổi giá trị. Trong 1.571 cặp test dương/fold, số ID chung giữa hai lần nạp lần lượt là **749, 773, 918, 1.089 và 1.316**. Hai tập hợp test gộp có 7.806/7.855 ID chung. Bộ chia đặt seed 0, xáo danh sách cặp âm rồi từng lớp, cuối cùng mới xáo danh sách cặp dương. Trước lần xáo cuối, trạng thái MT19937 có cùng mảng từ nhưng con trỏ ở vị trí 479 và 495. Cấp lại trạng thái gốc cho danh sách cặp dương theo cách nạp mới khôi phục toàn bộ ID test của cả năm fold theo đúng thứ tự. Nếu sinh lại cả trọng số theo số cặp mỗi loại như bộ chuyển v3.2, trọng số genetics sẽ từ 0,72150 lên 1,02114. Hai lượt huấn luyện ở trên chủ động giữ ID và trọng số gốc để đo riêng tác động của đồ thị. [Đầu ra bộ nạp và phép kiểm RNG](../paper_repro/evidence/v32-source-order-graph/native-loader.json)

**Điều gì khả thi với mọi bộ dự đoán Top-1 trên các fold này?** Mỗi fold có 1.571 cặp và đủ năm lớp. Với các fold có trọng số bằng nhau, P làm tròn thành 0,7915 buộc có đúng 6.217 TP trên 7.855 cặp, tức 1.638 lỗi. Một lỗi ở một lớp có support s làm giảm trung bình macro-recall năm fold đúng 1/(25s). Xếp lỗi lần lượt vào các ô fold/lớp có support lớn nhất cho recall cao nhất có thể. Trên fold và nhãn K* gốc, mức đó là **0,90721826**. Trên fold và nhãn sinh lại từ CSV, mức đó là **0,90817539**. Cả hai đều thấp hơn biên làm tròn 0,94205 của số in 0,9421.

Để đo khoảng cách nhỏ nhất đến cả ba số in, xét từng tổng số lỗi nguyên từ 0 đến 7.855. Với mỗi tổng, P đã cố định và cách xếp lỗi trên cho cận R. Từ đó có cận dưới cho sai lệch lớn nhất giữa các chỉ số và số in. Dựng dự đoán đạt cận nhỏ nhất, rồi kiểm cả F1 bằng scorer v3.2. Trên fold gốc, sai lệch đồng thời nhỏ nhất là **0,02409715**. Trên fold sinh lại, mức đó là **0,02351443**, đạt được với P/R/F1 lý thuyết **0,814895 / 0,918586 / 0,857078**. Đây là dự đoán dựng để chứng minh khả năng toán học. Dung sai 0,1 khả thi dưới scorer này, còn việc khớp chính xác bộ số in đòi hỏi ít nhất một giả thiết về nhãn, quần thể test, cách chia hoặc cách chấm khác. Điểm mô hình thực tế trên fold sinh lại từ CSV vẫn chưa đo. [Phân số chính xác và số lỗi của nghiệm dựng](../paper_repro/evidence/v32-source-order-graph/native-loader.json)


### Bảng 3 v3.2 · Huấn luyện với fold và trọng số lớp sinh từ cùng CSV

Bộ nạp giữ dòng cuối cho mỗi cặp trong CSV triplet cục bộ, theo đơn vị miRNA–bệnh. Tái dựng cả fold và trọng số lớp từ cùng ma trận đó. Cấu hình K* dùng seed mô hình 1234, seed chia fold 0 và 650 bước AdamW/fold. Số cặp dùng để tính trọng số của năm lớp lần lượt là 1.372, 149, 2.830, 484, 3.900. Kiểm ID fit/test, trọng số thực ở loss và nhãn dùng khi chấm. Đồ thị đầu vào chứa mã loại ở cả các vị trí test. Thứ tự CSV dùng trong thí nghiệm là giả thuyết của bản port.

**K* trên fold sinh lại.** Hai fold đầu có 1.571 cặp dương riêng biệt mỗi fold. Trung bình hai fold đạt P = 0,24634, R = 0,41444 và F1 = 0,30900. Recall theo fold là 0,40101 và 0,42786. Kể cả khi ba fold chưa chạy đều đạt 1, macro-recall năm fold chỉ có thể đạt tối đa 0,76578 và F1 tối đa 0,72361 (làm tròn lên). Các biên dưới tương ứng với dung sai 0,1 là 0,84205 và 0,75995. Nếu cho chọn nhãn thật thuận lợi riêng cho từng cặp sau khi biết dự đoán, hai cận vẫn chỉ là 0,79469 và 0,74803. [Điểm K*](../paper_repro/evidence/v32-source-order-native/summary.json) · [Đổi nhãn khi chấm](../paper_repro/evidence/v32-source-order-native/comparison.json)

Để so với lượt dùng cùng quy tắc CSV cho đồ thị và loss trên fold K* cố định, chỉ giữ ID thuộc test ở cả hai lần chạy. Fold 1 có 749 ID chung, số cặp đúng giảm từ 282 xuống 179. Fold 2 có 773 ID chung, số cặp đúng giảm từ 267 xuống 176. Cả 1.522 cặp đều nằm ngoài tập fit của hai mô hình trong fold tương ứng. Phép so sánh ghép cặp giữ cùng nhãn chấm. Tập fit và trọng số lớp cùng thay đổi nên chênh lệch này đo tác động kết hợp. [Thiết kế](../paper_repro/evidence/v32-source-order-native/README.md)


**T* trên đúng các fold sinh lại.** T* là cấu hình Bảng 3 đã chọn trước khi có kết quả trên v3.2. Loss tồn tại có trọng số 0,1 ở T* và 0,3 ở K*, loss loại cùng trọng số 0,7. Đã chấm và đối chiếu ID fit, ID test, nhãn và thứ tự kênh trên hai fold đầu, 650 bước/fold cho mỗi cấu hình. P và F1 trong bảng là trung bình đều hai fold đã quan sát. Cận cuối là trung bình năm fold nếu ba fold còn lại đều đạt recall 1.

| Cấu hình | P | R fold 1 | R fold 2 | R trung bình | F1 | Cận trên R năm fold |
|---|---:|---:|---:|---:|---:|---:|
| K* | 0,24634 | 0,40101 | 0,42786 | 0,41444 | 0,30900 | 0,76578 |
| T* | 0,30586 | 0,40609 | 0,46112 | 0,43361 | 0,35864 | 0,77345 |

**Quyết định.** Cả K* và T* đều dừng sau hai fold theo tiêu chí đã khóa. T* có cận recall 0,77345 và cận F1 0,74346 (làm tròn lên), thấp hơn hai biên dung sai tương ứng 0,84205 và 0,75995. Hai fold có 3.142 cặp dương phân biệt. T* sửa đúng 267 trường hợp K* đoán sai và làm sai 80 trường hợp K* từng đoán đúng. Hai cấu hình cùng sai trên 2.101 cặp. Với nhãn CSV, kể cả được chọn kết quả Top-1 thuận lợi hơn giữa K* và T* riêng cho từng cặp sau khi xem đáp án, macro-recall năm fold vẫn chỉ có thể đạt tối đa 0,78810. Một phép kiểm riêng giữ dự đoán T* và cho chọn bất kỳ nhãn thật nào khi chấm từng cặp đa nhãn, cho cận recall 0,80405. Mỗi phép kiểm đều cấp điểm hoàn hảo cho ba fold còn lại. [Điểm T* theo fold](../paper_repro/evidence/v32-source-order-native/T_star/summary.json) · [Số cặp đúng/sai và cận](../paper_repro/evidence/v32-source-order-native/T_star/comparison.json)

Đã chấm độc lập từ tensor năm lớp và điểm của cả bốn lượt huấn luyện. T* fold 1 nối từ checkpoint bước 50. Khi nạp lại cả hai checkpoint cuối theo cách khởi động của bộ chạy, điểm trên cả cặp dương lẫn cặp âm khớp từng byte. Khi đổi thứ tự import NumPy trong phép kiểm, điểm lệch tối đa 1,38 × 10⁻⁶ và toàn bộ dự đoán Top-1 giữ nguyên. Kết quả này khép giả thuyết thứ tự CSV cho hai cấu hình và giao thức đã kiểm. Hiện vật hoặc định nghĩa chỉ số gắn với lần công bố vẫn cần thiết để xác định giao thức của tác giả. [Thiết kế và lịch sử khôi phục](../paper_repro/evidence/v32-source-order-native/README.md)

### Bảng 3 v3.2 · Lọc theo điểm tồn tại trước khi chấm loại

Phép kiểm giữ cặp dương test nếu điểm tồn tại ở cột 0 đạt ngưỡng, sau đó lấy loại có điểm cao nhất trong năm cột còn lại. P là tỷ lệ cặp đúng, R là trung bình recall theo các loại có mặt, F1 là trung bình điều hòa của P và R trong từng fold. Mỗi fold có trọng số bằng nhau. Đã duyệt mọi ngưỡng cho tập giữ lại khác rỗng, giữ cùng phía các cặp bằng điểm. Dữ liệu gồm năm fold lưu trước đây và hai fold sinh lại từ CSV cho mỗi cấu hình, mỗi fold có 1.571 cặp dương. Một phép tính riêng gọi lại hàm `top1_five_types` với mặt nạ lọc từng ngưỡng, đối chiếu 21.992 lượt và xác nhận các cực đại recall. Đây là phép thử một giả thuyết về mẫu số. Tài liệu hiện có chưa xác nhận tác giả dùng phép lọc này.

| Nguồn điểm | R khi chấm đủ cặp, trung bình các fold đã có | R với ngưỡng 0,5 trên cùng các fold | Cận R năm fold, mỗi fold chọn ngưỡng riêng và giữ đủ năm loại | Cận R năm fold, mỗi fold chọn ngưỡng riêng và được bỏ lớp vắng |
|---|---:|---:|---:|---:|
| K* đã lưu, 5 fold | 0,43216 | 0,36010 | 0,43481 | 0,90000 |
| T* đã lưu, 5 fold | 0,45530 | 0,36267 | 0,45874 | 0,78504 |
| K* sinh lại, 2 fold | 0,41444 | 0,36483 | 0,76632 | 0,78068 |
| T* sinh lại, 2 fold | 0,43361 | 0,37966 | 0,77562 | 1,00000 |

Hai cột cuối cho chọn ngưỡng sau khi biết đáp án. Với hai fold sinh lại, chúng còn giả định cả ba fold chưa chạy đều đạt R bằng 1. Khi giữ đủ năm loại trong mỗi fold, cả bốn cận đều dưới 0,84205, biên dưới cho số công bố 0,9421 sau dung sai 0,1 và làm tròn. Khi cho bỏ lớp vắng và yêu cầu một ngưỡng chung, R tối đa của hai chuỗi đủ năm fold là 0,80000 cho K* và 0,54286 cho T*.

**Trường hợp lọt vào dung sai.** Với K* đã lưu, nếu chọn ngưỡng riêng sau khi biết nhãn và bỏ lớp vắng, có thể giữ lần lượt 1, 1, 5, 1.571 và 1 cặp. Khi đó P/R/F1 là 0,81525/0,85139/0,83015 so với 0,7915/0,9421/0,8600 công bố. Ba fold chỉ còn một cặp thuộc loại 4 và mỗi fold đó có trọng số bằng fold giữ cả 1.571 cặp. Duyệt toàn bộ ngưỡng cho thấy nếu mỗi fold giữ ít nhất hai cặp, ngay cả cận R cũng xuống dưới biên dung sai. Với T* sinh lại, cận R bằng 1 ở cột cuối cần ba fold giả định hoàn hảo. Để còn khả năng đạt biên dung sai, ít nhất một trong hai fold quan sát phải giữ tối đa bốn cặp.

**Quyết định.** Giữ trạng thái tái hiện một phần. Trên hai chuỗi đủ năm fold, ngay cả với ngưỡng riêng và được bỏ lớp vắng, recall công bố vẫn vượt cận của cả K* và T*. Trường hợp K* lọt dung sai cho biết mức độ nhạy với mẫu số và cách cân fold. Để đối chiếu giao thức hai giai đoạn với tác giả cần số cặp được giữ, support từng loại và quy tắc chọn ngưỡng của lần công bố. Có thể chạy lại bằng `python -B paper_repro/check_v32_conditional_top1.py`. [Số liệu từng fold, số cặp và hash đầu vào](../paper_repro/evidence/table3-v32/conditional-top1.json)

### Bảng 3 v3.2 · Phải bỏ bao nhiêu cặp test mới đủ recall?

Giữ nguyên ID ban đầu, nhãn scalar, dự đoán Top-1 và trung bình đều theo lớp rồi theo fold. Cho chọn bất kỳ cặp nào để bỏ sau khi biết đáp án. Hàng đầu và hàng thứ hai trong bảng dùng trọn năm fold với 7.855 cặp. Hai hàng cuối chỉ có 3.142 cặp quan sát trong hai fold sinh lại từ CSV. Với hai hàng này, cả ba fold còn thiếu được cấp recall bằng 1 và mọi số lượt bỏ đều tính trên hai fold quan sát.

| Nguồn điểm | Ít nhất bao nhiêu cặp phải bỏ để R ≥ 0,84205 | Ít nhất bao nhiêu cặp phải bỏ để R ≥ 0,94205 | R tối đa nếu giữ mọi cặp đơn nhãn | Ít nhất bao nhiêu cặp **đơn nhãn** phải bỏ để R ≥ 0,84205 |
|---|---:|---:|---:|---:|
| K* đã lưu | 3.037 | 4.689 | 0,48540 | 2.400 |
| T* đã lưu | 2.824 | 4.313 | 0,51225 | 2.102 |
| K* sinh lại, cấp điểm tối đa cho ba fold còn lại | 217 | 1.503 | 0,77797 | 165 |
| T* sinh lại, cấp điểm tối đa cho ba fold còn lại | 154 | 1.243 | 0,78732 | 97 |

Hai cột đầu xét riêng recall. Mốc 0,84205 là biên dưới sau dung sai 0,1 và làm tròn. Mốc 0,94205 là biên dưới làm tròn của 0,9421. Hai cột cuối cho bỏ tùy ý mọi cặp đa nhãn theo tensor SPLD, đồng thời giữ nhãn dùng để chấm cho những cặp còn lại. Hai bài toán tối thiểu hóa số cặp bỏ và số cặp đơn nhãn bỏ có thể cho các tập con khác nhau.

**Cách xác định mức tối thiểu.** Mỗi tổ hợp fold và lớp đều có ít nhất một dự đoán đúng. Thêm lại tất cả cặp đúng luôn giữ hoặc tăng recall, kể cả khi khôi phục một lớp đã biến mất với recall bằng 1. Vì vậy nghiệm giữ nhiều cặp nhất có thể giữ hết cặp đúng. Với h cặp đúng trong n cặp, bỏ d lỗi cho recall h/(n−d). Quy hoạch động phân bổ tổng số lỗi bỏ giữa các fold và lớp để tối đa hóa tổng recall. Với mỗi mốc, mã kiểm chứng một tập con đạt mốc và chứng minh rằng dù chọn thuận lợi nhất, bỏ ít hơn một cặp vẫn chưa đủ. Chứng minh dùng số nguyên với sai số làm tròn có cận, rồi chấm tập con bằng phân số. Đã kiểm riêng bằng vét cạn một ví dụ nhỏ có lớp vắng và dựng lại trực tiếp 18 tập con từ ID và điểm từng cặp.

**Khi xét cả P/R/F1.** Trên năm fold đã lưu, riêng biên dưới của P đã đòi bỏ ít nhất 3.280 cặp K* và 3.022 cặp T*. Tìm được tập con K* bỏ 4.721 cặp, đạt 0,69179/0,89289/0,77907, và tập con T* bỏ 4.089 cặp, đạt 0,69162/0,87752/0,77182. Cả hai bộ ba lọt dung sai. Số cặp phải bỏ tối thiểu để ba chỉ số cùng lọt dung sai vì vậy nằm trong [3.280, 4.721] cho K* và [3.022, 4.089] cho T*.

**Quyết định.** Hai chuỗi đủ năm fold có 1.890 cặp đa nhãn và 5.965 cặp đơn nhãn. Mọi quy tắc chỉ xử lý sai khác bằng cách loại cặp đa nhãn đều thiếu ít nhất 2.400 lượt loại cặp đơn nhãn ở K* hoặc 2.102 ở T* để recall vào dung sai. Đây là điều kiện có thể đối chiếu nếu tìm thấy số cặp tác giả thực sự chấm. Chọn cặp sau khi xem đáp án chỉ cho biết giới hạn toán học của những dự đoán hiện có. [Mã kiểm](../paper_repro/check_v32_recall_coverage.py) · [Số đếm và chứng cứ tại hai phía của từng mốc](../paper_repro/evidence/table3-v32/recall-coverage.json)

### Bảng 3 v3.2 · Vừa chọn nhãn tham chiếu, vừa lọc cặp đa nhãn

Giữ nguyên các điểm đã huấn luyện. Chấm năm loại hoặc lấy bốn trong năm kênh rồi tính lại argmax trên bốn kênh đó. Giữ mọi cặp ban đầu có đúng một nhãn thuộc phạm vi đang chấm. Cặp ban đầu đa nhãn được phép bỏ, kể cả khi nó chỉ còn một nhãn trong phạm vi bốn loại. So sánh hai cách xử lý những cặp này.

- **Chọn riêng từng ID sau khi biết đáp án.** Nếu loại dự đoán là một nhãn thật, gán nhãn tham chiếu bằng loại dự đoán rồi giữ cặp. Bỏ các cặp đa nhãn còn lại. Cách này đồng thời thu hết TP có thể có cho từng lớp và chỉ còn FN bắt buộc trên cặp đơn nhãn. Cận recall đạt được trên các fold đã chấm.
- **Dùng cùng quy tắc cho cùng bộ nhãn gốc.** Trong mỗi fold, hai cặp có cùng bộ nhãn gốc phải cùng bị loại hoặc cùng được gán một nhãn thật. Để chặn recall của từng lớp, cho lớp đó tự chọn các nhóm có lợi nhất, kể cả khi nhóm ấy cũng được tính có lợi cho lớp khác. Cận trung bình có thể cao hơn mọi giá trị đạt được bởi một quy tắc nhất quán. Phép kiểm độc lập đã vét cạn các tập nhóm cho 350 tổ hợp fold, lớp và cách chọn kênh.

| Nguồn điểm | 5 loại, chọn riêng ID | 5 loại, cùng quy tắc cho cùng bộ nhãn | 4 loại, chọn riêng ID, tốt nhất trong 5 cách bỏ kênh | 4 loại, cùng quy tắc cho cùng bộ nhãn, tốt nhất trong 5 cách |
|---|---:|---:|---:|---:|
| K* đã lưu, 5 fold | 0,53029 | 0,45967 | 0,65554 | 0,57081 |
| T* đã lưu, 5 fold | 0,55563 | 0,48309 | 0,67879 | 0,59369 |
| K* sinh lại, 2 fold | 0,79739 | 0,77352 | 0,84546 | 0,81605 |
| T* sinh lại, 2 fold | 0,80838 | 0,78136 | 0,85477 | 0,82275 |

Mọi ô đều là recall hoặc cận recall trên năm fold. Hai hàng cuối cấp recall bằng 1 cho ba fold chưa chạy. Với năm loại và nhãn tham chiếu tùy chọn riêng từng ID, để đạt biên 0,84205 còn phải bỏ tối thiểu 2.400 cặp đơn nhãn ở K* đã lưu và 2.082 ở T* đã lưu (hai fold sinh lại lần lượt cần 142 và 80). Mã đã dựng lại tập cặp đạt từng mốc. Với bốn loại, cả bốn nguồn điểm đều thuận lợi nhất khi bỏ `target`. Theo thứ tự bốn loại của release v2.0, bỏ `tissue` và giữ `target` cho cận chọn riêng ID lần lượt 0,59667, 0,61217, 0,82577 và 0,83072.

**Quyết định.** Hai chuỗi đủ năm fold vẫn dưới biên dung sai ngay khi biết đáp án và được chọn cách bỏ kênh thuận lợi nhất. Trên hai fold sinh lại, chỉ trường hợp bỏ `target` và cho xử lý từng ID riêng còn có cận vượt 0,84205. Ngay cả nếu đạt cực đại trên hai fold đó, trung bình recall của ba fold còn lại phải đạt ít nhất 0,99432 ở K* hoặc 0,97880 ở T*. Khi việc chọn nhãn và lọc cặp chỉ phụ thuộc bộ nhãn gốc trong từng fold, cả hai cận đều đã dưới biên. Những phép thử này chưa xác định tập loại, mẫu số hoặc scorer của tác giả. [Mã kiểm](../paper_repro/check_v32_label_set_filter.py) · [Cận và số đếm cho từng cách bỏ kênh](../paper_repro/evidence/table3-v32/label-set-filter.json)

### Hình 4a và Bảng 3 v3.2 · Chấm P, R, F1 riêng từng cặp rồi lấy trung bình

Xét đúng 8.735 cặp dương của tensor SPLD, giữ đầy đủ nhãn thật và buộc chọn một loại trong năm loại cho mỗi cặp. Gọi L là số nhãn thật của cặp. Một dự đoán trúng đóng góp lần lượt 1, 1/L và 2/(1+L) cho P, R, F1 của cặp. Một dự đoán trượt đóng góp ba số 0. Mỗi cặp có trọng số bằng nhau, cũng là cách lấy trung bình qua năm fold bằng cỡ. Có 6.625, 1.434, 473, 179 và 24 cặp mang lần lượt một đến năm nhãn. Trên nhóm cuối mọi lựa chọn đều trúng.

**Bảng 3.** Với một lượt dự đoán trên toàn bộ 8.735 ID, sai lệch tuyệt đối nhỏ nhất có thể đạt đồng thời cho ba chỉ số (lấy độ lệch lớn nhất trong ba cột) là **0,11199170**. Để chứng minh, duyệt mọi tổng số cặp trúng. Khi số trúng đã cố định, P cũng cố định. Sau 24 cặp buộc trúng, phân bổ số trúng cho cặp ít nhãn trước cho recall lớn nhất. Cận từ hai cột P/R đạt được cả với cột F1 bằng cách dự đoán trúng 6.625/1.243/0/0/24 cặp theo năm nhóm. Bộ ba tương ứng là 0,90349/0,83014/0,85423. Riêng khi buộc P nằm trong dung sai 0,1 của 0,7915, đã nới làm tròn, R tối đa là **0,82413**, dưới biên yêu cầu 0,84205.

**Hình 4a.** Trên một cặp dự đoán trúng, P + 2R − 3F1 bằng (L−1)(L−2)/[L(L+1)], luôn không âm. Mỗi cặp mang đủ năm nhãn đóng góp 0,4 cho hiệu này. Thay các số in vào và cho ba cột tự dịch chuyển tối đa cùng một mức cho thấy mỗi hàng trong sáu hàng của hình phải lệch ít nhất một cột từ 0,00816 trở lên, vượt sai số làm tròn 0,00005. Riêng hàng DHGCMDA 0,6005/0,5253/0,5678 có độ lệch tối thiểu nằm giữa 0,00889983 và 0,00890722. Cận trên có dự đoán minh họa dựng từ 4.024/1.275/0/0/24 cặp trúng, dùng đáp án test. Đây là phép kiểm tính khả thi của công thức.

| Dự đoán đã lưu, trung bình ba seed × năm fold | P theo cặp | R theo cặp | F1 theo cặp | Cả ba cột trong dung sai 0,1 của Hình 4a ở từng seed |
|---|---:|---:|---:|---|
| DHGCMDA clean-multilabel đã chọn bằng validation | 0,48094 | 0,39614 | 0,42064 | 0/3 |
| Logistic | 0,65362 | 0,53556 | 0,56976 | 3/3 |
| Đối chứng tần suất theo thực thể | 0,61534 | 0,50133 | 0,53427 | 3/3 |
| Đối chứng tần suất toàn cục | 0,45568 | 0,34510 | 0,37683 | 0/3 |

**Quyết định.** Khép cách chấm theo từng cặp trên tensor và trọng số đã nêu cho Bảng 3. Với Hình 4a, dung sai 0,1 chấp nhận cả hai đối chứng và loại mô hình đồ thị đã chọn ở cả ba seed. Sự gần nhau về trị số của một đối chứng vì thế chưa đủ để xác nhận tái hiện DHGCMDA. Lượt này giữ nguyên dự đoán ngoài fit, kiểm đủ từng ID mỗi seed, dựng lại hai ví dụ toán học trên ID thật và đối chiếu điểm từng fold với `precision_recall_fscore_support(average="samples")`. Định nghĩa chấm trong lần công bố vẫn chưa xác định. [Mã kiểm](../paper_repro/evidence/figure4/check_samplewise_v32.py) · [Số liệu theo fold và các cận](../paper_repro/evidence/figure4/samplewise-v32.json)

### Hình 4a v3.2 · So sánh hai view với một view bằng cùng mã R4

Trang 17 mô tả `w/o DV` là dùng siêu đồ thị một view. Hình 4a v3.2 ghi P/R/F1 của mô hình đủ là 0,6005/0,5253/0,5678 và của mô hình một view là 0,5392/0,4713/0,5099. Hiệu một view trừ hai view là −0,0613/−0,0540/−0,0579. Phép đối chiếu dưới đây dùng đúng hai cấu hình `none` và `no_dv` của cùng bản R4. Trong kho `outer-refit`, hai cấu hình `dynamic` và `static` thay đổi lịch cập nhật đồ thị nhưng đều giữ hai view.

**Thành phần thực sự bị bỏ.** Với tensor v3.2 đang dùng, view thứ nhất của cả miRNA và bệnh là GIP tính từ liên kết fit. Trong `no_dv`, mỗi loại nút chỉ dùng bộ mã hóa của view thứ nhất, bỏ phép phối hợp hai view và loss đối chiếu nội bộ giữa chúng. Hai ma trận tương đồng thứ hai vẫn xác định cạnh tương đồng ban đầu của HGT và là hai ma trận đích cho loss tái tạo. Vì vậy so sánh này đo tác động chung của thay đổi kiến trúc và loss trong R4. Bài báo chưa cung cấp mã ablation để xác nhận hai đường truyền thông tin đó trong lượt công bố. [Mô tả và Hình 4, trang 17–18](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=17)

**Kiểm trực tiếp trên fold 0.** Giữ 6.289 cặp fit, 699 cặp validation và 1.747 cặp test của seed 1234. Hoán vị đồng thời hai trục của từng ma trận tương đồng thứ hai, giữ nguyên phân bố giá trị. Dùng cùng trọng số ban đầu, cùng sáu bước huấn luyện và cùng lịch cập nhật đồ thị sau bước 5. Bảng đếm số ID test đổi loại Top-1 so với R4 một view gốc ở cùng thời điểm.

| Phép can thiệp trong R4 một view | Trước fit | Sau bước 1 | Sau bước 5 | Sau bước 6 |
|---|---:|---:|---:|---:|
| Đặt đầu vào và ma trận lan truyền của nhánh siêu đồ thị thứ hai bằng 0 | 0 | 0 | 0 | 0 |
| Chỉ hoán vị nguồn tạo cạnh HGT ban đầu | 166 | 149 | 5 | 9 |
| Chỉ hoán vị nguồn cho đích tái tạo, giữ cạnh HGT ban đầu | 0 | 23 | 123 | 142 |
| Hoán vị cả hai nguồn | 166 | 156 | 127 | 144 |

Đặt nhánh siêu đồ thị thứ hai bằng 0 giữ nguyên từng byte của trọng số và điểm loại tại cả bốn thời điểm. Đổi riêng cạnh HGT giữ nguyên số cạnh, thay 12.410/13.412 cạnh có hướng giữa các miRNA và 818/832 cạnh giữa các bệnh. Sau lần cập nhật đầu tiên, tập cạnh HGT của can thiệp này trở lại trùng tập cạnh của lượt đối chứng. Hai quỹ đạo học vẫn cho dự đoán khác nhau. [Mã truy vết](../paper_repro/evidence/figure4/trace_v32_single_view.py) · [Hash, cạnh và điểm từng bước](../paper_repro/evidence/figure4/v32-single-view.json)

**Kết quả hai mô hình trên năm fold.** Huấn luyện lại cả hai cấu hình trên máy này, seed 1234, K=13. Mỗi cấu hình được xét tối đa 650 bước, đo F1 validation mỗi 10 bước và dừng sau 10 lần đo liên tiếp không vượt mức tốt nhất. Mỗi cặp test có đúng một dự đoán ngoài fit, tổng 8.735/8.735 cặp với cùng ID ở hai cấu hình. Bảng lấy trung bình đều theo fold. Scorer R4 lấy P bằng tỷ lệ chọn trúng một nhãn thật, R là macro-recall theo loại, F1 là điều hòa P/R từng fold. Scorer theo cặp giữ nguyên mọi dự đoán và dùng số nhãn thật trên từng cặp làm mẫu số recall.

| Nguồn và scorer | Hai view P/R/F1 | Một view P/R/F1 | Hiệu một view trừ hai view |
|---|---|---|---|
| Hình 4a v3.2 | 0,6005 / 0,5253 / 0,5678 | 0,5392 / 0,4713 / 0,5099 | −0,0613 / −0,0540 / −0,0579 |
| R4, scorer đi kèm | 0,31757 / 0,25315 / 0,27294 | 0,25037 / 0,26512 / 0,25648 | −0,06720 / +0,01198 / −0,01646 |
| R4, scorer theo từng cặp | 0,31757 / 0,25077 / 0,26965 | 0,25037 / 0,19932 / 0,21355 | −0,06720 / −0,05145 / −0,05610 |

Với scorer theo từng cặp, ba độ giảm lệch các hiệu công bố lần lượt 0,00590/0,00255/0,00180. Điểm tuyệt đối của cả hai cấu hình vẫn cách xa số của hình. Với scorer R4, recall tăng vì lấy trung bình đều theo loại. Số dự đoán đúng tăng 188 ở genetics, 16 ở epigenetics, 334 ở circulation, giảm 787 ở target và 338 ở tissue. Hiệu recall theo năm loại lần lượt +0,15911, +0,04011, +0,14410, −0,19575 và −0,08768.

| Fold | Bước được chọn, hai/một view | Hiệu F1 theo scorer R4 | Hiệu F1 chấm theo cặp | Số cặp từ sai thành đúng / từ đúng thành sai |
|---|---:|---:|---:|---:|
| 0 | 30 / 540 | +0,03885 | +0,02106 | 262 / 253 |
| 1 | 50 / 50 | −0,02086 | −0,04106 | 136 / 207 |
| 2 | 110 / 10 | −0,01380 | −0,01068 | 149 / 153 |
| 3 | 520 / 290 | −0,03363 | −0,03807 | 114 / 180 |
| 4 | 10 / 80 | −0,05284 | −0,21175 | 276 / 731 |

**Giới hạn của kết quả.** Hai cấu hình đổi dự đoán trên 4.790 ID. Bỏ view làm mất ròng 587 lượt trúng, trong đó 455 lượt (77,5%) đến từ fold 4. Trên bốn fold còn lại, hiệu F1 chấm theo cặp là −0,01719. Log hai view cũ cho F1 0,28818, lượt chạy lại trên máy này cho 0,27294. Phép ghép cặp dùng hai lượt mới và cùng quy tắc chọn checkpoint. Chưa xác định nguyên nhân chênh lệch giữa log cũ và lượt mới.

**Quyết định.** Ghi nhận đã quan sát được chiều và gần đúng độ lớn của hiệu ứng `w/o DV` theo một scorer ở một seed. Với độ nhạy theo fold và theo scorer đã đo, bằng chứng này chưa đủ để xác nhận đã tái hiện Hình 4a hoặc xác định cách tác giả tính recall. [Mã huấn luyện và chấm](../paper_repro/evidence/figure4/compare_v32_single_view.py) · [Kết quả, số đếm theo lớp và checkpoint theo fold](../paper_repro/evidence/figure4/v32-single-view-cv/summary.json)

### Hình 4a v3.2 · Kiểm lại mức giảm khi bỏ view trên hai seed bổ sung

Kết quả ở seed 1234 gợi ý rằng hiệu F1 theo từng cặp có thể gần hiệu −0,0579 của hình. Để kiểm mức độ lặp lại, chọn trước cả hai seed còn lại trong kho log R4 (1 và 2), chạy lại cả hai cấu hình trên đủ năm fold của mỗi seed. Ngoài seed và đường dẫn lưu kết quả, cấu hình từ ba log trùng nhau. Đổi seed làm thay đổi cả phân hoạch, khởi tạo và lấy mẫu khi huấn luyện. Mỗi seed chấm đúng 8.735 ID ngoài fit. Mỗi ID có dự đoán của cả hai cấu hình. Các seed dùng chung quần thể cặp, vì vậy số lượt chấm cộng dồn không phải số cặp sinh học phân biệt.

Giữ hai định nghĩa P/R/F1 của phép kiểm ban đầu. Hiệu luôn là điểm một view trừ điểm hai view. Để đánh giá ảnh hưởng của fold lên F1 theo cặp, lần lượt bỏ từng fold khỏi phép tính trung bình, giữ nguyên các mô hình đã huấn luyện. Chấm độc lập từ xác suất đã lưu bằng scorer theo mẫu và macro-recall của scikit-learn, dựng lại phân hoạch từ seed và ghép ID qua cả ba seed. Có thể chạy lại bằng `python -B paper_repro/evidence/figure4/compare_v32_single_view.py --seed 1`, thay bằng seed 2, rồi chạy `python -B paper_repro/evidence/figure4/check_v32_single_view_seeds.py`.

| Nguồn | Hiệu P/R/F1 theo cặp | Hiệu F1 bằng scorer R4 | Số fold có F1 theo cặp giảm |
|---|---|---:|---:|
| Hình 4a | −0,06130 / −0,05400 / −0,05790 | Chưa xác định scorer | Chưa có số từng fold |
| Seed 1234 ban đầu | −0,06720 / −0,05145 / −0,05610 | −0,01646 | 4/5 |
| Seed 1 | −0,01717 / −0,01460 / −0,01540 | −0,00651 | 4/5 |
| Seed 2 | +0,02862 / +0,02359 / +0,02510 | +0,01435 | 1/5 |
| Trung bình hai seed bổ sung | +0,00572 / +0,00450 / +0,00485 | +0,00392 | 5/10 |
| Trung bình cả ba seed | −0,01858 / −0,01415 / −0,01547 | −0,00287 | 9/15 |

Seed 2 đảo chiều cả ba chỉ số theo cặp. Lần lượt bỏ một fold vẫn cho hiệu F1 dương ở seed này, từ +0,01313 đến +0,03808. Cùng phép kiểm cho khoảng −0,04300 đến +0,00150 ở seed 1 và −0,07539 đến −0,01719 ở seed 1234. Đây là độ nhạy theo fold, không phải khoảng tin cậy. Với scorer R4, macro-recall tăng ở cả ba seed, lần lượt +0,01198, +0,00339 và +0,00295 theo thứ tự trong bảng, trong khi Hình 4a báo giảm.

Quần thể ID được giữ nguyên qua ba seed. Trong 8.735 cặp, có 979 cặp mà bỏ view làm chuyển từ sai thành đúng ở ít nhất một seed và từ đúng thành sai ở seed khác. Riêng trên các cặp chỉ có một nhãn thật, số trúng của mô hình một view trừ mô hình hai view lần lượt là −341, −108 và +171. Sự đảo chiều vì thế xuất hiện cả ở nhóm có nhãn tham chiếu duy nhất.

**Quyết định.** Hiệu F1 gần −0,0579 ở seed 1234 là một kết quả quan sát được, nhưng độ lớn và cả chiều tác động chưa lặp lại ổn định trên hai seed kiểm thêm. Hai seed mới cho hiệu trung bình gần 0. Nếu áp dung sai tuyệt đối 0,1 trực tiếp cho các hiệu P/R/F1 của hình, ngay cả hai mô hình có điểm bằng nhau cũng thỏa cả ba cột. Vì vậy giữ kết luận tái hiện một phần và không dùng riêng độ gần của hiệu ablation để nghiệm thu Hình 4a. Dữ liệu hiện tại chưa tách riêng ảnh hưởng của cách chia fold khỏi ảnh hưởng của khởi tạo và lấy mẫu khi fit. [Seed 1](../paper_repro/evidence/figure4/v32-single-view-cv/seed1/summary.json) · [Seed 2](../paper_repro/evidence/figure4/v32-single-view-cv/seed2/summary.json) · [Đối chiếu ba seed theo cùng ID](../paper_repro/evidence/figure4/v32-single-view-cv/across-seeds.json)

### Hình 4a v3.2 · Tần suất dự đoán từng loại giải thích được bao nhiêu chênh lệch F1?

Trên cùng 30 tệp ngoài fit, lấy hai dự đoán Top-1 (hai view và một view) của mỗi ID thành một cặp. Xét mọi cách phân ngẫu nhiên các cặp dự đoán này cho các ID test trong cùng fold, giữ nguyên nhãn thật tại từng ID. Phép hoán vị bảo toàn số dự đoán từng loại của mỗi mô hình và số lần chuyển từ một loại sang loại khác. Điểm kỳ vọng cho một dự đoán loại k là trung bình của 2/(1+L) trên **tất cả** ID trong nhóm sau khi nhân với chỉ báo ID có nhãn k, với L là số nhãn thật của ID. Nhân điểm kỳ vọng này với số lần dự đoán từng loại cho kết quả chính xác, không cần lấy mẫu ngẫu nhiên. Lặp phép tính với nhóm chỉ gồm các ID cùng bệnh hoặc cùng miRNA.

| Seed | Hiệu F1 quan sát, một view trừ hai view | Kỳ vọng nếu hoán vị trong fold | Quan sát trừ kỳ vọng trong fold | Kỳ vọng nếu chỉ hoán vị trong cùng bệnh | Kỳ vọng nếu chỉ hoán vị trong cùng miRNA |
|---|---:|---:|---:|---:|---:|
| 1234 | −0,05610 | −0,05888 | +0,00278 | −0,05259 | −0,05898 |
| 1 | −0,01540 | −0,00523 | −0,01017 | −0,01522 | −0,00498 |
| 2 | +0,02510 | +0,02850 | −0,00341 | +0,02184 | +0,03072 |

Ở seed 1234, bỏ view làm giảm 1.375 lượt dự đoán `target` và 899 lượt `tissue`. Ở seed 2, số lượt tương ứng tăng 810 và 392. Riêng kỳ vọng từ số lượt gọi từng loại ở seed 1234 đã cho hiệu −0,05888, cách mức −0,05790 của hình dưới 0,001. Ở seed 1, giữ thêm cơ cấu dự đoán theo bệnh đưa kỳ vọng từ −0,00523 xuống −0,01522, gần với hiệu thực −0,01540. Trong từng seed, có ít nhất 8.486/8.735 ID thuộc nhóm bệnh có từ hai cặp test trong fold. Cách đối chiếu theo bệnh và theo miRNA được thực hiện riêng.

**Kiểm bằng nhãn fit.** Giữ nguyên số lần mô hình dự đoán mỗi loại trên test, nhưng ước lượng điểm kỳ vọng của từng loại từ 6.289 cặp fit của chính fold, tách khỏi 699 cặp validation và 1.747 cặp test. Nếu dùng tần suất chung, ba hiệu ước lượng lần lượt là −0,06035, −0,00495 và +0,02777. Nếu tính riêng theo bệnh, các giá trị là −0,04908, −0,01525 và +0,02160. Bệnh chưa có trong fit dùng trung bình chung của fit, tương ứng 10, 8 và 16 ID test cho cả năm fold. Đây là đối chứng hồi cứu trên những dự đoán đã có.

**Diễn giải.** Cơ cấu loại dự đoán tái tạo được chiều hiệu ứng ở cả ba seed và phần lớn độ lớn ở seed 1234 và 2. Mỗi mô hình vẫn có F1 cao hơn khi gán dự đoán ngẫu nhiên trong fold: mức vượt là 0,02695–0,04238 ở mô hình hai view và 0,01677–0,04238 ở mô hình một view. Phép kiểm phân biệt phần lợi ích chung của việc ghép đúng dự đoán với ID khỏi chênh lệch giữa hai mô hình. Sự gần nhau với hiệu công bố ở seed 1234 vì vậy là bằng chứng yếu cho tính bổ sung của hai view trên từng cặp. Chưa xác định được yếu tố nào trong quá trình fit làm thay đổi tần suất dự đoán hoặc cách tác giả chấm Hình 4a. [Mã và công thức](../paper_repro/evidence/figure4/check_v32_prediction_mix.py) · [Số đếm và điểm kỳ vọng từng fold](../paper_repro/evidence/figure4/v32-single-view-cv/prediction-mix.json)

### Hình 4a v3.2 · Tách cách chia fold và seed huấn luyện trong phép bỏ view

Hai lượt trước đó đổi đồng thời phân hoạch và seed huấn luyện. Phép kiểm lần này giữ hai tổ hợp cũ (1,1) và (2,2), bổ sung hai tổ hợp chéo (1,2) và (2,1), với thứ tự là seed chia tập rồi seed huấn luyện. Mỗi tổ hợp so mô hình một view với mô hình đủ hai view trên năm fold. Với cùng phân hoạch, cả ID và thứ tự fit, validation, test giữ nguyên. Seed huấn luyện điều khiển khởi tạo, dropout và lấy mẫu khi tính loss. Giữ nguyên tiêu chí F1 validation của R4 để chọn checkpoint. Vì vậy, hiệu của việc đổi seed huấn luyện bao gồm cả thay đổi thời điểm dừng mà nó gây ra. Trong CV theo cặp của R4, sau khi loại cả ID dương fit, validation và test, cả mười fold có cùng 102.646 cặp đủ điều kiện lấy mẫu âm cho loss tồn tại. Cùng seed huấn luyện cho cùng 62.890 cặp âm ở mọi fold. Hai seed huấn luyện dùng chung 38.608 cặp âm. Đã dựng lại đúng thứ tự fit, validation và test bằng hàm chia tập gốc và kiểm hash trọng số khởi tạo hai phân hoạch ở cùng seed huấn luyện, chỉ số fold và cấu hình mô hình.

Chỉ số chính là F1 theo cặp của một view trừ hai view trên đủ 8.735 ID, dùng lại định nghĩa của phép kiểm ba seed. Tính hiệu của thay đổi phân hoạch ở từng seed huấn luyện và chiều ngược lại. Chênh lệch giữa hai hiệu ở điều kiện cố định cho biết tương tác. Báo thêm F1 theo scorer R4 và chênh lệch kỳ vọng khi giữ số lượt dự đoán từng loại trong fold. Hai giá trị của mỗi yếu tố được chọn vì đã cho kết quả trái dấu, nên phép kiểm giải thích hai trường hợp cụ thể. Không quy hai giá trị này thành phân phối của mọi seed.

| Seed chia tập | Seed huấn luyện | F1 theo cặp, hai view | F1 theo cặp, một view | Hiệu F1 theo cặp | Hiệu F1 theo scorer R4 |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0,25198 | 0,23657 | −0,01540 | −0,00651 |
| 1 | 2 | 0,24187 | 0,28301 | +0,04114 | +0,01949 |
| 2 | 1 | 0,25866 | 0,28148 | +0,02283 | +0,03204 |
| 2 | 2 | 0,27419 | 0,29929 | +0,02510 | +0,01435 |

**Đổi riêng seed huấn luyện.** Trên phân hoạch 1, đổi seed huấn luyện từ 1 sang 2 làm hiệu F1 theo cặp tăng 0,05654 và đổi dấu. Mô hình một view tăng 0,04643 còn mô hình hai view giảm 0,01011. Trên phân hoạch 2, cả hai mô hình đều tăng, lần lượt 0,01781 và 0,01554, nên chênh lệch giữa chúng chỉ dịch 0,00227.

**Đổi riêng phân hoạch.** Khi giữ seed huấn luyện 1, đổi phân hoạch từ 1 sang 2 làm hiệu F1 tăng 0,03823 và cũng đổi dấu. Với seed huấn luyện 2, thay đổi tương ứng là −0,01604. Chênh lệch giữa hai tác động có điều kiện là −0,05427, tính bằng hiệu của thay đổi seed huấn luyện ở phân hoạch 2 trừ cùng thay đổi ở phân hoạch 1. Bình quân hai điều kiện cho tác động đổi seed huấn luyện +0,02941 và tác động đổi phân hoạch +0,01109. Tổng của chúng bằng chênh lệch +0,04050 của hai lượt ban đầu. Phân tích này mô tả bốn tổ hợp cụ thể. Nó không ước lượng tỷ lệ phương sai do mỗi yếu tố.

**Kiểm theo cơ cấu loại dự đoán.** Kỳ vọng chênh lệch F1 khi hoán vị cặp dự đoán trong fold là −0,00523, +0,03159, +0,00348 và +0,02850 theo thứ tự bốn hàng. Kỳ vọng có cùng dấu với hiệu thực ở cả bốn hàng. Ở tổ hợp chia 2, huấn luyện 1, nó chỉ giải thích +0,00348 trong hiệu thực +0,02283. Tương tác tính từ kỳ vọng này là −0,01180, còn tương tác quan sát là −0,05427. Chỉ đếm số dự đoán từng loại chưa đủ để giải thích toàn bộ độ nhạy giữa hai yếu tố.

**Quyết định.** Tại tổ hợp (1,1), thay riêng phân hoạch hoặc thay riêng seed huấn luyện đều có thể đảo chiều tác động của việc bỏ view. Ba trong bốn tổ hợp cho hiệu dương bằng cả hai cách chấm, trong khi Hình 4a công bố hiệu −0,05790. Giữ trạng thái tái hiện một phần. Kết quả bác bỏ cách diễn giải rằng một trong hai yếu tố là nguyên nhân duy nhất cho hai lượt đã chọn trong R4. Khởi tạo, dropout, lấy mẫu và chọn checkpoint vẫn đi cùng nhau trong yếu tố huấn luyện. Có thể chạy lại hai tổ hợp chéo bằng `compare_v32_single_view.py --seed 1 --fit-seed 2` và lệnh đảo hai seed. [Đối chiếu bốn tổ hợp](../paper_repro/evidence/figure4/v32-single-view-cv/crossed-seeds.json) · [Mã kiểm](../paper_repro/evidence/figure4/check_v32_crossed_seeds.py)

### Hình 4a v3.2 · Vai trò của thời điểm chọn checkpoint ở phân hoạch 1

Trên phân hoạch 1, đổi seed huấn luyện từng làm hiệu F1 theo cặp của một view trừ hai view chuyển từ −0,01540 sang +0,04114. Để tách ảnh hưởng của thời điểm chấm khỏi thay đổi quỹ đạo huấn luyện, giữ nguyên năm fold, cả hai cấu hình và seed huấn luyện 1 và 2. Lưu dự đoán tại mọi mốc validation từ bước 10 đến 100, cách 10 bước. Đây là khoảng cả bốn lượt trong mỗi fold đều đã trải qua theo quy tắc dừng sớm ban đầu. Từng lượt chạy lại đến ít nhất bước 100 và đến cả checkpoint được chọn trong lượt cũ nếu nó muộn hơn. Kiểm ma trận xác suất test của checkpoint cũ bằng đối chiếu từng phần tử trước khi dùng quỹ đạo.

Chỉ số chính là hiệu F1 theo cặp ở cùng một bước cho cả bốn mô hình trong từng fold. Bước chung tối đa hóa trung bình đều F1 validation theo scorer R4 của cả bốn mô hình trên lưới 10–100, chọn mốc sớm nhất khi hòa. Các phép đối chiếu dùng cùng lưới gồm cho mỗi mô hình tự chọn, buộc hai kiến trúc trong từng seed dùng cùng bước, và cố định một bước cho cả hai seed lẫn năm fold. Ghi đủ mười mốc cố định, không chọn mốc theo điểm test. Giữ kết quả chọn riêng ban đầu có giới hạn 650 bước để đo ảnh hưởng khi thu ngắn khoảng lựa chọn.

| Cách chọn bước trong từng fold | Hiệu F1 khi bỏ view, seed huấn luyện 1 | Hiệu F1 khi bỏ view, seed huấn luyện 2 | Hiệu ở seed 2 trừ hiệu ở seed 1 |
|---|---:|---:|---:|
| Validation riêng như lượt gốc, tối đa 650 bước | −0,01540 | +0,04114 | +0,05654 |
| Validation riêng, cùng giới hạn 100 bước | +0,00198 | +0,00872 | +0,00674 |
| Validation chọn chung cho hai kiến trúc trong từng seed, giới hạn 100 bước | +0,02969 | +0,02633 | −0,00336 |
| Validation chọn chung cho hai kiến trúc và cả hai seed, giới hạn 100 bước | +0,03636 | +0,03213 | −0,00423 |

Trong 20 quỹ đạo, 18 checkpoint gốc nằm trong 100 bước đầu. Khi chỉ rút ngắn khoảng được chọn, cả 18 lượt này chọn lại đúng bước và cho đúng dự đoán ban đầu. Hai lượt thay đổi đều nằm ở phía có lợi cho độ chênh giữa hai seed trong phép đo gốc:

- **Seed 1, fold 2, mô hình hai view.** Mốc gốc 600 cho F1 test 0,26543, còn mốc 40 do validation chọn trên lưới ngắn cho 0,17852. Mô hình một view vẫn ở bước 50 với F1 0,18241. Đổi khoảng được chọn làm hiệu trong fold chuyển từ −0,08302 thành +0,00389.
- **Seed 2, fold 1, mô hình một view.** Mốc gốc 480 cho F1 test 0,33791, còn mốc 100 trên lưới ngắn cho 0,17579. Mô hình hai view vẫn ở bước 80 với F1 0,18061. Hiệu trong fold chuyển từ +0,15730 thành −0,00482.

Hai thay đổi này cộng lại làm độ chênh giữa hai seed giảm **0,04981**, tương đương 88,1% độ chênh 0,05654 của phép đo gốc. Đây là phân rã số học trên phân hoạch 1 với hai quỹ đạo đã biết. Khi ép cả bốn mô hình chấm cùng bước, validation chọn 40, 80, 40, 20 và 20 lần lượt cho fold 0–4. Hiệu một view trừ hai view dương ở trung bình năm fold cho cả hai seed theo quy tắc này. Nếu cố định một bước cho mọi fold, dao động vẫn hiện diện. Ở bước 10 hai hiệu là −0,00305 và +0,02221. Ở bước 50 là −0,00044 và −0,00082. Ở bước 100 là +0,00729 và −0,00318. Cả mười mốc cách nhau 10 bước đều đã được chấm.

**Quyết định.** Hai checkpoint muộn giải thích phần lớn độ chênh giữa hai seed quan sát ở phân hoạch 1. Ở cùng thời điểm, ảnh hưởng của seed huấn luyện vẫn đo được và dấu của hiệu có thể thay đổi theo bước. Dữ liệu này chưa xác định quy tắc dừng gốc của tác giả hoặc tác động riêng của khởi tạo, dropout và lấy mẫu. Giữ kết luận tái hiện một phần. Đây là phép chẩn đoán hồi cứu trên cùng quỹ đạo R4, không phải căn cứ để đổi giới hạn huấn luyện sang 100 bước nhằm khớp Hình 4a. [Mã truy checkpoint](../paper_repro/evidence/figure4/check_v32_checkpoint_times.py) · [Hai mươi quỹ đạo và kết quả từng mốc](../paper_repro/evidence/figure4/v32-single-view-cv/split1-checkpoint-times/summary.json)

### Hình 4a v3.2 · So lại seed 1234 trên toàn bộ thời gian quan sát chung

Trang 13 của bản xuất bản cho biết tác giả dùng Adam và dừng sớm theo kết quả validation. Đoạn này không nêu chỉ số validation, tần suất đánh giá, patience, hay chọn riêng checkpoint cho từng cấu hình ablation. Lịch năm epoch ở trang 12 mô tả cập nhật cạnh đồ thị. Trong phép kiểm này các tham số của R4 vẫn là giả định của bản tái lập độc lập. [Bản xuất bản, trang 12–13](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=13)

Giữ phân hoạch và seed huấn luyện 1234. Chạy lại đủ năm fold của cả hai cấu hình đến khi R4 dừng, ghi mọi lần đánh giá validation cách nhau 10 bước cùng dự đoán test tương ứng. Xét ba cách chấm trên quỹ đạo thực có. Đầu tiên dùng checkpoint riêng của mỗi mô hình như trước. Kế đến giới hạn cả hai vào những bước cả hai thực sự đã đi qua trong từng fold, vẫn cho chọn riêng checkpoint. Cuối cùng chọn một bước chung cho hai mô hình bằng trung bình F1 validation của chúng. Phép so chính dùng scorer R4 trên validation. Phép nhạy cảm dùng F1 theo cặp trên validation. Mọi trường hợp hòa lấy mốc sớm nhất. Với các quy tắc dựa trên validation, chỉ chấm test sau khi đã chọn checkpoint. Báo thêm tất cả các thời điểm cố định mà cả mười quỹ đạo đều đạt tới. Seed 1234 được chọn vì kết quả cũ gần Hình 4a, nên đây là truy nguyên một trường hợp đã biết.

Mỗi fold có 6.289 cặp huấn luyện, 699 cặp validation và 1.747 cặp test. Mỗi cặp trong 8.735 cặp test xuất hiện đúng một lần qua năm fold. Ở checkpoint gốc của cả mười lượt, xác suất dự đoán khớp từng bit với bản lưu trước. Bảng dưới ghi F1 test tính trên từng cặp rồi lấy trung bình. Hàng Hình 4a ghi số in để đối chiếu, cách gộp gốc của tác giả vẫn chưa xác định.

| Quy tắc | Hai view | Bỏ DV | Hiệu bỏ DV trừ hai view |
|---|---:|---:|---:|
| Hình 4a v3.2 | 0,56780 | 0,50990 | −0,05790 |
| Validation R4 chọn riêng trên toàn bộ quỹ đạo | 0,26965 | 0,21355 | −0,05610 |
| Validation R4 chọn chung một bước trong mỗi fold | 0,26664 | 0,20661 | −0,06003 |
| Validation F1 theo cặp chọn chung một bước trong mỗi fold | 0,28305 | 0,21488 | −0,06816 |

Các bước chung mà validation R4 chọn cho fold 0 đến 4 lần lượt là 30, 50, 110, 380 và 10. Hiệu F1 lệch số in 0,00213. Nếu ấn định cùng một bước cho cả năm fold, hiệu là −0,05885 ở bước 10 nhưng thành +0,00182 ở bước 70. Vì seed được chọn sau khi đã thấy hiệu gần số in, sự trùng khớp về độ giảm ở đây chỉ có giá trị truy nguyên.

**Cận trên từ dự đoán test đã lưu.** Cho phép nhìn nhãn test và lấy checkpoint tốt nhất riêng cho từng mô hình ở từng fold. Trên toàn bộ 269 checkpoint đã quan sát, F1 trung bình tối đa là **0,29772** cho hai view và **0,25213** khi bỏ DV. Hai khoảng cách tới F1 công bố lần lượt là 0,27008 và 0,25777, đều vượt dung sai 0,1. Đây là cận trên hồi cứu cho hai quỹ đạo theo từng fold với scorer F1 theo cặp.

Nếu buộc hai mô hình dùng cùng bước trong từng fold, có 920.205 tổ hợp. Cả 920.205 đều nằm trong dung sai 0,1 cho cả ba **hiệu** P/R/F1, nhưng không tổ hợp nào đạt dung sai đó cho cả sáu **giá trị tuyệt đối**. Sai số lớn nhất trong sáu ô ít nhất là 0,29033. Có 262 tổ hợp khớp riêng hiệu F1 trong biên làm tròn của hai ô bốn chữ số thập phân. Không tổ hợp nào khớp đồng thời ba hiệu trong biên làm tròn. Phép tính lại bằng scikit-learn trên từng checkpoint và duyệt tổ hợp bằng số thực xác nhận hai cận F1, các sai số cực tiểu và số tổ hợp trong dung sai 0,1.

**Quyết định nghiên cứu.** Dừng khảo sát thời điểm chọn checkpoint cho seed 1234 trên quỹ đạo và scorer này. Kết quả giải thích được vì sao có thể thu được mức giảm F1 gần Hình 4a mà cả hai mức F1 tuyệt đối vẫn thấp. Trạng thái Hình 4a v3.2 tiếp tục là tái hiện một phần. [Kết quả theo fold, checkpoint và cận trên](../paper_repro/evidence/figure4/v32-single-view-cv/seed1234-checkpoint-times/summary.json) · [Mã chấm](../paper_repro/evidence/figure4/score_v32_anchor_times.py)

### Hình 4a v3.2 · Mẫu số 7.855 cặp và số cặp tối thiểu phải loại

Câu hỏi là liệu thu tập test R4 từ 8.735 xuống 7.855 cặp, như số ID phân biệt đã chấm ở K*, có thể giải thích sáu số P/R/F1 của hai cấu hình hay không. Giữ nguyên năm fold R4, seed 1234, Top-1 và cách chấm từng cặp. Hai cấu hình dùng cùng tập con. Đã so khớp hai từ điển miRNA và bệnh, sắp lại năm kênh theo tên rồi kiểm toàn bộ tensor nhãn giữa R4 và bộ dữ liệu dùng để đối chiếu K*. Khi lấy đúng 7.855 ID K* và dùng checkpoint chung do validation R4 chọn trong từng fold, F1 gộp theo cặp là **0,26670** cho mô hình đầy đủ và **0,20791** khi bỏ DV. Hai số in là 0,5678 và 0,5099.

Nếu cho chọn *bất kỳ* 7.855 cặp và chọn checkpoint tốt nhất riêng cho từng cấu hình trong mỗi fold sau khi nhìn test, cận trên F1 lần lượt là **0,33107 / 0,28037** khi mỗi cặp có trọng số bằng nhau. Khi năm fold có trọng số bằng nhau dù số cặp còn lại khác nhau, cận lần lượt là **0,37938 / 0,32699**. Cả hai cách gộp đều dưới biên yêu cầu **0,46775 / 0,40985**, đã nới thêm nửa đơn vị làm tròn. Các cận dùng tổng đóng góp F1 tối đa của từng fold trên toàn bộ checkpoint. Nếu fold mất d cặp thì tổng đó chia cho (1.747 − d) chặn F1 của fold. Tổng năm cận là hàm lồi của số cặp bỏ, đạt cực đại ở một cách dồn cả 880 lượt bỏ vào một fold. Quy hoạch động độc lập cho cùng hai cận.

| Checkpoint trong từng fold | Giữ nhiều nhất để cả sáu ô vào dung sai 0,1 | Phải bỏ ít nhất trên 8.735 cặp |
|---|---:|---:|
| Validation R4 chọn chung cho hai cấu hình | 4.403 | 4.332 |
| Validation R4 chọn riêng theo lượt gốc | 4.551 | 4.184 |
| Cho phép chọn riêng bất kỳ checkpoint nào đã ghi, dùng cả nhãn test | 5.373 | 3.362 |

Ba hàng của bảng cho trọng số bằng nhau cho từng cặp còn lại. Để chứng minh số giữ tối đa, giữ mọi cặp mà ít nhất một cấu hình đoán trúng rồi bổ sung các cặp cả hai đều trượt. Chấm lại từng tập con bằng scikit-learn xác nhận cả sáu ô đạt dung sai. Nếu giữ thêm một cặp thì ngay cả giữ nguyên toàn bộ tổng đóng góp F1 khi bỏ DV cũng không đủ đạt biên dưới. Ở hàng cuối tổng đó đã tối đa qua mọi checkpoint đã ghi cho từng fold. Các tập con dựng bằng nhãn test chứng minh tính khả thi về số học. Chưa có hiện vật cho thấy tác giả dùng các tập con đó.

**Quyết định.** Khép giả thuyết rằng chỉ cần loại 880 cặp trong khi giữ dự đoán R4 và cách chấm Top-1 theo cặp là đủ để giải thích Hình 4a v3.2 ở seed 1234. Cận 3.362 cặp chỉ áp dụng khi gộp đều theo cặp. [Mã kiểm](../paper_repro/evidence/figure4/check_v32_shared_subset.py) · [Điểm trên ID K*, cận và tập con đạt cận](../paper_repro/evidence/figure4/v32-single-view-cv/seed1234-checkpoint-times/shared-subset.json)

### Hình 4a v3.2 · Lấy lại Top-1 trên bốn trong năm loại

Trang 14 của bản xuất bản mô tả chọn loại điểm cao nhất trong bốn loại cho mỗi cặp. Tensor R4 v3.2 có năm loại. Phép kiểm chính giữ bốn loại có trong release v2.0 (genetics, epigenetics, circulation, target) và bỏ tissue ở bước chấm. Hai cấu hình dùng cùng ID, cùng nhãn và checkpoint đã chọn bằng validation năm loại. Đọc lại xác suất để tìm loại đứng đầu trong bốn kênh còn lại. Trên seed chia/fit 1234/1234, có 6.342 cặp còn ít nhất một nhãn thật. Trong số đó, Top-1 thay đổi ở 1.073 cặp của mô hình đầy đủ và 439 cặp của mô hình bỏ DV. [Bản xuất bản, trang 14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=14)

| Quy tắc chấm trên 6.342 cặp, trung bình đều năm fold | Đầy đủ P/R/F1 | Bỏ DV P/R/F1 |
|---|---|---|
| Hình 4a v3.2, số in làm mốc | 0,60050 / 0,52530 / 0,56780 | 0,53920 / 0,47130 / 0,50990 |
| Scorer R4, P là tỷ lệ trúng và R là trung bình recall theo loại | 0,40219 / 0,31277 / 0,33838 | 0,31760 / 0,32432 / 0,32004 |
| P/R/F1 theo từng cặp | 0,40219 / 0,34119 / 0,35957 | 0,31760 / 0,26691 / 0,28200 |

**Kiểm độ nhạy.** Lần lượt bỏ từng loại trong năm loại. Với mỗi lựa chọn, áp dụng hai quy tắc giữ cặp (còn ít nhất một nhãn trong bốn loại, hoặc loại mọi cặp có nhãn thứ năm bị bỏ); bốn scorer (R4, theo cặp, micro, macro theo loại); hai thứ tự gộp (tính trên toàn bộ dự đoán ngoài fit, hoặc tính từng fold rồi lấy trung bình đều). Có năm tổ hợp seed chia/fit đã lưu là 1234/1234, 1/1, 2/2, 1/2 và 2/1. Các phép so dùng lại dữ liệu và checkpoint. Mọi argmax được chấm đều có loại đứng đầu duy nhất. Kiểm độc lập bằng số đếm xác nhận 880 bộ ba P/R/F1, gồm các đối chứng giữ đủ năm loại.

**Kết quả.** Trong 400 cách đối chiếu bốn loại, không cách nào đưa sáu số vào dung sai 0,1, kể cả nới 0,00005 cho làm tròn. F1 cao nhất quan sát riêng cho từng cấu hình là **0,37661** và **0,38412**, dưới hai biên **0,46775** và **0,40985**. Trong 80 cách bỏ tissue, sai số lớn nhất trên sáu ô thấp nhất là 0,21097. Trên toàn bộ 400 cách, giá trị thấp nhất là 0,20603 (bỏ target, loại mọi cặp mang target, giữ 4.738 cặp, seed 2/2, chấm theo cặp rồi gộp toàn bộ). Đây là so sánh hồi cứu trên các checkpoint đã fit năm loại. Nó khép giả thuyết chỉ cần đổi từ năm sang bốn kênh ở bước chấm theo các quy tắc vừa xét. Việc giới hạn bốn loại ngay từ khi lập tập fit vẫn là câu hỏi khác. [Mã kiểm](../paper_repro/evidence/figure4/check_v32_four_types.py) · [Điểm từng cấu hình và quy tắc gộp](../paper_repro/evidence/figure4/v32-single-view-cv/four-type-scoring.json)

### Hình 4a v3.2 · Học bốn loại ngay từ tập fit

Phép thử giữ phân hoạch R4 seed 1234 của 8.735 cặp. Trong từng tập fit, validation và test, bỏ kênh tissue rồi giữ đúng những cặp còn ít nhất một trong bốn nhãn genetics, epigenetics, circulation và target. Như vậy hai mô hình được so trên cùng các ID test như phép chấm bốn loại ở mục trước. Mô hình đối chứng đã học năm loại, chỉ bỏ kênh khi tìm Top-1. Mô hình thử nghiệm có bốn đầu ra ngay từ khi khởi tạo, học lại trọng số loại từ tập fit, dựng lại GIP và cạnh liên kết từ các cặp fit còn lại. Giữ hai ma trận tương đồng thứ hai, kiến trúc còn lại, optimizer, phân hoạch và quy tắc dừng theo validation của R4. Bỏ tissue làm thay đổi đồng thời đầu ra, đầu vào đồ thị, mẫu huấn luyện và checkpoint được chọn.

Cả 2.393 cặp chỉ mang tissue được loại khỏi danh sách lấy mẫu âm cho loss tồn tại. Qua cả năm fold, danh sách ứng viên âm chỉ còn 102.646 cặp chưa ghi nhận trong tensor gốc. Riêng fold 0 lấy 45.810 mẫu từ danh sách đó, có 4.581 cặp fit, 496 cặp validation và 1.265 cặp test. Loss đối chiếu giữa miRNA và bệnh của R4 vẫn dùng phần bù của ma trận liên kết fit làm nền so sánh, gồm cả cặp giữ lại cho test và cặp chỉ mang tissue. Các giả định này xác định phạm vi của phép tái lập độc lập. [Đường huấn luyện R4](../faithful_repro/code/faithful_r4.py) · [Phép chạy bốn loại](../paper_repro/evidence/figure4/fit_v32_four_types.py)

| Cấu hình và cách chấm | Mô hình đầy đủ P/R/F1 | Bỏ DV P/R/F1 |
|---|---|---|
| Hình 4a công bố | 0,60050 / 0,52530 / 0,56780 | 0,53920 / 0,47130 / 0,50990 |
| Học năm loại, chấm bốn loại theo từng cặp | 0,40219 / 0,34119 / 0,35957 | 0,31760 / 0,26691 / 0,28200 |
| Học bốn loại, chấm theo từng cặp | 0,41552 / 0,35174 / 0,37096 | 0,32737 / 0,27828 / 0,29287 |
| Học bốn loại, chấm theo scorer R4 | 0,41552 / 0,30428 / 0,34324 | 0,32737 / 0,33682 / 0,33127 |

Mỗi cấu hình có đúng một dự đoán ngoài fit cho từng ID trong 6.342 cặp. Các điểm thực nghiệm trong bảng là trung bình đều của năm fold. Với F1 theo cặp, học bốn loại làm điểm tăng 0,01139 ở mô hình đầy đủ và 0,01086 khi bỏ DV. Tắt DV làm F1 giảm 0,07810 so với mức giảm 0,05790 trên hình. F1 tuyệt đối vẫn lệch 0,19684 và 0,21703. Cách chấm R4 cho mức giảm 0,01196. Fold 0 riêng lẻ cho F1 theo cặp 0,46988 ở mô hình đầy đủ, vừa vượt biên 0,46775. Mở rộng sang bốn fold còn lại cho thấy dùng riêng fold này sẽ đánh giá quá cao mức tái hiện.

**Đối chứng tần suất.** Chọn một loại duy nhất theo số nhãn trong tập fit, độc lập cho từng fold. Cả năm fold đều chọn target. Cùng một dự đoán hằng cho P/R/F1 theo cặp là 0,63026 / 0,53654 / 0,56521, trong dung sai cho cả sáu số của hai hàng trong hình. F1 chỉ lệch 0,00259 so với mô hình đầy đủ công bố. Dự đoán này có recall bằng 0 ở ba loại còn lại và không thể tạo ra mức giảm khi bỏ DV. Điều này cho thấy dung sai tuyệt đối có thể chấp nhận cả đối chứng khi gộp điểm theo cặp trên tập bốn loại.

**Quyết định.** Ở seed 1234 với dữ liệu, cách lập đồ thị và quy tắc dừng nêu trên, việc giới hạn bốn loại ngay từ đầu vẫn chưa đưa hai hàng Hình 4a v3.2 vào dung sai. Giữ trạng thái tái hiện một phần. [Dự đoán theo fold và kết quả hai cấu hình](../paper_repro/evidence/figure4/v32-single-view-cv/four-type-fit/summary.json)

### Hình 4a v3.2 · Loại nào làm F1 giảm khi bỏ DV sau khi học bốn loại?

Giữ nguyên dự đoán ngoài fit của R4 bốn loại, seed 1234 và 6.342 ID. Mỗi dự đoán đúng đóng góp 2/(1 + số nhãn thật của cặp) vào tổng F1 theo cặp của loại được gọi. Chia theo số cặp của từng fold rồi lấy trung bình đều năm fold. Số đếm dưới đây cộng qua các fold, còn cột cuối là đóng góp vào hiệu F1 bỏ DV trừ đầy đủ.

| Loại | Cặp mang nhãn thật | Dự đoán đầy đủ / bỏ DV | Đúng đầy đủ / bỏ DV | Đóng góp vào hiệu F1 |
|---|---:|---:|---:|---:|
| genetics | 1.155 | 316 / 361 | 56 / 99 | +0,00422 |
| epigenetics | 403 | 1.430 / 2.195 | 137 / 235 | +0,01145 |
| circulation | 2.293 | 2.655 / 3.141 | 1.136 / 1.321 | +0,02737 |
| target | 3.997 | 1.941 / 645 | 1.312 / 422 | −0,12114 |

Các cặp đa nhãn xuất hiện trong nhiều mẫu số nhãn thật. Mỗi cấu hình chỉ gọi một loại cho mỗi cặp. Bỏ DV mất 890 lượt đúng ở target, thêm 326 lượt đúng ở ba loại kia, ròng mất 564. Hiệu F1 là −0,07810. Bốn fold mang dấu âm và fold 3 mang dấu dương (+0,05974). Macro-recall tăng từ 0,30428 lên 0,33682 vì chỉ số này cho bốn loại trọng số bằng nhau.

**Kiểm vai trò của bệnh.** Trong từng fold và từng bệnh, hoán vị đồng thời hai dự đoán giữa các cặp, bảo toàn số lần từng cấu hình gọi mỗi loại cho bệnh đó. Tính kỳ vọng chính xác từ các bảng đếm. Có 6.108 cặp trong nhóm có ít nhất hai cặp. Kỳ vọng F1 đầy đủ và bỏ DV lần lượt là 0,36931 và 0,29116, cho hiệu −0,07815 (quan sát −0,07810). Nếu chỉ giữ tần suất theo fold, hiệu kỳ vọng là −0,08319. Tách riêng một phép kiểm dùng tập fit: với mỗi dự đoán test, thay điểm trúng thực tế bằng đóng góp F1 trung bình của loại được gọi cho cùng bệnh trong tập fit. Có 20 cặp gặp bệnh vắng trong fit, dùng trung bình toàn fit. Ước lượng hiệu từ các tần suất fit là −0,07818. Phép tính này vẫn dùng loại do từng mô hình dự đoán trên test. Kiểm độc lập từ từng ID cho cùng kết quả.

**Diễn giải.** Lợi thế F1 theo cặp của mô hình đầy đủ tập trung ở target. Phân bố loại dự đoán theo bệnh đã cho hiệu gần bằng hiệu quan sát dù bỏ ghép dự đoán với từng miRNA trong bệnh khi tính kỳ vọng. Chênh lệch tổng hợp vì vậy chưa chứng minh DV nhận diện cơ chế tốt hơn trên từng cặp. Số đếm thuộc R4 độc lập. Phân bố đúng/sai theo loại của tác giả vẫn chưa xác định. [Mã kiểm](../paper_repro/evidence/figure4/check_v32_four_type_counts.py) · [Kết quả từng fold, loại và chuyển đổi Top-1](../paper_repro/evidence/figure4/v32-single-view-cv/four-type-fit/type-counts.json)

### Hình 4a v3.2 · Xếp hạng miRNA trong cùng bệnh trên dự đoán bốn loại

Dùng xác suất của cả bốn kênh từ mười checkpoint R4, seed 1234. Với từng loại trong từng fold, chọn một cặp test có ghi nhận loại đó rồi so điểm với mọi cặp test cùng bệnh có ít nhất một nhãn thuộc bốn loại nhưng chưa ghi nhận loại đang xét. Chỉ giữ cặp có ít nhất một đối chứng. Cặp đa nhãn có thể là cặp được ghi nhận ở nhiều hàng. Mỗi cặp được ghi nhận có cùng trọng số trong fold, sau đó lấy trung bình đều năm fold. Điểm hòa nhận ½. Một điểm chỉ phụ thuộc bệnh luôn đạt 0,5 trong phép so này. Các cặp chưa ghi nhận một loại vẫn có thể là liên kết thật chưa được ghi vào HMDD.

| Loại | Cặp ghi nhận đủ đối chứng | Số so sánh cùng bệnh | Mô hình đầy đủ | Bỏ DV | Tần suất theo miRNA từ fit |
|---|---:|---:|---:|---:|---:|
| genetics | 1.110 | 19.490 | 0,51030 | 0,59922 | 0,64488 |
| epigenetics | 388 | 9.505 | 0,52214 | 0,59720 | 0,72250 |
| circulation | 1.922 | 22.332 | 0,51332 | 0,50779 | 0,61381 |
| target | 3.529 | 19.299 | 0,52464 | 0,44448 | 0,58557 |

Đối chứng lấy tỷ lệ các cặp fit của từng miRNA mang loại đang xét. Với 33 ID test có miRNA vắng trong fit của fold, dùng tỷ lệ toàn tập fit của fold đó. Đối chứng đạt điểm cao hơn cả hai mô hình ở cả bốn loại theo cách gộp trong bảng. Phép tính độc lập bằng tổng hạng trung bình xác nhận số cặp và ba cách gộp (đều theo bệnh, theo cặp có ghi nhận, hoặc theo từng so sánh) cho cả 60 tổ hợp loại, fold và nguồn điểm.

**Diễn giải.** Ở target, mô hình đầy đủ cao hơn bỏ DV 0,08016 và cao hơn ở cả năm fold. Khi cho mỗi bệnh cùng trọng số, hai điểm là 0,52576 và 0,46749. Ở genetics và epigenetics, mô hình bỏ DV cao hơn ở cả năm fold. Ở circulation, chênh lệch nhỏ (+0,00553 cho mô hình đầy đủ) và đổi dấu khi cho mỗi bệnh cùng trọng số. Hiệu F1 tổng hợp ở mục trước gần như giữ nguyên khi phân lại dự đoán trong từng bệnh. Phép kiểm bằng điểm liên tục ở đây cho thấy hai cấu hình vẫn khác nhau về thứ tự của miRNA trong cùng bệnh, với hướng thay đổi phụ thuộc loại. Đây là chẩn đoán cho R4 trên các cặp test có đối chứng. Hình 4a chỉ công bố chỉ số Top-1 tổng hợp, do đó phép kiểm này chưa xác định cách chấm của tác giả. [Mã kiểm](../paper_repro/evidence/figure4/check_v32_four_type_ranks.py) · [Số liệu từng fold, loại và cách gộp](../paper_repro/evidence/figure4/v32-single-view-cv/four-type-fit/within-disease-ranks.json)

### Hình 4a v3.2 · Xếp hạng target giữa các miRNA cùng bệnh và cùng tỷ lệ target trong fit

Mục trước cho thấy mô hình đầy đủ xếp hạng target cao hơn khi bỏ DV trên các so sánh trong cùng bệnh, trong khi đối chứng tần suất theo miRNA đạt điểm cao hơn cả hai mô hình. Để tách vai trò của tần suất đã quan sát, với mỗi miRNA đếm số cặp fit có nhãn target và tổng số cặp fit mà miRNA tham gia. Ghép các cặp test trong cùng fold và cùng bệnh theo tỷ lệ của hai số đếm đó. Một cặp mang nhãn target được so với các cặp mang nhãn thuộc bốn loại nhưng chưa ghi nhận target. Các hàng có điều kiện lịch sử chỉ xét miRNA đã có mặt trong fit ở cả hai phía. Mỗi cặp ghi nhận target đủ đối chứng có trọng số bằng nhau trong fold, sau đó lấy trung bình đều năm fold. Hòa điểm được ½.

| Điều kiện trên hai miRNA | ID target đủ đối chứng | Lượt so sánh | Đầy đủ | Bỏ DV | Hiệu đầy đủ trừ bỏ DV | Khoảng bootstrap 95% theo bệnh |
|---|---:|---:|---:|---:|---:|---:|
| Cùng bệnh | 3.529 | 19.299 | 0,52464 | 0,44448 | +0,08016 | [0,04689; 0,11073] |
| Cùng bệnh, cả hai có trong fit | 3.512 | 18.919 | 0,52205 | 0,44580 | +0,07626 | [0,04416; 0,10680] |
| Tỷ lệ lệch tối đa 5 điểm phần trăm | 1.754 | 2.913 | 0,51940 | 0,44011 | +0,07928 | [0,03571; 0,12351] |
| Cùng tỷ lệ chính xác | 321 | 349 | 0,53274 | 0,45445 | +0,07829 | [−0,02649; 0,16733] |
| Cùng cả tử số và mẫu số | 80 | 81 | 0,54614 | 0,41569 | +0,13046 | [0,03510; 0,26159] |

Với ngưỡng 5 điểm phần trăm, hiệu dương ở cả năm fold. Nếu lấy đúng 1.754 ID target ấy nhưng so với mọi đối chứng cùng bệnh, hiệu là +0,09315. Với tỷ lệ bằng nhau chính xác, hiệu dương ở ba trong năm fold. Trên đúng 321 ID này, nếu bỏ điều kiện ghép lịch sử thì hiệu chỉ +0,01111. Loại cả các tỷ lệ bằng 0 hoặc 1 còn 288 ID và 311 so sánh, cho hiệu +0,05407 với khoảng [−0,04613; 0,13995]. Hàng cùng tử số và mẫu số chỉ còn 80 ID ở 29 bệnh, so với 3.529 ID ở 156 bệnh ban đầu. Việc siết điều kiện thay cả tập ID lẫn tập đối chứng, nên các hiệu giữa các hàng không đo tác động nhân quả của tần suất.

Khoảng mô tả dùng 5.000 lượt lấy mẫu lại các bệnh có so sánh hợp lệ cho từng điều kiện, có hoàn lại. Mỗi lượt dùng cùng trọng số bệnh cho hai mô hình và cả năm fold, giữ nguyên checkpoint và dự đoán. Các khoảng chưa tính biến thiên do huấn luyện lại, đổi seed hoặc do miRNA lặp giữa nhiều bệnh. Đối chiếu độc lập bằng phân số chính xác và duyệt từng cặp xác nhận số so sánh, điểm, kết quả trên cùng ID và các khoảng theo bệnh.

**Quyết định.** Trong R4 seed 1234, lợi thế xếp hạng target còn quan sát được khi lịch sử lệch tối đa 5 điểm phần trăm. Ghép bằng nhau chính xác chỉ giữ khoảng 9,1% ID target có đối chứng ban đầu và khoảng theo bệnh còn chứa 0. Do đó chưa đủ căn cứ để khẳng định lợi thế độc lập với lịch sử miRNA. Đây là kết quả trên chỉ số xếp hạng nội bộ, chưa xác nhận cách tính Top-1 của Hình 4a. [Mã kiểm](../paper_repro/evidence/figure4/check_v32_target_history.py) · [Số liệu và cận theo từng điều kiện](../paper_repro/evidence/figure4/v32-single-view-cv/four-type-fit/within-disease-target-history.json)

### Hình 4a · Sáu số Top-1 precision có thể dùng chung mẫu số nào?

Giả sử mỗi mô hình đoán đúng hoặc sai đúng một lần trên từng cặp, dùng cùng N cặp cho sáu cấu hình, sau đó lấy tổng số trúng chia N. Với số in p có bốn chữ số thập phân, đoạn [N(p − 0,00005), N(p + 0,00005)] phải chứa một số nguyên cho từng hàng. Cho phép cả hai đầu mút để kiểm theo hướng có lợi cho giả thuyết. Lấy trung bình đều các fold bằng kích thước cũng dẫn đến điều kiện này. Đây là phép kiểm riêng precision ở độ chính xác công bố. Các số trúng thỏa điều kiện là chứng cứ số học, chưa xác định fold hay số trúng thực của tác giả.

| Phiên bản và số cặp chấm | Số hàng precision có thể in đúng, trên sáu hàng |
|---|---:|
| v2.0 · C1, 1.340 | 2 |
| v2.0 · toàn bộ 1.498 cặp có loại | 2 |
| v3.2 · bốn loại theo bộ chia release, 5.705 | 6 |
| v3.2 · toàn bộ 6.342 cặp có một trong bốn loại | 2 |
| v3.2 · tập K*/T*, 7.855 | 3 |
| v3.2 · toàn bộ 8.735 cặp có loại | 6 |

**v2.0.** Mẫu số chung nhỏ nhất là 3.800 (sáu số trúng 2.144, 2.060, 2.021, 2.086, 1.971, 1.924). Như vậy không một tập con nào của 1.498 cặp được chấm một lần và gộp theo cặp có thể sinh cả sáu số precision. Nếu mỗi lượt đều dùng lại trọn 1.498 cặp với trọng số bằng nhau, số lượt nhỏ nhất cho lưới số trúng phù hợp là 5. Điều này chưa chứng minh bài đã chạy năm lượt độc lập.

**Kiểm ngoại lệ khi gộp theo fold.** Chia 1.498 cặp thành 300/300/300/299/299 và cho năm fold trọng số bằng nhau thì cả sáu precision đều khả thi về mặt số đếm khi xét từng mô hình. Duyệt toàn bộ tổng số trúng của ba fold lớn và hai fold nhỏ. Với tổng cố định, phân số trúng đều nhất giữa các fold cùng cỡ đạt biên độ precision nhỏ nhất. Để in 0,5063 khi bỏ DV, precision giữa fold cao nhất và thấp nhất phải cách ít nhất 0,30563. Số trúng 116/115/115/206/206 theo thứ tự năm fold đạt cận. Lượt tái lập độc lập seed 1234 đã lưu có biên độ 0,07000. Tương tự, bỏ HGCN cần ít nhất 0,24538 (đã lưu 0,17498) và bỏ AVF cần 0,15213 (đã lưu 0,11193). Điều kiện này có thể đối chiếu với điểm từng fold nếu có thêm hiện vật.

**v3.2.** Mẫu số chung nhỏ nhất là 3.537. Có 564 mẫu số khả thi từ 1 đến 8.735, bao gồm cả 5.705 và 8.735. Sáu precision không đủ để chọn giữa giao thức bốn và năm loại. Riêng 6.342 cặp, sau khi lấy trung bình đều năm fold thực tế có cỡ 1.265/1.249/1.261/1.275/1.292, có thể dựng số trúng cho đủ sáu hàng. Đã đối chiếu độc lập các cận bằng phần dư nguyên và kiểm lại từng nghiệm bằng phân số chính xác.

**Quyết định.** Khép giả thuyết gộp một lượt trên cùng tập con 1.498 cặp cho sáu precision v2.0 ở mức bốn chữ số. Giữ mở giả thuyết lấy trung bình qua fold khác cỡ hoặc nhiều lượt. Kết quả thu hẹp giao thức khả thi, chưa giải thích sai số mô hình ở dung sai 0,1 hoặc xác nhận recall và F1. [Sáu hàng số in](../paper_repro/evidence/figure4/check_harmonic.py) · [Mã kiểm](../paper_repro/evidence/figure4/check_precision_denominators.py) · [Số trúng và cận từng cấu hình](../paper_repro/evidence/figure4/precision-denominators.json)

### Hình 4a v2.0 · Kiểm đồng thời precision, recall và F1 trên cùng dự đoán Top-1

Dùng 1.498 ID thật theo năm fold R4 seed 1234 (300/300/300/299/299), giữ đủ nhãn của từng cặp. Trong fold, precision là tỷ lệ dự đoán trúng một nhãn thật, recall là trung bình đều của bốn recall theo loại, F1 là trung bình điều hòa của hai số này. Cuối cùng lấy trung bình đều năm fold. Mỗi hàng dưới đây dùng một bộ 1.498 dự đoán tự dựng sau khi biết nhãn. Ba cột trong cùng một hàng luôn dùng chung các dự đoán đó. Cột cuối dùng sáu lượt huấn luyện đã lưu tại faithful_repro/results.

| Hàng | Có bộ dự đoán cho đúng cả P và R ở bốn chữ số? | Có bộ dự đoán cho đúng cả P/R/F1? | Sai số lớn nhất trong ba cột của lượt huấn luyện đã lưu |
|---|---|---|---:|
| DHGCMDA | Có | Có | 0,22426 |
| Bỏ CL | Có | Có | 0,19334 |
| Bỏ HGCN | Có | Có | 0,20670 |
| Bỏ AVF | Có | Bất khả thi với scorer này | 0,15572 |
| Bỏ HGT | Có | Bất khả thi với scorer này | 0,20961 |
| Bỏ DV | Có | Bất khả thi với scorer này | 0,15071 |

**Các hàng khả thi.** Phân số trúng giữa các fold, rồi chọn số trúng từng loại trong giới hạn số ID có nhãn thật. Với mỗi hàng, lưu loại được dự đoán cho từng ID. Ví dụ mô hình đầy đủ cho P/R/F1 bằng 0,56415385 / 0,63409824 / 0,59699926. Hàng bỏ HGCN sát biên hơn, nhưng 0,53184838 / 0,59434952 / 0,56136461 vẫn làm tròn đúng cả ba ô. Chạy chính hàm top1 của R4 trên các dự đoán này xác nhận kết quả tính bằng phân số.

**Ba hàng bất khả thi.** Do trung bình điều hòa là hàm lõm, trung bình F1 qua các fold không thể vượt trung bình điều hòa của P và R sau gộp nếu dùng cùng trọng số. Cho cả P và R dịch lên mép trên của ô làm tròn, F1 tối đa vẫn thấp hơn mép dưới F1 in lần lượt 0,00037459 (AVF), 0,00002557 (HGT) và 0,00022217 (DV). Đây là cận cho mọi bộ dự đoán theo công thức trên. Các độ lệch do bất đẳng thức nhỏ hơn nhiều so với dung sai thực nghiệm 0,1.

**Quyết định.** Precision và macro-recall đồng thời khả thi trên dữ liệu thật ở cả sáu hàng. Với ba hàng còn lại sau khi áp dụng cận F1, đã có dự đoán minh họa cho toàn bộ bộ ba. Do đó chỉ việc thử thêm seed hoặc checkpoint dưới cùng công thức không thể làm cả Hình 4a v2.0 khớp đến chữ số in. Ở dung sai 0,1, cả sáu lượt huấn luyện đã lưu vẫn có ít nhất một cột vượt ngưỡng. Các bộ dự đoán dựng từ nhãn test chỉ dùng kiểm tính khả thi. [Mã dựng và chấm](../paper_repro/evidence/figure4/check_v20_joint_scores.py) · [ID và dự đoán minh họa](../paper_repro/evidence/figure4/v20-joint-calls.npz) · [Điểm chính xác và so với lượt huấn luyện](../paper_repro/evidence/figure4/v20-joint-scores.json)

### Hình 4a v2.0 · Chấm lại số đếm của sáu lượt đã huấn luyện

Giữ cặp test, toàn bộ nhãn thật của mỗi cặp, số lần gọi từng loại và số lần gọi đúng từng loại trong mỗi fold. Đọc sáu bộ kết quả seed 1234 từ faithful_repro/results và dựng lại support từng loại từ tensor v2.0. Nhân recall theo loại với support thu lại số nguyên TP, sau đó tính lại đúng toàn bộ P/R/F1 R4 đã lưu ở 30 fold. Bảng ghi sai lệch theo chiều điểm công bố trừ điểm R4, với năm fold có trọng số bằng nhau.

| Cấu hình | Thiếu P | Thiếu R | Thiếu F1 | Recall theo cặp cao nhất có thể (trung bình fold) | Ít nhất bao nhiêu ID phải đổi Top-1 để R4 vào dung sai ở cả P và R |
|---|---:|---:|---:|---:|---:|
| Đầy đủ | 0,15502 | 0,22426 | 0,18789 | 0,40851 | 100 |
| Bỏ CL | 0,12891 | 0,19334 | 0,15911 | 0,41319 | 72 |
| Bỏ HGCN | 0,12520 | 0,20670 | 0,16456 | 0,40660 | 81 |
| Bỏ AVF | 0,05895 | 0,15572 | 0,10621 | 0,48995 | 41 |
| Bỏ HGT | 0,14419 | 0,20961 | 0,17546 | 0,37451 | 84 |
| Bỏ DV | 0,08373 | 0,15071 | 0,11586 | 0,42224 | 36 |

**Chấm lại theo loại.** Kiểm scorer R4, micro, macro và trung bình theo support của từng loại. Macro-precision dùng 0 khi không có dự đoán cho một loại. Mỗi scorer được tính theo hai cách: lấy trung bình đều năm fold hoặc cộng số đếm trước rồi chấm. Trong 48 phép so (6 cấu hình × 4 scorer × 2 cách gộp), không bộ ba nào đạt dung sai tuyệt đối 0,1 cho cả ba số, kể cả khi nới thêm 0,00005 cho làm tròn.

**Chấm lại theo từng cặp.** Số đếm theo loại chưa cho biết dự đoán đúng rơi vào ID đơn nhãn hay đa nhãn. Trong mỗi fold, cho phân bổ lại toàn bộ dự đoán giữa các ID theo mọi cách giữ nguyên số lần gọi và số TP của cả bốn loại. Giải bài toán luồng để tìm riêng cực tiểu và cực đại của recall và F1 theo cặp. Mỗi cận có một phân bổ nguyên đạt được và chứng nhận đối ngẫu nguyên cùng giá trị sau khi nhân điểm với 60. Hai cực trị của hai chỉ số có thể do các phân bổ khác nhau đạt được. Đã chấm lại các phân bổ minh họa bằng scikit-learn và kiểm cả 120 cực trị bằng thuật toán network simplex độc lập. Riêng ngay cả recall thuận lợi nhất, cho chọn một trong hai cách gộp, cũng còn lệch số in ít nhất 0,12851 trên cả sáu cấu hình.

**Cách đọc cột số ID.** Một lần đổi Top-1 có thể tăng macro-recall nhiều nhất bằng đóng góp của một TP mới ở loại và fold tương ứng. Xếp các mức tăng từ lớn nhất, có giới hạn bởi số nhãn còn bị bỏ sót. Cho mỗi lần đổi đạt nguyên mức tăng và giữ mọi TP cũ, kể cả khi điều này có thể bất khả thi trên ID thật. Làm tương tự cho precision rồi lấy cận lớn hơn của hai chỉ số. Các số 36–100 là mức tối thiểu bắt buộc, chưa có bằng chứng rằng chỉ cần đổi đúng chừng ấy ID là đủ. Cận dùng dung sai 0,1 đã nới làm tròn.

**Quyết định.** Khép việc chỉ đổi giữa các công thức chấm vừa xét trên sáu bộ số đếm v2.0 này. Ở dung sai thực nghiệm, đã xác định phần sai khác buộc phải liên quan đến thay đổi dự đoán nếu giữ nguyên scorer R4, nhãn và phân hoạch. Nguồn của sai khác giữa dự đoán và lượt công bố vẫn chưa xác định. [Mã kiểm và chứng nhận cận](../paper_repro/evidence/figure4/rescore_v20_counts.py) · [Số đếm, điểm và cận từng fold](../paper_repro/evidence/figure4/v20-rescore-counts.json)

### Hình 4a v2.0 · Giữ số lần gọi mỗi loại, đổi cặp nhận dự đoán

Sáu lượt huấn luyện seed 1234 có 1.498 ID ngoài fit và năm fold 300/300/300/299/299. Lượt trước giữ cả số lần gọi và số lần trúng từng loại. Lần này chỉ giữ số lần gọi từng loại trong từng fold, cho phép thay cặp nhận dự đoán và chấm bằng cùng hàm Top-1 của R4. Cột sai số lấy giá trị lớn nhất của ba sai lệch tuyệt đối P/R/F1 so với hàng tương ứng trong hình.

| Cấu hình | Sai số dự đoán đã huấn luyện | Sai số của một cách gán có xem nhãn test | P/R/F1 khi gán bằng tần suất fit | Sai số khi gán bằng tần suất fit |
|---|---:|---:|---|---:|
| Đầy đủ | 0,22426 | 0,03546 | 0,52863 / 0,53597 / 0,53207 | 0,09813 |
| Bỏ CL | 0,19334 | 0,03138 | 0,52265 / 0,53137 / 0,52691 | 0,07733 |
| Bỏ HGCN | 0,20670 | 0,04230 | 0,55808 / 0,54141 / 0,54947 | 0,05289 |
| Bỏ AVF | 0,15572 | 0,05253 | 0,57872 / 0,54852 / 0,56295 | 0,06998 |
| Bỏ HGT | 0,20961 | 0,03349 | 0,54000 / 0,54218 / 0,54104 | 0,03902 |
| Bỏ DV | 0,15071 | 0,03979 | 0,53002 / 0,52429 / 0,52710 | 0,04461 |

**Cách gán có xem đáp án.** Trong mỗi fold, dựng một cách gán tối đa hóa macro-recall rồi hoán đổi từng cặp từ một thứ tự ngẫu nhiên để tiến tới cách gán đó. Chọn một điểm trên đường hoán đổi dùng cùng tỷ lệ tiến độ cho cả năm fold. Mỗi nghiệm trong bảng là dự đoán cụ thể đạt đồng thời cả ba số trong dung sai 0,1. Sai số ghi trong bảng là mức đạt được, có thể còn cách gán tốt hơn.

**Đối chứng dùng dữ liệu fit.** Với loại k, cho mỗi cặp điểm log(1 + số lần miRNA có nhãn k) + log(1 + số lần bệnh có nhãn k) − log(1 + tổng số nhãn k). Các số đếm chỉ lấy trên phần fit của chính fold, đã tách validation. Giữ nguyên số lần gọi từng loại từ đầu ra mô hình trên fold test rồi gán sao cho tổng điểm tần suất lớn nhất. Phép gán dùng chung toàn bộ ID test của fold và hạn ngạch từ mô hình; không dùng nhãn test để chọn cách gán. Nếu bỏ hạn ngạch và lấy argmax trên từng ID, cả sáu cấu hình có cùng P/R/F1 0,58342 / 0,53073 / 0,55574; đối chứng chung này lọt dung sai ở năm hàng, riêng hàng đầy đủ lệch recall 0,10337. Lặp việc gán có hạn ngạch với 32 thứ tự ID ngẫu nhiên cho cùng tổng điểm tối ưu; cả 32 lần đều lọt dung sai cho cả sáu bộ ba. Đây là kiểm độ nhạy với lựa chọn giữa các nghiệm hòa trên cùng kết quả fit.

**Độ giảm sau ablation.** Hình 4a v2.0 cho F1 giảm ở cả năm ablation so với mô hình đầy đủ. Đối chứng dùng tần suất fit và hạn ngạch cho F1 giảm ở hai trong năm cấu hình (bỏ CL, bỏ DV). Bỏ AVF cho F1 tăng 0,03088, trong khi hình in mức giảm 0,01490. Vượt kiểm tra dung sai 0,1 cho cả 18 ô vì vậy chưa xác nhận thứ tự và tác động của các thành phần. Đã kiểm độc lập bằng bài toán vận tải tuyến tính trên 30 fold và chấm lại 90 vector dự đoán (ba cách gán × 30 fold) bằng chính hàm R4.

**Quyết định.** Với các fold và scorer này, phân bố số lần gọi từng loại của sáu mô hình đủ để đạt dung sai khi thay đổi cách ghép loại với ID. Kết quả chỉ ra nên đối chiếu thứ tự hoặc điểm dự đoán ở cấp cặp nếu có hiện vật phù hợp. Đối chứng tần suất là phép chẩn đoán về mức phân biệt của tiêu chí nghiệm thu; nó không xác định điểm gốc của tác giả. [Mã kiểm](../paper_repro/evidence/figure4/check_v20_fixed_calls.py) · [Điểm và kiểm độ nhạy](../paper_repro/evidence/figure4/v20-fixed-histogram.json) · [ID và các cách gán đã kiểm](../paper_repro/evidence/figure4/v20-fixed-histogram-calls.npz)

### Hình 4a v2.0 · Có thể lấy trung bình theo fold để khôi phục cả năm chiều thay đổi F1 không?

Bài in F1 của mô hình đầy đủ cao hơn cả năm ablation. Tính hiệu F1 của từng ablation trừ F1 của mô hình đầy đủ trên cùng fold rồi mới lấy trung bình. Một bộ trọng số phải áp dụng cho cả sáu mô hình. Kiểm hai bộ số liệu riêng: sáu lượt tái lập v2.0 seed 1234 trên 1.498 cặp và sáu log fork seed 1, exist_weight 0,3. Đây là hai triển khai với cấu hình riêng, nên không gộp kết quả giữa chúng.

| Thành phần bị bỏ | Hiệu F1 công bố | Tái lập seed 1234, scorer R4 | Fork seed 1, F1 từ log |
|---|---:|---:|---:|
| CL | −0,02380 | +0,00498 | +0,01880 |
| HGCN | −0,03560 | −0,01227 | +0,00454 |
| AVF | −0,01490 | +0,06678 | −0,00674 |
| HGT | −0,04870 | −0,03627 | +0,05562 |
| DV | −0,06090 | +0,01112 | −0,00432 |

**Cho phép chọn bất kỳ trọng số fold.** Với mỗi cách gộp, lấy giá trị lớn nhất trong năm hiệu F1. Nếu cả năm ablation đều làm giảm F1 thì giá trị này phải âm. Tối thiểu hóa nó trên mọi trọng số fold không âm có tổng bằng 1, kể cả các nghiệm đặt trọng số bằng 0 cho một số fold. Với scorer R4, giá trị nhỏ nhất vẫn **+0,01279**. Cụ thể, lấy khoảng 89,73% hiệu khi bỏ AVF và 10,27% hiệu khi bỏ DV tạo một tổ hợp có giá trị dương trong cả năm fold. Vì vậy ít nhất một trong hai ablation tăng F1 dưới mọi cách gộp fold chung. Với log fork, cận là **+0,00734** từ hai hiệu CL và HGT. Các hiệu fork tính từ F1 từng fold in bốn chữ số; sai số làm tròn tối đa 0,00010 của một hiệu không đủ để đổi kết luận. Nếu tối thiểu hóa sai số lớn nhất tới năm hiệu công bố, sai số nhỏ nhất đạt 0,03242 ở R4 và 0,04080 ở fork. Riêng khi gộp đều năm fold, sai số lớn nhất của R4 là 0,08168, dưới dung sai 0,1 dù chỉ đúng chiều hai trong năm hiệu.

**Đổi cách chấm.** Với seed 1234, cận dưới cho hiệu lớn nhất vẫn dương khi chọn bất kỳ trọng số fold chung trên các F1 macro (+0,00854), micro (+0,02194) hoặc theo support (+0,01469). Nếu giữ năm fold bằng trọng số nhưng cho mỗi fold tự chọn trọng số bốn loại khi gộp F1 theo loại, cận còn +0,00692. Với F1 theo từng cặp rồi trung bình đều năm fold, các cận từ số đếm ở lượt trước buộc hiệu bỏ AVF nằm trong [0,04316; 0,11882], trái chiều số in −0,01490. Nếu bỏ luôn ràng buộc về tổng trọng số mỗi fold và cho chọn tự do 20 trọng số fold × loại dùng chung, có thể dựng hiệu âm cho cả năm ablation. Ngay trong họ rộng này, sai số lớn nhất tới năm hiệu in vẫn ít nhất 0,01294. Bộ trọng số chọn từ các kết quả test chỉ là ví dụ toán học.

**Quyết định.** Khép giả thuyết rằng chỉ thay trọng số năm fold của scorer R4 trên các kết quả v2.0 này là đủ để tái hiện hiệu ứng ablation. Chiều thay đổi và sai số tuyệt đối 0,1 trả lời hai câu hỏi khác nhau trên dữ liệu thật. Các cận được kiểm bằng trọng số khả thi và trọng số đối ngẫu; đã tính lại bằng phân số từ TP, support và số dự đoán cho R4 cùng hai phép kiểm 20 trọng số. [Mã kiểm](../paper_repro/evidence/figure4/check_v20_ablation_order.py) · [Năm hiệu, trọng số và chứng nhận tối ưu](../paper_repro/evidence/figure4/v20-ablation-order.json)

### Hình 4a v2.0 · Đưa embedding sau hợp nhất trực tiếp vào predictor khi bỏ HGT

Trang 17 mô tả năm can thiệp. Round 2 đặt hệ số hai loss đối chiếu bằng 0 khi bỏ CL, thay lan truyền siêu đồ thị bằng GCN khi bỏ HGCN, nối hai embedding khi bỏ AVF, bỏ hai block khi bỏ HGT, và chỉ dùng view thứ nhất ở bộ mã hóa khi bỏ DV. Trong fork được dùng để đối chiếu năm ablation, bỏ HGCN thay ma trận lan truyền bằng identity và bỏ AVF lấy trung bình hai view. Bảng đối chiếu mã trước đó đã ghi các khác biệt này. Ở đây kiểm thêm ý nghĩa cụ thể của chữ “trực tiếp” đối với nhánh bỏ HGT. [Bài báo, trang 17](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=17) · [Đối chiếu hai triển khai](nghiem_thu_hinh_2_den_4.md)

Ở round 2, mỗi loại nút đi từ embedding hợp nhất qua một lớp affine 256→256, rồi vào lớp affine 256→128 ở đầu predictor trước LayerNorm và dropout. Với trọng số cố định, hai lớp liên tiếp tính được bằng một lớp có trọng số W₂W₁ và bias W₂b₁+b₂. Pilot giữ nguyên khởi tạo của tất cả các phần khác, thay phép chiếu đầu bằng identity và thay trọng số predictor theo công thức trên trước khi huấn luyện. Việc gộp giảm 131.584 tham số ở hai phép chiếu đầu. Phép thử phân biệt hai cách tham số hóa có cùng hàm dự đoán lúc đầu. Adam, weight decay, cắt gradient và cơ chế cập nhật đồ thị tiếp tục vận hành theo mã round 2.

Chọn trước fold 0 của seed 1234, K=13, có 1.078 cặp fit, 120 cặp validation và 300 cặp test. Chạy riêng mô hình đầy đủ, mô hình bỏ HGT giữ phép chiếu và mô hình bỏ HGT gộp phép chiếu. Mỗi lượt dùng F1 validation để chọn checkpoint, tối đa 650 epoch. Trước và sau bước Adam đầu tiên, chụp xác suất trong chế độ đánh giá trên toàn bộ 1.498 cặp có nhãn. Hai phép chụp giữ nguyên trạng thái sinh số ngẫu nhiên. [Mã thực nghiệm](../paper_repro/evidence/figure4/check_v20_direct_hgt.py)

| Fold 0, cùng 300 ID test | Epoch được chấm | Precision | Macro-recall | F1 | Hiệu F1 so với mô hình đầy đủ cục bộ |
|---|---:|---:|---:|---:|---:|
| Mô hình đầy đủ, chọn bằng validation | 50 | 0,36333 | 0,34363 | 0,35321 | 0 |
| Bỏ HGT, giữ phép chiếu, chọn bằng validation | 460 | 0,39000 | 0,42003 | 0,40446 | +0,05125 |
| Bỏ HGT, gộp phép chiếu, chọn bằng validation | 50 | 0,35000 | 0,32296 | 0,33594 | −0,01727 |
| Bỏ HGT, giữ phép chiếu, chấm hồi cứu ở cùng epoch 50 | 50 | 0,31667 | 0,31069 | 0,31365 | −0,03956 |

Trên 1.498 cặp có nhãn, hai cách bỏ HGT khớp Top-1 khi khởi tạo, sai lệch xác suất loại tối đa 5,96 × 10⁻⁸. Sau một bước Adam, sai lệch đạt 1,41 × 10⁻⁴ và hai cặp đổi Top-1. Ở checkpoint riêng do validation chọn, hai cách cho dự đoán khác nhau trên 169/300 ID test.

Tại epoch 50, gộp phép chiếu cho F1 cao hơn giữ phép chiếu 0,02229. Từ epoch 50 đến checkpoint 460, đường giữ phép chiếu tăng 0,09081. Vì thế chênh lệch gộp trừ giữ phép chiếu đổi thành −0,06852 khi mỗi mô hình dùng checkpoint riêng. Epoch 50 được chọn cho phép kiểm chung sau khi quan sát kết quả validation. Khi chạy lại đúng 50 epoch, xác suất test của đường gộp khớp từng bit với checkpoint 50 được chọn ban đầu. Phép chấm độc lập từ ID, hit và macro-recall xác nhận cả năm tệp dự đoán của pilot.

**Diễn giải.** Hình 4a cho mức giảm F1 trung bình 0,04870 khi bỏ HGT. Trên fold 0 cục bộ, hai cách bỏ đều cho F1 giảm nếu cùng chấm ở epoch 50; dấu khác nhau khi cho validation chọn riêng checkpoint. Trong archive round 2, chính fold 0 cho F1 đầy đủ 0,39574 ở epoch 300 và F1 bỏ HGT giữ phép chiếu 0,32656 ở epoch 50 (hiệu −0,06918). Lượt cục bộ chưa tái lập các checkpoint lịch sử đó. Do đó chưa thể quy việc khác dấu giữa các báo cáo cho riêng lớp chiếu, hoặc coi mức giảm một fold là tái hiện trung bình của tác giả. Hướng truy nguyên có giá trị tiếp theo là đối chiếu quỹ đạo validation của đúng mã, dữ liệu và môi trường lịch sử trước khi nhân rộng so sánh giữa hai cách tham số hóa. [Bảng kết quả và sai số sau bước học đầu](../paper_repro/evidence/figure4/v20-direct-hgt/summary.json)


### Hình 4a v2.0 · Vì sao cùng quy tắc dừng sớm lại chọn checkpoint khác?

Đối chiếu hai log độc lập round 2 với quỹ đạo cục bộ, fold 0, seed 1234. Cả hai cấu hình chấm 120 cặp validation mỗi 10 epoch, lưu trạng thái khi F1 cao hơn kỷ lục và dừng sau 10 lần liên tiếp không vượt kỷ lục. Trong log lịch sử, mô hình đầy đủ chọn epoch 300 rồi dừng ở 400; nhánh bỏ HGT giữ lớp chiếu chọn 50 rồi dừng ở 150. Trong pilot cục bộ, mô hình đầy đủ lập kỷ lục cuối ở 50 rồi dừng ở 150. Nhánh bỏ HGT lại vượt kỷ lục epoch 50 ở epoch 140, kịp tiếp tục, rồi chọn 460 và dừng ở 560. Chạy lại vòng huấn luyện gốc đến epoch 50, bỏ các phép chụp dự đoán của pilot, khớp chính xác cả năm điểm validation của từng nhánh trên cấu hình OpenBLAS Prescott. Log cũ lưu điểm validation tốt nhất và thời điểm dừng; các điểm validation trung gian của lịch sử vẫn thiếu. [Mã và phép kiểm quy tắc dừng](../paper_repro/evidence/figure4/check_v20_checkpoint_path.py) · [Quỹ đạo Prescott](../paper_repro/evidence/figure4/v20-direct-hgt/checkpoint-path-prescott.json)

**Khác biệt xuất hiện ngay ở lần tính loss đầu tiên.** Giữ dữ liệu, seed, số thread, mã mô hình và optimizer, đổi nhân tính toán OpenBLAS giữa Prescott và Haswell trong hai tiến trình riêng. Kiểm cả năm fold của mô hình đầy đủ, bỏ HGT và bỏ AVF. Bảng ghi sai số tuyệt đối trung bình của loss tái dựng so với số in trong log ở epoch 1. Hai nhánh đầy đủ và bỏ HGT có cùng giá trị tái dựng ban đầu trên từng fold.

| Cấu hình | Prescott | Haswell | Sai số lớn nhất với Haswell |
|---|---:|---:|---:|
| Đầy đủ hoặc bỏ HGT | 20,27 | 0,29 | 1,39 |
| Bỏ AVF | 777,76 | 33,68 | 168,35 |

Riêng fold 0 đầy đủ, Prescott cho loss tái dựng 13.772,83; Haswell và log cũ cùng in 13.771,80. Loss tổng Haswell vẫn là 13.788,7285 so với 13.788,7305 trong log. Ở fold 4 bỏ AVF, Haswell còn lệch 168,35. So sánh ở độ chính xác log chỉ cho biết nhân nào gần hơn trên máy hiện tại. Môi trường máy lịch sử chưa được xác định tới mức nhân BLAS. [Kết quả Haswell từng fold và từng thành phần loss](../paper_repro/evidence/figure4/v20-direct-hgt/checkpoint-path-haswell.json)

**Đổi chéo đồ thị.** Trên fold 0 đầy đủ, bốn ma trận đặc trưng đầu vào bằng nhau từng phần tử giữa hai cấu hình. Số hàng nhận tập láng giềng KNN khác nhau lần lượt là 2/495 và 0/495 cho hai view miRNA, 1/383 và 6/383 cho hai view bệnh. Lấy bốn ma trận lan truyền do Haswell dựng đưa vào lượt Prescott, rồi làm ngược lại. Trong cả hai lần, toàn bộ sáu số loss ở bước đầu đi theo bộ ma trận được đưa vào, đúng tới độ chính xác log. Phép can thiệp khoanh được chênh lệch loss giữa hai lượt cục bộ vào bốn ma trận ban đầu. Chưa có ma trận của máy lịch sử để thực hiện phép đổi chéo với máy đó. [Mã đổi chéo](../paper_repro/evidence/figure4/check_v20_blas_graph.py) · [Kết quả và hash](../paper_repro/evidence/figure4/v20-direct-hgt/blas-graph-swap.json)

Khi giữ cùng bộ ma trận ban đầu và để mỗi nhân BLAS tự dựng lại đồ thị ở epoch 5, hash đầu vào của phép dựng đồ thị giống nhau cho cả miRNA và bệnh. Hash đầu ra đã khác nhau ở cả hai phía. Ở epoch 10, đầu vào của hai lượt cũng đã khác nhau, dù cả bốn lượt vẫn cho cùng F1 validation 0,32955. Tới epoch 50, mô hình đầy đủ trên Haswell có 17.496 cạnh miRNA và 1.946 cạnh bệnh so với 15.740 và 1.534 trong log cũ. Như vậy, ngay cả kết quả gần khớp ở lần tính loss đầu tiên cũng chưa đủ để khẳng định quỹ đạo huấn luyện khớp.

| Fold 0, chọn bằng validation | Epoch đầy đủ / bỏ HGT giữ lớp chiếu | F1 test đầy đủ | F1 test bỏ HGT | Hiệu bỏ HGT trừ đầy đủ |
|---|---|---:|---:|---:|
| Round 2 lưu trong repo | 300 / 50 | 0,39574 | 0,32656 | −0,06918 |
| Pilot cục bộ, đối chiếu Prescott | 50 / 460 | 0,35321 | 0,40446 | +0,05125 |
| Chạy đến dừng sớm với Haswell | 320 / 260 | 0,40524 | 0,39725 | −0,00799 |

Cả hai cấu hình Haswell đều trúng 119/300 ID test. Số trúng theo bốn loại là 54/24/26/15 ở mô hình đầy đủ và 53/21/23/22 khi bỏ HGT. Phân bố này làm macro-recall đổi từ 0,41419 sang 0,39783 dù precision bằng nhau. Đã tính lại cả sáu bộ P/R/F1 trong bảng từ số trúng, support theo loại và 300 ID. [Lượt đầy đủ](../paper_repro/evidence/figure4/v20-direct-hgt/haswell-none.json) · [Lượt bỏ HGT](../paper_repro/evidence/figure4/v20-direct-hgt/haswell-no_hgt.json)

**Quyết định.** Đã xác định một nguyên nhân đủ để đổi dấu hiệu ứng bỏ HGT trên fold 0 của triển khai cục bộ. Loss đầu tiên đã khác trước khi có validation; quy tắc dừng sớm phản ánh hai quỹ đạo học khác nhau. Haswell thu hẹp đáng kể sai số khởi tạo trên nhiều fold, nhưng vẫn chọn checkpoint khác lịch sử và cho hiệu F1 một fold nhỏ hơn về độ lớn. Còn thiếu bằng chứng để xác định môi trường lịch sử hoặc suy ra hiệu ứng trung bình của tác giả. Đối chứng tiếp theo có thể giữ cố định danh sách ID láng giềng tại lần cập nhật epoch 5 rồi đổi riêng phép tính ma trận lan truyền để phân biệt tác động của chọn cạnh và làm tròn số.

Để chạy lại từ gốc repo, dùng Python trong môi trường dự án. Chạy `check_v20_checkpoint_path.py` hai lần trong tiến trình mới với `OPENBLAS_NUM_THREADS=1` và lần lượt `OPENBLAS_CORETYPE=Prescott`, `OPENBLAS_CORETYPE=Haswell`. Chạy `check_v20_blas_graph.py` để đổi chéo trong bốn tiến trình độc lập. Hai lượt dài dùng `faithful_repro/code/faithful_round2.py --data_dir faithful_repro/data --threads 1 --only_fold 0` dưới Haswell, thêm `--ablation none` hoặc `--ablation no_hgt` và chọn đường dẫn JSON bằng `--out`.

### Hình 4a v2.0 · Giữ nguyên ID láng giềng ở lần cập nhật epoch 5

Dùng mô hình đầy đủ, fold 0, seed 1234. Chọn khởi tạo Haswell vì lượt trước đã lưu cả hash đầu vào lần dựng lại đồ thị và quỹ đạo validation đến epoch 50. Lấy hai ma trận đặc trưng mà trainer thực sự dùng ở epoch 5. Cho Prescott và Haswell chọn 14 ID cho mỗi siêu cạnh, gồm cả nút trung tâm. Với từng danh sách ID, dùng lại hàm round 2 để tính ma trận lan truyền bằng từng nhân BLAS. Hash của đầu vào và của hai ma trận đầu ra chạy theo cách gốc của từng nhân đều khớp lượt kiểm trước.

| Phía đồ thị | Số hàng đổi tập 14 ID | Số ô ma trận lan truyền khác khi giữ ID và đổi nhân BLAS | Sai lệch tuyệt đối lớn nhất |
|---|---:|---:|---:|
| miRNA | 0/495 | 1.825/245.025 | 3,73 × 10⁻⁸ |
| Bệnh | 0/383 | 1.240/146.689 | 2,24 × 10⁻⁸ |

Kiểm độc lập từng ô bằng số siêu cạnh chứa đồng thời hai nút, chia cho 14 lần căn bậc hai tích bậc hai nút. Cả bốn cách kết hợp đều nằm trong dung sai tương đối 2 × 10⁻⁶ và tuyệt đối 10⁻¹⁰ với kết quả tham chiếu. Ở lần cập nhật này, sai khác giữa hai nhân xuất hiện khi tính số thực trên cùng incidence. Kết quả ở thời điểm khởi tạo trước huấn luyện khác ở chỗ có chín hàng đổi cả tập láng giềng.

**Ảnh hưởng đến dự đoán.** Cấp hai bộ ma trận khác nhau vào đúng epoch 5 của hai lượt huấn luyện. Cả hai lượt dùng Haswell cho mọi bước còn lại, kể cả dựng lại đồ thị từ epoch 10; giữ nguyên seed, split và cấu hình. Bốn tổ hợp chọn ID × tính ma trận chỉ tạo hai bộ ma trận phân biệt từng byte, nên chạy tiếp hai quỹ đạo. Đối chứng Haswell khớp cả năm điểm validation của lượt đã lưu trước đó.

| Epoch | F1 validation, ma trận Haswell | F1 validation, ma trận Prescott | Cặp đổi Top-1 / 120 |
|---:|---:|---:|---:|
| 10 | 0,32955 | 0,32955 | 0 |
| 20 | 0,32955 | 0,32955 | 0 |
| 30 | 0,25566 | 0,25368 | 6 |
| 40 | 0,32487 | 0,33109 | 7 |
| 50 | 0,35219 | 0,35548 | 9 |

Ở epoch 10, sai lệch xác suất loại lớn nhất đã là 0,0000263 dù toàn bộ Top-1 còn giống nhau. Đến epoch 50 giá trị này là 0,00971. Hai lượt đều đoán trúng 45/120 cặp ở epoch 50, nhưng phân bố số trúng theo loại khác nhau nên F1 lệch 0,00329. Kiểm riêng tệp xác suất đã lưu theo ID, nhãn và số trúng mỗi loại khôi phục cả năm điểm của từng quỹ đạo. [Số liệu và hash](../paper_repro/evidence/figure4/v20-direct-hgt/refresh-neighbors.json) · [ID láng giềng và dự đoán validation](../paper_repro/evidence/figure4/v20-direct-hgt/refresh-neighbors.npz) · [Mã chạy](../paper_repro/evidence/figure4/check_v20_refresh_neighbors.py)

**Quyết định.** Trên fold 0 của mô hình đầy đủ, riêng phép tính số thực tại một lần dựng lại đồ thị đã đủ để thay đổi dự đoán ở các epoch sau. Phép thử dừng ở validation epoch 50 nên chưa xác định tác động riêng của lần cập nhật này lên checkpoint cuối hoặc hiệu F1 test khi bỏ HGT. Ưu tiên tiếp theo là định lượng độ ổn định của hiệu ứng bỏ HGT trên cả năm fold v2.0 với cùng quy tắc chọn checkpoint và môi trường tính toán đã khóa. Việc tiếp tục tìm nhân BLAS theo độ gần số công bố sẽ không phân biệt được môi trường của tác giả.

Chạy từ gốc repo bằng `.venv/Scripts/python -B paper_repro/evidence/figure4/check_v20_refresh_neighbors.py`.

### Hình 4a v2.0 · Hiệu ứng bỏ HGT qua năm fold khi khóa nhân Haswell

Chọn trước nhân Haswell và giữ cùng cấu hình round 2 như phép chạy fold 0. So mô hình đầy đủ với nhánh bỏ hai block HGT và giữ lớp chiếu. Không thay đổi siêu tham số giữa các fold. Giao thức CV-type v2.0 dùng seed phân hoạch 1234 và seed huấn luyện 1234 cộng chỉ số fold. Validation chọn checkpoint riêng cho mỗi mô hình theo Top-1 F1, xét mỗi 10 epoch, patience 10, tối đa 650 epoch. Tái dùng hai kết quả Haswell của fold 0 và chạy hai cấu hình cho mỗi fold 1–4.

Đại lượng đối chiếu chính là trung bình đều của năm hiệu F1 test ghép cặp (bỏ HGT trừ đầy đủ). Kiểm thêm số fold có F1 giảm, độ nhạy khi lần lượt bỏ từng fold khỏi trung bình và sai lệch tuyệt đối của P/R/F1 từng hàng so với Hình 4a. Ngưỡng sai số tuyệt đối của từng chỉ số là 0,1 như các lượt trước. Hình chỉ cung cấp số tổng hợp, nên số fold cùng chiều được tính so với chiều của hiệu công bố.

| Fold | Cặp test | Epoch đầy đủ / bỏ HGT | F1 đầy đủ | F1 bỏ HGT | Hiệu F1 |
|---|---:|---:|---:|---:|---:|
| 0 | 300 | 320 / 260 | 0,40524 | 0,39725 | −0,00799 |
| 1 | 300 | 230 / 330 | 0,37010 | 0,40955 | +0,03945 |
| 2 | 300 | 240 / 290 | 0,41108 | 0,42988 | +0,01880 |
| 3 | 299 | 250 / 300 | 0,41302 | 0,35704 | −0,05599 |
| 4 | 299 | 90 / 390 | 0,36559 | 0,37215 | +0,00657 |
| Trung bình đều | 1.498 ID phân biệt | | 0,39301 | 0,39317 | +0,00017 |

**Độ ổn định.** Bỏ HGT làm giảm F1 ở 2/5 fold. Khi lần lượt loại một fold, hiệu trung bình bốn fold còn lại chạy từ −0,00965 tới +0,01421. Đây là kiểm độ nhạy trên một phân hoạch. Ở bốn fold 1–4 có xác suất theo ID, hai mô hình chọn khác loại cho 423/1.198 cặp. Khi bỏ HGT, 120 cặp từ sai thành trúng và 125 cặp từ trúng thành sai. Fold 0 tái dùng kết quả trước nên chỉ kiểm lại được điểm từ số trúng và support theo loại. Với tám lượt mới, đã kiểm ID, xác suất, histogram dự đoán, recall theo loại và epoch tốt nhất trên đường validation. Hợp năm fold test đúng bằng 1.498 cặp có nhãn, mỗi ID xuất hiện một lần.

| Nguồn | Đầy đủ P / R / F1 | Bỏ HGT P / R / F1 | Hiệu F1 |
|---|---|---|---:|
| Hình 4a v2.0 | 0,56420 / 0,63410 / 0,59700 | 0,51870 / 0,58120 / 0,54830 | −0,04870 |
| Round 2 lịch sử | 0,40918 / 0,40984 / 0,40911 | 0,37451 / 0,37160 / 0,37284 | −0,03627 |
| Round 2 cục bộ Haswell | 0,39052 / 0,39647 / 0,39301 | 0,38714 / 0,39945 / 0,39317 | +0,00017 |

**Quyết định.** Phép chạy Haswell cho hiệu trung bình gần 0, khác chiều với −0,04870 trong hình. Hiệu lịch sử cùng chiều với hình và giữ dấu âm khi lần lượt bỏ từng fold. Chưa biết môi trường lịch sử tới mức đủ để quy chênh lệch trung bình giữa hai lượt cho riêng BLAS. Cả sáu số P/R/F1 của hai hàng Haswell đều lệch hơn 0,1 so với hình. Riêng hàng đầy đủ thiếu 0,20399 F1. Thay đổi thao tác chỉ có ở nhánh bỏ HGT không thể thu hẹp khoảng cách của hàng đầy đủ. Ưu tiên quay lại đối chiếu mô hình đầy đủ của fork và round 2 trên các cặp có thể ghép đúng ID, cùng nhãn và cùng hàm chấm, trước khi mở rộng ablation hoặc đổi seed. [Bảng kiểm và kết quả từng fold](../paper_repro/evidence/figure4/haswell-paired/summary.json) · [Đối chiếu hai triển khai và giao thức](nghiem_thu_hinh_2_den_4.md)

Từ gốc repo, chạy `paper_repro/evidence/figure4/run_v20_haswell_fold.py FOLD MODE` bằng Python của dự án, với `OPENBLAS_CORETYPE=Haswell` và `OPENBLAS_NUM_THREADS=1` trước khi khởi động Python. FOLD nhận 1–4, MODE nhận `none` hoặc `no_hgt`. Chạy `paper_repro/evidence/figure4/summarize_v20_haswell.py` để kiểm và gộp cả năm fold, bao gồm fold 0 đã lưu.

### Hình 4a v2.0 · Ghép dự đoán mô hình đầy đủ của fork và round 2 theo ID

Chuẩn hóa ID bằng hai cột số nguyên miRNA và bệnh trong CSV v2.0. Dựng lại tensor bốn loại từ từng bộ ba và ma trận scalar lấy loại ở dòng cuối của mỗi cặp. Hai cách dựng lần lượt khớp toàn bộ tensor round 2 và ma trận thực tế do loader fork tại `07fd964` trả về. ID gốc bắt đầu từ 1; các tệp dự đoán dùng tọa độ bắt đầu từ 0. Chạy lại riêng fold 0 Haswell để lưu xác suất bị thiếu. Epoch 320, histogram dự đoán, recall từng loại và P/R/F1 khớp kết quả fold 0 đã lưu.

**Phạm vi ghép.** Năm fold round 2 cho đúng một bộ điểm ngoài fit và ngoài validation trên mỗi cặp trong 1.498 cặp. Loader fork seed 1 dựng lại năm tập test, mỗi tập 268 ID phân biệt và tách khỏi 1.072 ID dương fit của fold đó. Với mỗi ID test fork, lấy dự đoán của chính fold round 2 đã giữ ID đó làm test. Không cần hai mô hình dùng cùng số thứ tự fold. Riêng 268 cặp của fold đầu fork phân bố vào các fold round 2 số 0–4 lần lượt là 46, 69, 59, 48 và 46. Cặp test chung vẫn có thể được dự đoán bởi hai mô hình có dữ liệu fit và quy tắc chọn checkpoint khác nhau.

| Dự đoán round 2 Haswell | Precision | Macro-recall | F1 |
|---|---:|---:|---:|
| 1.498 ID, mọi loại thật, năm fold gốc | 0,39052 | 0,39647 | 0,39301 |
| 1.340 ID test dựng lại của fork, mọi loại thật, gộp theo năm fold fork | 0,40075 | 0,40175 | 0,40079 |
| Cùng 1.340 ID và fold fork, mỗi cặp lấy loại cuối CSV | 0,36045 | 0,42260 | 0,38868 |
| Log fork lịch sử K=7, seed 1, loại cuối CSV | 0,56269 | 0,62235 | 0,59094 |

Khi chỉ đổi từ nhãn đa loại sang nhãn scalar trên cùng dự đoán và cùng 1.340 ID, F1 giảm 0,01211. F1 round 2 sau khi đồng nhất cách chấm vẫn thấp hơn log fork 0,20226. Cache split và dự đoán từng ID của **lần chạy lịch sử** chưa được xác minh. Hàng cuối là mốc theo log; phép so từng cặp bên dưới dùng lượt chạy lại có lưu ID.

**Can thiệp fold đầu.** Chọn trước fold đầu tiên của fork. Hai lượt cục bộ dùng cùng mã mô hình, seed 1, K=7, bốn attention head, 14 luồng CPU, 650 epoch và cùng 1.072 cặp dương fit. Lượt gốc dùng ma trận loại đầy đủ. Ở đối chứng, chỉ giữ loại của 1.072 cặp fit khi tạo đặc trưng, siêu đồ thị và cạnh HGT. Tính lại view GIP trên nền 5.430 liên kết nhị phân sau khi bỏ 426 cặp có loại ngoài fit, giữ 5.004 liên kết, gồm 3.932 liên kết nền chưa gán loại. Trước bước học đầu tiên, kiểm trực tiếp hai phần đặc trưng chứa ma trận loại, phần đặc trưng GIP và cạnh HGT miRNA–bệnh. Việc che ma trận loại và tính lại GIP là một can thiệp gộp. Các view tương đồng lưu sẵn khác và trọng số lớp hằng số vẫn theo fork.

Ở fold đầu, bản fork nguyên gốc cho F1 scalar cục bộ 0,55860 so với 0,5724 in trong log của chính fold đó. Loss đầu tiên cũng khác (20,2388 so với 20,2349). Các tệp mới xác định lượt tái chạy cục bộ. Toàn bộ 268 mã loại thật có mặt trong đặc trưng nút ở bước forward đầu của lượt gốc. Vì vậy, tính rời nhau của ID fit/test trong loss giám sát chưa đủ để coi mốc lịch sử 0,59094 là kết quả đánh giá khi loại của cặp test được giữ kín.

| Cùng 268 ID của fold đầu fork | F1, loại cuối CSV | F1, mọi loại thật | F1 trên 233 cặp chỉ có một loại |
|---|---:|---:|---:|
| Round 2 Haswell, điểm ngoài fit của từng ID | 0,41379 | 0,41716 | 0,44064 |
| Fork chạy lại với đầu vào gốc | 0,55860 | 0,57428 | 0,57866 |
| Fork chỉ đưa các loại thuộc tập fit vào đặc trưng và tính lại GIP | 0,52660 | 0,53666 | 0,55854 |

Che đầu vào làm F1 scalar của fork giảm **0,03200**. Có 93/268 cặp đổi dự đoán, 37 từ đúng thành sai và 27 từ sai thành đúng. Trong phép so giữa fork đã che và round 2, có 72 cặp cả hai đoán đúng, 64 chỉ fork đúng, 31 chỉ round 2 đúng và 101 cả hai đều sai. Kiểm độc lập bằng tỷ lệ trúng từng ID và macro-recall của scikit-learn khôi phục cả sáu bộ P/R/F1 theo hai cách đọc nhãn. Dự đoán, tọa độ ID, nhãn và fold nguồn round 2 đều đã lưu. [Số liệu từng phép so](../paper_repro/evidence/figure4/fork-round2/comparison.json) · [Dự đoán ghép theo ID](../paper_repro/evidence/figure4/fork-round2/joined-fold1.npz)

**Quyết định.** Trên fold đầu, khi giữ cùng ID và cùng scorer scalar, chênh lệch fork trừ round 2 là +0,14481 ở đầu vào gốc và còn +0,11282 sau can thiệp. Riêng nhóm 233 cặp đơn nhãn vẫn còn +0,11790, nên cách xử lý 35 cặp đa nhãn không giải thích hết khoảng cách. Không thể diễn giải phần còn lại thành lợi ích kiến trúc. Điểm round 2 đến từ năm mô hình có fit và validation riêng, fork dùng một tập fit và epoch 650 cố định. GIP, loss, cách dựng đồ thị và một số đầu vào cũng còn khác nhau. Kết quả một fold chưa xác định mức giảm do che cho toàn bộ năm fold fork hay cho lượt công bố.

Ưu tiên phép chạy round 2 trên đúng 1.072 cặp fit và 268 cặp test của fold fork này. Cố định trước mốc 650 epoch để đối chiếu fork; nếu đo thêm tác động chọn checkpoint bằng validation, dùng riêng các cặp dự trữ ngoài fit và test, giữ cùng một quỹ đạo học. So tiếp trên cả hai cách chấm đã khóa trước khi nhân rộng.

Để tái chạy fold đầu, dùng `replay_v20_fork_anchor.py` lần lượt với đối số trống và `--fit-only` từ môi trường dự án. Chạy tuần tự vì chạy đồng thời hai tiến trình 14 luồng đã gặp lỗi cấp phát bộ nhớ. Lệnh `compare_v20_fork_round2.py` chấm lại từ các tệp đã lưu, không huấn luyện. [Mã lấy điểm](../paper_repro/evidence/figure4/replay_v20_fork_anchor.py) · [Mã ghép và chấm](../paper_repro/evidence/figure4/compare_v20_fork_round2.py)

### Hình 4a v2.0 · Huấn luyện round 2 trên phân hoạch của fold đầu fork

Lần trước, dự đoán round 2 cho 268 ID đến từ năm mô hình có tập fit khác nhau. Lần này một mô hình round 2 dùng đúng danh sách 1.072 ID dương fit và 268 ID test đã lưu của fork, giữ nguyên thứ tự test. Dùng round 2 đầy đủ, Haswell, một luồng, seed 1234 như lượt fold 0 trước. Lượt fork đối chiếu đã dùng seed 1. Kiểm ở forward đầu xác nhận bốn view chứa đúng ma trận nhị phân của 1.072 cặp fit, view GIP miRNA được tính từ ma trận này, và cạnh miRNA–bệnh ban đầu đúng bằng các cặp fit. Nhãn mục tiêu round 2 giữ tất cả các loại thật. Loss tồn tại loại ID validation/test khỏi pool lấy mẫu âm; loss đối chiếu liên view theo mã round 2 vẫn xử lý các ô ngoài fit như các ô 0.

**Chọn epoch.** Đại lượng chính là F1 trên 268 cặp ở epoch 650 đã khóa. Để đo riêng tác động của quy tắc chọn checkpoint trên cùng quỹ đạo, dùng toàn bộ 158 cặp có loại nằm ngoài cả fit và test làm validation. Support đa nhãn theo bốn mã loại của validation là 46/22/32/73. Chấm F1 đa nhãn validation mỗi 10 epoch, giữ kỷ lục đầu tiên khi hòa và áp dụng quy tắc dừng sau 10 lần liên tiếp không cải thiện. Trainer tiếp tục tới 650 để lấy cả hai mốc từ một lần học; lựa chọn checkpoint phụ chỉ đọc chuỗi F1 validation cho tới thời điểm quy tắc gốc sẽ dừng. Điểm test được chấm theo cùng hai bộ nhãn đã khóa với fork. Trong đối chứng fork đã che, GIP vẫn có 5.004 liên kết nền và fit; trong round 2, GIP chỉ dùng 1.072 cặp fit.

Trước khi đọc điểm test, thêm một lượt trên chính phân hoạch này với seed 1, là giá trị fork đã dùng. Seed 1234 vẫn là phép so chính nối với round 2 trước đó. Đổi seed trong round 2 tác động cả khởi tạo, các phép lấy mẫu ngẫu nhiên khi học và mẫu âm của loss tồn tại. Cùng số seed giữa hai trainer không bảo đảm trùng trọng số ban đầu hay trùng ID âm.

| Cùng 268 ID test | Epoch | F1 theo nhãn cuối CSV | F1 khi giữ mọi loại thật | F1 trên 233 cặp đơn nhãn |
|---|---:|---:|---:|---:|
| Fork đã che, seed 1 | 650 | 0,52660 | 0,53666 | 0,55854 |
| Round 2, seed 1234, mốc cố định | 650 | 0,43030 | 0,43579 | 0,45393 |
| Round 2, seed 1234, validation chọn | 100 | 0,38831 | 0,39636 | 0,39945 |
| Round 2, seed 1, mốc cố định | 650 | 0,45077 | 0,45771 | 0,48052 |
| Round 2, seed 1, validation chọn | 110 | 0,36598 | 0,37110 | 0,36926 |

Ở seed 1234, F1 scalar ở epoch 650 cao hơn mốc round 2 ghép từ năm mô hình trước (0,41379) một lượng 0,01651. Khoảng cách fork đã che trừ round 2 giảm từ 0,11282 còn 0,09631. Đây là tác động gộp của việc đồng nhất tập fit dương và mốc chấm so với lượt trước. Khi dùng seed 1 cho round 2, khoảng cách còn 0,07584. Hai sai lệch F1 tới fork đều dưới 0,1 trên fold này. Riêng so F1 round 2 tại 650 với F1 0,5970 tổng hợp trong Hình 4a, sai lệch số học là 0,16670 và 0,14623; phép so một fold với trung bình công bố chưa xác định sai lệch trung bình năm fold.

**Thời điểm dừng.** Trên cùng quỹ đạo, so mốc 650 với quy tắc validation cho F1 scalar cao hơn 0,04199 ở seed 1234 và 0,08479 ở seed 1. Quy tắc gốc sẽ dừng ở epoch 200 và 210. Ở seed 1, F1 validation tại 650 lên 0,43011, cao hơn kỷ lục 0,40919 trong phần quỹ đạo trước khi dừng. Ở seed 1234, F1 validation tại 650 là 0,39266, thấp hơn kỷ lục trước khi dừng 0,40009. Điểm cuối trên test cao hơn ở cả hai lượt, nhưng chưa đủ để đổi quy tắc chọn checkpoint cho fold khác.

**Khoảng cách theo loại.** Trên nhãn cuối CSV, support của bốn mã là 65/31/55/117. Ở epoch 650, fork đã che trúng 41/14/43/38, round 2 seed 1234 trúng 44/15/22/29 và round 2 seed 1 trúng 43/16/28/27. Chênh lệch số trúng tập trung ở mã 3 và 4 trong cả hai lượt. Đã kiểm độc lập toàn bộ 130 điểm validation, hai thời điểm dừng, hai checkpoint được chọn và từng bộ P/R/F1 test bằng tỷ lệ trúng và macro-recall của scikit-learn. [Mã chạy](../paper_repro/evidence/figure4/run_v20_round2_fork_split.py) · [Số liệu seed 1234](../paper_repro/evidence/figure4/fork-round2/round2-fork-split.json) · [Số liệu seed 1](../paper_repro/evidence/figure4/fork-round2/round2-fork-split-seed1.json)

**Quyết định.** Trên fold đầu, đồng nhất tập fit dương và epoch chấm thu hẹp một phần khoảng cách, song fork đã che vẫn cao hơn trong cả ba cách chấm tại epoch 650 ở cả hai seed. Chưa thể quy phần còn lại cho kiến trúc. Đối chứng tiếp theo có thể giữ split, đồ thị, GIP, seed 1 và epoch 650 của round 2, chỉ thay cách mã hóa loại trong 1.072 cặp fit sang loại cuối CSV. Phải ghi riêng việc trọng số lớp của round 2 được tính lại nếu thay số nhãn, hoặc giữ trọng số cũ để cô lập riêng tác động thay nhãn mục tiêu. Nên kiểm yếu tố này trước khi thay thêm nguồn GIP hoặc mở rộng năm fold.

Từ gốc repo, đặt `OPENBLAS_CORETYPE=Haswell` và `OPENBLAS_NUM_THREADS=1` trước khi gọi Python của dự án. Chạy `paper_repro/evidence/figure4/run_v20_round2_fork_split.py` cho phép so chính hoặc thêm `--seed 1` cho đối chứng. Các tệp NPZ cùng tên với JSON chứa ID fit/validation/test, xác suất validation và xác suất test ở hai checkpoint đã quy định.

### Hình 4a v2.0 · Chỉ đổi nhãn huấn luyện của round 2 trên fold đầu fork

Giữ cấu hình round 2 Haswell, seed 1, cùng 1.072 cặp fit, 158 cặp validation và 268 cặp test. Mốc chính vẫn là epoch 650. Thay tensor nhãn dùng trong loss phân loại của 1.072 cặp fit bằng one-hot của loại cuối CSV. Tensor đa nhãn gốc tiếp tục được dùng để tính trọng số lớp; nhãn validation và test giữ nguyên. So với lượt round 2 đa nhãn cùng seed, cùng phân hoạch đã lưu.

Trong phần fit, 960 cặp có một loại, 96 cặp có hai và 16 cặp có ba. Can thiệp thay mục tiêu của 112 cặp, bỏ 128 nhãn dương phụ. Số nhãn loại 1–4 lần lượt từ 318/135/256/491 thành 264/108/209/491. Kiểm ngay trước forward đầu xác nhận cùng trọng số lớp (0,76287 / 1,79530 / 0,94733 / 0,49450), cùng hash đặc trưng, bốn ma trận lan truyền, các cạnh HGT, tham số ban đầu và trạng thái RNG PyTorch giữa đối chứng đa nhãn và lượt scalar. Cả hai dùng cùng quy tắc cập nhật đồ thị sau đó. Round 2 cộng các hạng loss loại trong từng cặp rồi lấy trung bình theo cặp. Bỏ nhãn phụ do đó thay cả thông tin mục tiêu và tổng đóng góp loss của cặp đa nhãn, ngay cả khi giữ nguyên trọng số lớp.

| Huấn luyện, seed 1, epoch 650 | F1 theo loại cuối CSV | F1 khi giữ mọi loại thật | F1 trên 233 cặp đơn nhãn |
|---|---:|---:|---:|
| Round 2, đa nhãn | 0,45077 | 0,45771 | 0,48052 |
| Round 2, loại cuối CSV, cùng trọng số lớp | 0,46334 | 0,47090 | 0,49228 |
| Fork đã che | 0,52660 | 0,53666 | 0,55854 |

**Kết quả tại mốc đã chốt.** Đổi mục tiêu làm F1 scalar tăng 0,01258 và thu hẹp khoảng cách tới fork đã che từ 0,07584 xuống 0,06326. Precision tăng từ 0,42537 lên 0,45149, macro-recall giảm từ 0,47938 xuống 0,47583. Trong 268 ID, 76 đổi dự đoán, 31 từ sai thành đúng và 24 từ đúng thành sai theo loại cuối CSV. Số trúng của mã 1–4 từ 43/16/28/27 thành 39/12/33/37. Fork đã che trúng 41/14/43/38; phần thiếu lớn nhất của lượt scalar còn ở mã 3 (33 so với 43 trên 55 cặp).

**Checkpoint validation.** Quy tắc gốc chọn epoch 90 cho nhãn scalar, epoch 110 cho đa nhãn. F1 test scalar tại hai checkpoint riêng lần lượt là 0,44077 và 0,36598. Chênh lệch 0,07480 ở đây bao gồm cả thay đổi thời điểm chọn checkpoint. Phép so chính vẫn dùng epoch 650 chung. Đã tính lại độc lập các đường F1 validation từ xác suất trên 158 ID, kiểm hai epoch được chọn và chấm lại ba cách đọc nhãn test bằng scikit-learn.

**Quyết định.** Trên fold này, cách mã hóa nhãn huấn luyện giải thích được một phần chênh lệch với fork đã che. Mức tăng F1 xuất hiện cùng sự đánh đổi recall giữa các lớp; chưa đủ bằng chứng để suy rộng sang các fold khác hoặc kết luận đã tái hiện Hình 4a. Đối chứng tiếp theo là giữ nhãn scalar, trọng số lớp, split, seed 1 và epoch 650 vừa kiểm, chỉ thay nguồn GIP miRNA từ 1.072 cặp fit sang đúng 5.004 liên kết của fork đã che. Kiểm lại ma trận GIP và việc loại các ID test khỏi nguồn trước khi chạy.

Từ gốc repo, dùng môi trường và cờ của lượt trước, thêm `--seed 1 --scalar-fit` khi chạy `paper_repro/evidence/figure4/run_v20_round2_fork_split.py`. [Kết quả ghép và trọng số thực tế](../paper_repro/evidence/figure4/fork-round2/round2-fork-split-seed1-scalar-fit.json) · [Xác suất và ID](../paper_repro/evidence/figure4/fork-round2/round2-fork-split-seed1-scalar-fit.npz)

### Hình 4a v2.0 · Tách nguồn liên kết và cách tính GIP miRNA trên fold 1

Giữ seed 1, epoch 650, mục tiêu loại cuối CSV và trọng số lớp của round 2. Lấy GIP ngay tại forward đầu của fork đã che, dựng lại tập nguồn từ CSV ở commit `07fd964` và tính lại kernel bằng khoảng cách Euclid bình phương. Cả mặt nạ và kernel float32 khớp từng phần tử. Trong 5.430 liên kết ban đầu, 426 liên kết bị che gồm 268 test và 158 validation. Còn 1.072 liên kết fit đã có loại và 3.932 liên kết chỉ biết tồn tại. Trong 10.720 cặp dùng làm mẫu âm cho loss tồn tại của round 2, có 219 cặp thuộc 3.932 liên kết này. Hai lượt mới dùng cùng mẫu âm với lượt trước.

Trên cùng 1.072 liên kết, cách tính GIP của fork và round 2 lệch tối đa 2,98 × 10⁻⁸ nhưng làm đổi 2.101 phần tử của ma trận lan truyền KNN đầu tiên cho view m1. Vì vậy chạy thêm đối chứng 1.072 liên kết theo phép tính float64 của fork, ép float32 khi đưa vào mô hình. Trước forward, đã kiểm ba view còn lại cùng đồ thị tương ứng, cạnh HGT, trọng số lớp, nhãn huấn luyện, tham số khởi tạo và trạng thái RNG.

| Lượt chạy ở epoch 650 | F1 loại cuối CSV | F1 giữ mọi loại thật | F1 trên 233 cặp đơn nhãn | Trúng từng mã 1/2/3/4 |
|---|---:|---:|---:|---|
| Round 2, GIP 1.072 liên kết, cách tính round 2 | 0,46334 | 0,47090 | 0,49228 | 39/12/33/37 |
| Round 2, GIP 1.072 liên kết, cách tính fork | 0,46291 | 0,46469 | 0,48341 | 42/14/23/43 |
| Round 2, GIP 5.004 liên kết, cách tính fork | 0,46546 | 0,47027 | 0,48559 | 38/13/23/51 |
| Fork đã che, GIP 5.004 liên kết | 0,52660 | 0,53666 | 0,55854 | 41/14/43/38 |

**So nguồn tại cùng cách tính.** Thêm 3.932 liên kết làm F1 scalar tăng 0,00255 tại mốc chính. Trong 268 cặp test, 50 cặp đổi dự đoán, 21 cặp từ sai thành đúng và 18 cặp từ đúng thành sai. Mã 3 vẫn trúng 23/55 ở cả hai lượt. Nếu so trực tiếp với round 2 ban đầu thì thay cả nguồn và cách tính cho chênh lệch +0,00212. So với fork đã che, khoảng cách F1 còn 0,06114 ngay cả khi dùng đúng ma trận GIP. Riêng thay cách tính trên 1.072 liên kết làm đổi 70 dự đoán dù F1 scalar chỉ giảm 0,00043.

Quy tắc validation chọn epoch 90/180/90 cho ba lượt round 2 theo thứ tự bảng; F1 test scalar tại ba checkpoint là 0,44077/0,41636/0,42332. Đã chấm độc lập 65 điểm validation của từng lượt và cả hai checkpoint test từ xác suất lưu theo ID. Các chênh lệch trên chỉ đo ở một fold và một seed.

**Quyết định.** Bước tiếp theo là đo fork đã che ở bốn fold còn lại của cùng phân hoạch, giữ K=7, seed và quy trình khởi tạo của lượt fork gốc, epoch 650, thứ tự fold và cách chấm đã khóa. Báo từng fold và trung bình năm fold để đối chiếu với F1 0,5970 trong Hình 4a; ghi rõ năm fold fork phủ 1.340 ID khác nhau và cùng để riêng 158 ID. Kết quả đó sẽ cho biết khoảng cách tới hình công bố trên phân hoạch này trước khi cân nhắc thêm đối chứng round 2.

Tái chạy bằng `replay_v20_fork_anchor.py --fit-only --capture-gip`, sau đó dùng `run_v20_round2_fork_split.py --seed 1 --scalar-fit` với từng cờ `--fit-gip-f64` và `--fork-gip` trong môi trường Haswell một luồng đã ghi ở trên. [GIP và mặt nạ](../paper_repro/evidence/figure4/fork-round2/fork-fit-gip.npz) · [Đối chứng 1.072](../paper_repro/evidence/figure4/fork-round2/round2-fork-split-seed1-scalar-fit-fit-gip-f64.json) · [Nguồn 5.004](../paper_repro/evidence/figure4/fork-round2/round2-fork-split-seed1-scalar-fit-fork-gip.json)

### Hình 4a v2.0 · Đo mô hình đầy đủ của fork sau khi che, trên cả năm fold

Phép đo chính dùng fork `07fd964`, K=7, seed 1, bốn attention head, 14 luồng CPU và epoch 650 đã chốt. Hàm chính khởi tạo mô hình mới cho mỗi fold, dùng tiếp trạng thái ngẫu nhiên từ fold trước. Lần chạy liên tục tái tạo đúng fold 1 cũ, hoàn tất fold 2 rồi dừng đầu fold 3 do lỗi truy cập bộ nhớ ở `c10.dll`. Windows ghi nhận thiếu bộ nhớ ảo cùng thời điểm. Khi phục hồi, mỗi fold chạy trong một tiến trình riêng, lưu trạng thái Python, NumPy và PyTorch ngay sau chấm điểm rồi khôi phục trước khi dựng mô hình fold kế tiếp. Toàn bộ ma trận điểm 268 × 5, ID, nhãn và P/R/F1 của cả hai fold đầu khớp từng phần tử với lần chạy liên tục. Các thành phần loss epoch đầu của fold 3 khớp log trước sự cố tới bốn chữ số thập phân.

Năm tập test cùng kích thước 268 và rời nhau. Dựng lại thứ tự shuffle bằng seed 1 khớp cả năm danh sách test. Loader chia 1.498 cặp có loại thành các khối 149, lấy 9 khối đầu (1.341 cặp) rồi dùng 5 × 268 cặp để chạy CV. Trong 158 ID nằm ngoài CV, 149 thuộc tập test độc lập do loader định nghĩa, 8 dư ở lần chia đầu và 1 dư ở lần chia sau. Tổng support của loại 1/2/3/4 trên 1.340 ID test là 329/139/264/608.

Mỗi fold dùng 1.072 cặp có loại để fit. Mặt nạ tác động lên ma trận loại dùng trong đặc trưng và cạnh HGT, đồng thời loại các liên kết có loại ngoài fit khỏi nguồn GIP miRNA. GIP giữ 5.004 liên kết gồm 1.072 liên kết fit và 3.932 liên kết nền. Các view tương đồng lưu sẵn khác và trọng số lớp dùng quy tắc của fork. Đại lượng chính là trung bình đều P/R/F1 của năm fold. Trong mỗi fold, P là tỷ lệ trúng loại cuối CSV, R là trung bình recall của bốn loại và F1 là trung bình điều hòa của P và R.

| Fold | Số trúng / test | Top-1 P | Top-1 R | Top-1 F1 |
|---|---:|---:|---:|---:|
| 1 | 136 / 268 | 0,50746 | 0,54725 | 0,52660 |
| 2 | 130 / 268 | 0,48507 | 0,53836 | 0,51033 |
| 3 | 135 / 268 | 0,50373 | 0,55063 | 0,52614 |
| 4 | 139 / 268 | 0,51866 | 0,58024 | 0,54772 |
| 5 | 132 / 268 | 0,49254 | 0,54932 | 0,51938 |
| Trung bình đều | 672 / 1.340 | 0,50149 | 0,55316 | 0,52604 |
| Hình 4a, mô hình đầy đủ | | 0,56420 | 0,63410 | 0,59700 |
| Chênh lệch trung bình so với hình | | −0,06271 | −0,08094 | −0,07096 |

Cả ba sai lệch tuyệt đối đều dưới dung sai 0,1 đã nêu cho nghiên cứu. F1 của fold đầu cao hơn trung bình năm fold 0,00057. Scorer độc lập dựng ma trận nhầm lẫn từ bốn cột điểm loại, xác nhận không có ID test trùng và khôi phục cả 15 chỉ số mà fork trả về trong sai số số học 10⁻¹⁴. Trong 608 mẫu của mã 4, chỉ 212 mẫu được đoán đúng. Số tương ứng cho ba mã còn lại là 201/329, 78/139 và 181/264. Hình 4a thiếu số trúng và support theo loại để quy chênh lệch với bài cho riêng một mã.

**Phạm vi kết luận.** Đạt mức xấp xỉ định lượng cho hàng mô hình đầy đủ v2.0 dưới giao thức fork đã che. Fold, đặc trưng và scorer đúng phiên bản của lượt tác giả vẫn chưa được xác nhận. Log fork lịch sử ghi F1 0,59094 với đầu vào gốc. Chênh lệch 0,06491 so với lượt đã che gồm cả khác biệt giữa hai lần chạy. Đối chứng trực tiếp có giá trị tiếp theo là đo fork đầu vào gốc trên cùng năm fold cục bộ, ghép cùng ID, nhãn và mốc 650 rồi tính hiệu F1 và số dự đoán đổi đúng/sai từng fold. Mục đích là định lượng tác động gộp của che ma trận loại và tính lại GIP. Điểm từ lượt đầu vào gốc có nhãn test xuất hiện trong đặc trưng nút.

Để chấm lại từ điểm đã lưu, dùng `.venv/Scripts/python -B paper_repro/evidence/figure4/score_v20_masked_fork.py`. Chạy `replay_v20_fork_anchor.py --fit-only --all-folds` để tiếp tục từ fold gần nhất có đủ điểm, chỉ số và trạng thái ngẫu nhiên. [Kết quả và số trúng từng loại](../paper_repro/evidence/figure4/fork-round2/fork-fit-only-five-folds.json) · [Mã chấm](../paper_repro/evidence/figure4/score_v20_masked_fork.py) · [Mã chạy](../paper_repro/evidence/figure4/replay_v20_fork_anchor.py)

### Hình 4a v2.0 · Đối chứng đầu vào gốc và đầu vào đã che trên cùng 1.340 cặp

Giữ fork `07fd964`, K=7, seed 1, epoch 650, đúng ID và thứ tự fit/test trong từng fold. Chấm theo loại cuối CSV. Ở đầu vào gốc, ma trận loại có 1.498 cặp và nguồn GIP có 5.430 liên kết. Che đầu vào giữ 1.072 cặp có loại và 5.004 liên kết nguồn GIP trong mỗi fold. Can thiệp này đồng thời thay đặc trưng nút, đồ thị khởi tạo và các cặp dương/âm cho loss đối sánh liên view.

Đo theo hai cách. Trước hết chạy mỗi cấu hình theo đúng chuỗi trạng thái ngẫu nhiên riêng của năm fold. Sau đó, ở fold có trạng thái đầu khác nhau, chạy thêm mô hình đầu vào gốc từ trạng thái Python, NumPy và PyTorch đã lưu ngay trước khi khởi tạo mô hình của lượt che. Fold 1 dùng chung seed và cùng đường khởi tạo nên tái sử dụng chính lượt gốc. Phép so thứ hai cố định cả khởi tạo từng fold; bên trong fold, việc đổi tập cặp âm của loss đối sánh vẫn tác động đến phép lấy mẫu. Mọi kết quả dùng trung bình đều qua năm fold và cùng scorer.

| Fold | F1 gốc tuần tự | F1 gốc khởi tạo chung | F1 đã che | Hiệu F1 khi che ở khởi tạo chung | Số đổi dự đoán | Sai → đúng | Đúng → sai |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0,55860 | 0,55860 | 0,52660 | −0,03200 | 93 | 27 | 37 |
| 2 | 0,56379 | 0,54900 | 0,51033 | −0,03867 | 71 | 21 | 28 |
| 3 | 0,57381 | 0,56924 | 0,52614 | −0,04310 | 70 | 23 | 30 |
| 4 | 0,59578 | 0,56424 | 0,54772 | −0,01651 | 85 | 31 | 31 |
| 5 | 0,57334 | 0,58770 | 0,51938 | −0,06832 | 81 | 21 | 38 |
| Trung bình F1 hoặc tổng số cặp | 0,57306 | 0,56576 | 0,52604 | −0,03972 | 400 | 123 | 164 |

| Mốc so sánh | Top-1 P | Top-1 R | Top-1 F1 |
|---|---:|---:|---:|
| Hình 4a, v2.0 đầy đủ | 0,56420 | 0,63410 | 0,59700 |
| Fork cục bộ, đầu vào gốc tuần tự | 0,54552 | 0,60382 | 0,57306 |
| Fork cục bộ, đầu vào gốc khởi tạo chung với lượt che | 0,53209 | 0,60456 | 0,56576 |
| Fork cục bộ, đã che | 0,50149 | 0,55316 | 0,52604 |

**Kiểm theo ID.** Trong 1.340 cặp test phân biệt, giá trị tại vị trí của từng cặp trong đặc trưng nút ngay trước forward đầu khớp chính xác nhãn loại ở cả hai lượt đầu vào gốc và bằng 0 ở lượt đã che. Chấm lại riêng bốn cột điểm loại trên cùng ID khớp P/R/F1 của từng fold tới 10⁻¹⁴. Khi chạy tuần tự, che đầu vào đổi 402 dự đoán, 111 cặp chuyển sang đúng và 170 cặp chuyển sang sai, F1 giảm trung bình 0,04703. Giữa hai chuỗi tuần tự, trạng thái cuối của NumPy và Python khớp ở mọi fold, còn PyTorch khác ở mọi fold. Bốn lượt đối chứng bổ sung khôi phục trạng thái cuối fold trước của nhánh đã che.

**Khi khởi tạo chung từng fold.** Số trúng giảm ròng 41 cặp (713 xuống 672). Số trúng của mã 1–4 lần lượt từ 224/92/187/210 thành 201/78/181/212 trên support 329/139/264/608. Riêng fold 4 cùng trúng 139/268 nhưng macro-recall giảm từ 0,61860 xuống 0,58024. F1 giảm ở cả năm fold. Chênh lệch này đo tác động gộp của thay ma trận loại và nguồn GIP trên phân hoạch cục bộ và một seed.

**Diễn giải.** Đầu vào gốc tuần tự thấp hơn F1 Hình 4a 0,02394 và thấp hơn log fork lịch sử 0,01788. Đầu vào đã che thấp hơn hình 0,07096. Cả hai mức lệch đều dưới dung sai 0,1 của nghiên cứu, dù quy trình gốc đưa nhãn test vào đặc trưng. Độ gần con số công bố vì thế chưa xác nhận cách tác giả giữ kín nhãn hoặc chia fold. Đối chứng tiếp theo có thể giữ ma trận loại đã che, phục hồi riêng GIP gốc 5.430 liên kết và dùng đúng trạng thái khởi tạo từng fold ở trên. So nhánh đó với hai đầu mút sẽ tách được hai chênh lệch dọc theo trình tự can thiệp này.

Từ thư mục gốc, dùng Python của dự án chạy `paper_repro/evidence/figure4/replay_v20_fork_anchor.py --all-folds`, sau đó thêm `--matched-starts` cho đối chứng. Chấm từ các tệp điểm bằng `paper_repro/evidence/figure4/score_v20_masked_fork.py --paired` và `--matched-starts`. [Số liệu chạy tuần tự](../paper_repro/evidence/figure4/fork-round2/fork-original-vs-masked-five-folds.json) · [Số liệu khởi tạo chung](../paper_repro/evidence/figure4/fork-round2/fork-matched-start-vs-masked-five-folds.json)

### Hình 4a v2.0 · Phục hồi riêng GIP gốc khi đã che ma trận loại

Giữ K=7, seed 1, 650 epoch và trạng thái khởi tạo từng fold của đối chứng đã che. Mỗi fold dùng 1.072 cặp fit, 268 cặp test và cùng 158 cặp ngoài CV. Nhánh mới chỉ giữ loại của các cặp fit trong đặc trưng nút và khi dựng cạnh miRNA–bệnh. Thay riêng view GIP miRNA bằng ma trận `M_GSM.txt` của fork ở commit `07fd964`. Nguồn GIP này chứa 5.430 liên kết, trong đó có 268 cặp test và 158 cặp ngoài CV của từng fold. Chúng có thông tin tồn tại trong nguồn GIP dù mã loại trực tiếp đã được che. Nhánh đã che cả hai đầu vào dùng GIP tính lại trên 5.004 liên kết sau khi loại đúng 426 cặp này.

Đối chiếu trên cùng ID theo thứ tự can thiệp đã ghi ở lượt trước. Từ đầu vào gốc, bước thứ nhất che ma trận loại trong khi giữ GIP gốc. Bước thứ hai thay GIP gốc bằng GIP đã che trong khi giữ nguyên ma trận loại đã che. Mỗi hiệu F1 là trung bình đều qua năm fold; tổng hai hiệu khôi phục đúng chênh lệch giữa hai đầu mút.

| Fold | F1 đầu vào gốc | F1 che loại, GIP gốc | F1 che cả hai | Δ F1 che loại ở GIP gốc | Δ F1 che GIP sau khi đã che loại |
|---|---:|---:|---:|---:|---:|
| 1 | 0,55860 | 0,55484 | 0,52660 | −0,00376 | −0,02823 |
| 2 | 0,54900 | 0,49575 | 0,51033 | −0,05325 | +0,01458 |
| 3 | 0,56924 | 0,52476 | 0,52614 | −0,04447 | +0,00137 |
| 4 | 0,56424 | 0,55609 | 0,54772 | −0,00815 | −0,00836 |
| 5 | 0,58770 | 0,52397 | 0,51938 | −0,06374 | −0,00459 |
| Trung bình | 0,56576 | 0,53108 | 0,52604 | −0,03467 | −0,00505 |

Che ma trận loại khi giữ GIP gốc làm F1 giảm ở cả năm fold. Trong 392 cặp đổi dự đoán, 122 cặp chuyển sang đúng và 157 cặp chuyển sang sai. Sau đó che thêm 426 liên kết khỏi nguồn GIP làm F1 giảm ở ba fold và tăng ở hai fold. Có 160 cặp đổi dự đoán ở bước này, 49 chuyển sang đúng và 55 chuyển sang sai. Số trúng lần lượt là 713, 678 và 672 trên 1.340 cặp. Trên thứ tự can thiệp đã khóa, bước che ma trận loại chiếm khoảng 87% mức giảm F1 0,03972. Bước này thay cả đặc trưng nút, cạnh đồ thị và mặt nạ dùng trong loss đối sánh.

Đã kiểm ma trận GIP gốc tại forward bằng cách đối chiếu với ma trận float32 đọc từ tệp ở commit nguồn. Đã ghép và chấm lại độc lập 1.340 ID từ ba bộ dự đoán, kiểm P/R/F1 và các chuyển đổi đúng/sai từng fold. Hai cấu hình đã che loại có trạng thái Python, NumPy và PyTorch cuối fold khớp nhau ở cả năm fold.

**Phạm vi và bước tiếp.** Kết luận trên áp dụng cho fork v2.0, một seed và trình tự che loại trước, che GIP sau. Để đo tương tác giữa hai thay đổi, cấu hình còn thiếu là giữ ma trận loại gốc và chỉ che nguồn GIP, dùng lại đúng năm trạng thái khởi tạo. So đủ bốn cấu hình sẽ cho biết tác động của GIP thay đổi bao nhiêu khi nhãn loại xuất hiện trong đầu vào. F1 tham chiếu cho điều kiện đã che cả hai vẫn là 0,52604, thấp hơn Hình 4a 0,07096.

Tái chấm bằng `.venv/Scripts/python -B paper_repro/evidence/figure4/score_v20_fork_gip.py`. Lệnh huấn luyện dùng `replay_v20_fork_anchor.py --fit-only --all-folds --original-gip`. [Điểm từng fold, số cặp đổi dự đoán và dấu kiểm GIP](../paper_repro/evidence/figure4/fork-round2/fork-gip-decomposition-five-folds.json)

### Hình 4a v2.0 · Tương tác giữa che ma trận loại và che nguồn GIP

Đo cấu hình thứ tư theo kế hoạch ở lượt trước. Đặc trưng nút và cạnh miRNA–bệnh dùng ma trận loại đủ 1.498 cặp. Riêng GIP miRNA được tính lại từ 5.004 liên kết, đã bỏ 268 cặp test và 158 cặp ngoài CV của fold. Giữ cùng trạng thái khởi tạo, seed 1, K=7, bốn head và epoch 650 với ba cấu hình đã chấm. Mỗi fold vẫn fit trên 1.072 ID dương và chấm 268 ID test theo mã loại cuối CSV.

Quy ước chiều hiệu là F1 sau khi che trừ F1 trước khi che. Tương tác bằng hiệu do che GIP khi loại đã che trừ hiệu do che GIP khi loại còn hiện. Đại lượng này cũng bằng hiệu do che loại ở GIP đã che trừ hiệu do che loại ở GIP gốc. Các hiệu được tính trên cùng fold trước khi lấy trung bình đều năm fold.

| Fold | F1 loại gốc, GIP đã che | Δ che GIP khi loại còn hiện | Δ che GIP khi loại đã che | Tương tác |
|---|---:|---:|---:|---:|
| 1 | 0,55503 | −0,00357 | −0,02823 | −0,02466 |
| 2 | 0,54631 | −0,00269 | +0,01458 | +0,01727 |
| 3 | 0,58961 | +0,02037 | +0,00137 | −0,01900 |
| 4 | 0,57884 | +0,01460 | −0,00836 | −0,02296 |
| 5 | 0,56946 | −0,01824 | −0,00459 | +0,01366 |
| Trung bình | 0,56785 | +0,00209 | −0,00505 | −0,00714 |

| F1 trung bình năm fold | GIP gốc | GIP đã che | Δ khi che GIP |
|---|---:|---:|---:|
| Ma trận loại gốc | 0,56576 | 0,56785 | +0,00209 |
| Ma trận loại đã che | 0,53108 | 0,52604 | −0,00505 |
| Δ khi che loại | −0,03467 | −0,04181 | |

Che ma trận loại làm giảm F1 ở cả năm fold với cả hai nguồn GIP. Khi mã loại còn hiện, che GIP làm 101 cặp đổi dự đoán, gồm 33 cặp chuyển sang đúng và 32 cặp chuyển sang sai. Khi mã loại đã che, số tương ứng là 160, 49 và 55. Tương tác trung bình là −0,00714, với ba fold âm và hai fold dương. Tỷ lệ 87% ở lượt trước mô tả thứ tự che loại trước. Đảo thứ tự cho +0,00209 ở bước che GIP rồi −0,04181 ở bước che loại. Cả hai trình tự đều kết thúc ở chênh lệch tổng −0,03972.

Đã tính lại GIP từng fold độc lập từ CSV của fork bằng bình phương khoảng cách Euclid. Mặt nạ loại đúng 426 cặp có loại ngoài fit và hash kernel float32 khớp ma trận dùng trong mô hình. Toàn bộ 1.340 mã loại test xuất hiện trong đặc trưng của cấu hình mới như thiết kế. Đã chấm lại đủ bốn cấu hình bằng ID và kiểm tương tác từng fold. Trạng thái ngẫu nhiên cuối fold khớp giữa hai nguồn GIP khi giữ nguyên ma trận loại ở cả hai điều kiện.

**Quyết định.** Khép phép tách hai nguồn thông tin trên phân hoạch này. Mốc v2.0 khi che cả hai vẫn là F1 0,52604, thấp hơn 0,07096 so với mô hình đầy đủ ở Hình 4a. Ưu tiên tiếp theo là kiểm ablation HGT trên chính năm fold fork đã che. Cố định trước cách bỏ HGT theo mã fork, so với hàng đầy đủ vừa đo, báo từng fold và đối chiếu hướng thay đổi với mức −0,04870 trong hình. Đây là câu hỏi khác với việc hai điểm F1 tuyệt đối có cùng nằm trong dung sai 0,1.

Chạy cấu hình thứ tư bằng `replay_v20_fork_anchor.py --all-folds --mask-gip-only`, chấm bằng `score_v20_fork_gip.py --factorial` trong `paper_repro/evidence/figure4`. [Toàn bộ số liệu và các phép so theo ID](../paper_repro/evidence/figure4/fork-round2/fork-gip-factorial-five-folds.json)

### Hình 4a v2.0 · Bỏ HGT trên năm fold fork đã che đầu vào

Đại lượng chính đã chốt là F1 khi bỏ HGT trừ F1 mô hình đầy đủ trên cùng fold, rồi lấy trung bình đều năm fold. Hình 4a cho 0,54830 − 0,59700 = −0,04870. Giữ seed 1, K=7, bốn head, 650 epoch, quy tắc chấm loại cuối CSV và trạng thái ngẫu nhiên trước khởi tạo của mô hình đầy đủ ở từng fold. Mỗi lượt fit trên 1.072 cặp có loại. Nguồn GIP chỉ giữ 5.004 liên kết. Ma trận loại trong đặc trưng nút và đồ thị ban đầu chỉ dùng loại thuộc tập fit.

Dùng chế độ `no_hgt` của fork ở `07fd964`, cùng định nghĩa với log ablation fork lịch sử. Chế độ này giữ hai phép biến đổi nút sau bước hợp nhất view rồi chuyển đầu ra của chúng vào bộ dự đoán. Đã gắn bộ đếm lên các tầng HGT và đầu vào bộ dự đoán để kiểm đường truyền thực tế khi huấn luyện và chấm. Hai nhánh có thể tiêu thụ số ngẫu nhiên khác nhau sau khi bắt đầu huấn luyện.

| Fold | F1 đầy đủ | F1 bỏ HGT | Hiệu F1 | Đổi dự đoán | Sai → đúng | Đúng → sai |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0,52660 | 0,57990 | +0,05330 | 101 | 43 | 30 |
| 2 | 0,51033 | 0,54452 | +0,03419 | 77 | 35 | 25 |
| 3 | 0,52614 | 0,57568 | +0,04954 | 90 | 35 | 25 |
| 4 | 0,54772 | 0,51276 | −0,03497 | 90 | 28 | 38 |
| 5 | 0,51938 | 0,57232 | +0,05294 | 91 | 37 | 21 |
| Trung bình F1 hoặc tổng cặp | 0,52604 | 0,55704 | +0,03100 | 449 | 178 | 139 |

Trên 1.340 ID test riêng biệt, số trúng tăng từ 672 lên 711. Thay đổi số trúng của mã 1–4 là +58/+4/−17/−6. Khi bỏ HGT, Top‑1 precision tăng từ 0,50149 lên 0,53060, macro-recall tăng từ 0,55316 lên 0,58642. Tính lại P/R/F1 độc lập từ điểm theo ID khớp cả hai nhánh trên cả năm fold. Mỗi fold bỏ HGT ghi nhận 0 lượt gọi tầng HGT. Cả 650 lượt huấn luyện và một lượt test đều đưa trực tiếp hai tensor đầu ra của các phép biến đổi nút vào predictor. Lần lượt bỏ từng fold ra khỏi phép tổng hợp cho hiệu F1 trung bình từ +0,02543 đến +0,04749.

**Đối chiếu kết luận.** F1 bỏ HGT 0,55704 chỉ cao hơn mốc 0,54830 của hình 0,00874. Tuy nhiên, bỏ HGT làm F1 fork tăng trung bình 0,03100, trong khi bài ghi giảm 0,04870, chênh nhau 0,07970. Hướng thay đổi ở fork đã che giống log fork lịch sử (+0,0557); chỉ fold 4 của lượt hiện tại cho hiệu âm. Với định nghĩa ablation này, hai mức F1 tuyệt đối đạt dung sai 0,1, còn chiều tác động của HGT trong hình chưa tái hiện được. Kết luận giới hạn ở một seed và một phân hoạch của fork.

**Ưu tiên tiếp theo.** Bài mô tả việc đưa embedding hợp nhất trực tiếp vào bộ dự đoán. Trong fork, hai phép affine theo loại nút vẫn hoạt động ở nhánh vừa đo. Kiểm riêng cách đọc trực tiếp này trên cùng phân hoạch: cho embedding hợp nhất đi thẳng vào predictor, xác nhận tensor tại đầu vào, giữ seed, mốc epoch và scorer. Đối chiếu cả với mô hình đầy đủ và với nhánh giữ phép affine. Phép thử trước trên round 2 có trainer và quy tắc chọn checkpoint khác. [Mô tả ablation trong bài](../_pdf_text/p29.txt) · [Mã forward fork](https://github.com/hoangtien07/DHGCMDA-fork/blob/07fd964/hetero_model.py#L875)

Chạy bằng `replay_v20_fork_anchor.py --fit-only --all-folds --no-hgt` và chấm bằng `score_v20_masked_hgt.py` trong `paper_repro/evidence/figure4`. [Điểm từng fold, số đếm theo loại và kiểm tra forward](../paper_repro/evidence/figure4/fork-round2/fork-fit-only-hgt-five-folds.json)

### Hình 4a v2.0 · Đưa đầu ra hợp nhất trực tiếp vào predictor của fork đã che

Theo mô tả ablation trong bài, thử bỏ cả HGT và hai phép biến đổi tuyến tính theo loại nút nằm sau bước hợp nhất. Nhánh mới xuất phát từ chế độ `no_hgt` ở commit `07fd964`. Sau khi mô hình đã khởi tạo, thay hai lớp tuyến tính 256→256 bằng hàm đồng nhất. Cách này giữ khởi tạo của các lớp dùng chung và loại 131.584 tham số của hai lớp khỏi đường dự đoán và hạng L2 của mô hình. Giữ dòng khởi tạo của từng fold đầy đủ, seed 1, K=7, epoch 650 và cùng đầu vào đã che như phép so trước. Việc bỏ hai lớp làm thay đổi hàm dự đoán ngay từ đầu, cũng như quỹ đạo học sau đó.

So chính là F1 của đường trực tiếp trừ mô hình đầy đủ; mốc trong hình là −0,04870. So phụ là đường trực tiếp trừ nhánh bỏ HGT còn giữ hai lớp tuyến tính, trên đúng các ID của từng fold. Dùng bộ đếm để kiểm số lượt gọi HGT và đối chiếu đối tượng tensor của từng đầu ra hợp nhất miRNA và bệnh với hai đầu vào của predictor.

| Fold | F1 đầy đủ | F1 bỏ HGT, giữ phép tuyến tính | F1 bỏ HGT, trực tiếp | Trực tiếp trừ đầy đủ | Trực tiếp trừ giữ tuyến tính |
|---|---:|---:|---:|---:|---:|
| 1 | 0,52660 | 0,57990 | 0,64437 | +0,11777 | +0,06447 |
| 2 | 0,51033 | 0,54452 | 0,53253 | +0,02220 | −0,01200 |
| 3 | 0,52614 | 0,57568 | 0,55398 | +0,02784 | −0,02170 |
| 4 | 0,54772 | 0,51276 | 0,52999 | −0,01774 | +0,01723 |
| 5 | 0,51938 | 0,57232 | 0,57358 | +0,05420 | +0,00126 |
| Trung bình | 0,52604 | 0,55704 | 0,56689 | +0,04086 | +0,00986 |

So với mô hình đầy đủ, đường trực tiếp tăng F1 ở 4/5 fold. Lần lượt bỏ một fold cho hiệu trung bình bốn fold còn lại từ +0,02163 tới +0,05550. Trong 458 cặp đổi dự đoán, 181 cặp chuyển sang đúng và 145 cặp chuyển sang sai. F1 trực tiếp cao hơn mốc bỏ HGT của Hình 4a 0,01859. Hiệu bỏ HGT lại lệch +0,08956 so với mức giảm −0,04870 trong hình.

So với nhánh bỏ HGT giữ hai lớp tuyến tính, đường trực tiếp đổi dự đoán trên 263 cặp, với 85 cặp chuyển sang đúng và 88 cặp chuyển sang sai. Top‑1 precision giảm 0,00224, macro-recall tăng 0,02553 và F1 trung bình tăng 0,00986. Số trúng của bốn mã loại thay đổi −11/+20/+4/−16; tổng số trúng là 708 so với 711. Riêng bỏ fold 1 khỏi so sánh làm hiệu F1 trung bình của đường trực tiếp so với nhánh giữ tuyến tính chuyển thành −0,00380. Khác biệt nhỏ giữa hai cách bỏ HGT phụ thuộc fold.

Đã kiểm đường trực tiếp trên từng fold. Cả 650 lần huấn luyện và một lần test đều chuyển đúng hai đối tượng tensor sau hợp nhất vào predictor, số lượt gọi HGT bằng 0. Chấm lại độc lập từ xác suất sắp theo ID khớp cả ba nhánh trên 1.340 cặp.

**Quyết định.** Với một seed, đầu vào đã che và các fold của fork, cả hai cách đọc ablation HGT đều cho hiệu trung bình ngược chiều Hình 4a. Việc giữ hai lớp tuyến tính chưa giải thích được sự đảo chiều. Khép giả thuyết này trên cấu hình đã đo. Ưu tiên kiểm ablation học đối sánh (CL) trên cùng năm fold: giữ bộ mã hóa, đặt đóng góp của cả loss nội view và liên view vào tổng loss bằng 0, xác nhận bằng giá trị trong lúc học rồi so với mức giảm F1 0,0238 của hình. Đây là phép thử tái hiện một hàng khác của Hình 4a.

Chạy bằng `replay_v20_fork_anchor.py --fit-only --all-folds --no-hgt --direct-fusion` và chấm bằng `score_v20_masked_hgt.py --direct-fusion` trong `paper_repro/evidence/figure4`. [Kết quả từng fold, số trúng từng loại và kiểm tensor](../paper_repro/evidence/figure4/fork-round2/fork-fit-only-direct-fusion-five-folds.json)

### Hình 4a v2.0 · Tắt đóng góp của loss đối sánh trên năm fold đã che

Đại lượng chính đã khóa là Top‑1 F1 của nhánh bỏ CL trừ mô hình đầy đủ, chấm theo loại cuối CSV ở epoch 650 rồi lấy trung bình đều năm fold. Hình 4a cho hiệu 0,5732 − 0,5970 = −0,0238. Dùng fork ở `07fd964`, seed 1, K=7, bốn head, 14 luồng CPU và cùng trạng thái ngẫu nhiên trước khởi tạo như mô hình đầy đủ của từng fold. Các mã loại ngoài fit đã che trong đặc trưng và cạnh miRNA–bệnh. Nguồn GIP chỉ dùng 5.004 liên kết sau khi loại 426 cặp có loại ngoài fit.

Ở chế độ `no_cl`, fork vẫn chạy bộ mã hóa và tính các biểu thức đối sánh nội view, liên view. Ngay trước khi trả kết quả forward, fork thay cả hai hạng CL tổng hợp (phía miRNA và phía bệnh) bằng hai tensor vô hướng độc lập có giá trị 0. Phép đo kiểm giá trị và việc hai tensor này không nối về tham số mô hình, đồng thời kiểm chúng được cộng vào đúng tổng loss có gọi backward. Loss dự đoán, tái dựng và L2 vẫn hoạt động. Bài báo mô tả bỏ hai mô-đun đối sánh; phép thử ở đây đo việc tắt đóng góp huấn luyện của chúng theo mã fork. [Mô tả trong bài](../_pdf_text/p29.txt)

| Fold | F1 đầy đủ | F1 tắt loss CL | Hiệu F1 | Đổi dự đoán | Sai → đúng | Đúng → sai |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 0,52660 | 0,58831 | +0,06171 | 90 | 42 | 21 |
| 2 | 0,51033 | 0,52335 | +0,01302 | 72 | 27 | 20 |
| 3 | 0,52614 | 0,56413 | +0,03800 | 64 | 28 | 16 |
| 4 | 0,54772 | 0,51155 | −0,03617 | 78 | 23 | 32 |
| 5 | 0,51938 | 0,55985 | +0,04047 | 65 | 28 | 16 |
| Trung bình F1 hoặc tổng số cặp | 0,52604 | 0,54944 | +0,02340 | 369 | 148 | 105 |

Top‑1 precision tăng từ 0,50149 lên 0,53358 và macro-recall tăng từ 0,55316 lên 0,56661. Số trúng theo mã 1–4 thay đổi +6/−5/−4/+46, tổng số trúng tăng từ 672 lên 715. Quá trình backward đã đi qua hai tensor CL bằng 0 ở đủ 3.250 bước huấn luyện trên năm fold. Đã chấm lại độc lập hai nhánh từ xác suất theo ID của 1.340 cặp và tính lại số cặp đổi đúng/sai. Khi lần lượt bỏ một fold, hiệu F1 trung bình trên bốn fold còn lại từ +0,01383 đến +0,03830.

**Diễn giải.** F1 của nhánh tắt CL thấp hơn mốc 0,57320 của hình một lượng 0,02376. Tuy nhiên, F1 tăng ở 4/5 fold, cho hiệu trung bình +0,02340 so với −0,02380 của tác giả, chênh hai hiệu là +0,04720. Với seed và phân hoạch này, fork đạt dung sai 0,1 ở hai điểm F1 tuyệt đối nhưng chưa tái hiện chiều tác động của CL. Điều kiện đã che đầu vào, cách tắt loss của fork và thiếu danh sách fold của tác giả giới hạn kết luận.

**Ưu tiên tiếp theo.** Kiểm độ nhạy theo seed huấn luyện trước khi diễn giải thêm cơ chế. Chọn trước seed 1234, giữ nguyên năm danh sách fit/test của seed chia dữ liệu 1 và chạy cả hai nhánh đầy đủ/tắt CL từ cùng trạng thái trước khởi tạo trong mỗi fold. So hiệu F1 ghép cặp với +0,02340 ở seed 1 và −0,02380 của bài. Tách seed huấn luyện khỏi seed chia dữ liệu để chỉ thay một yếu tố.

Chạy bằng `replay_v20_fork_anchor.py --fit-only --all-folds --no-cl` và chấm bằng `score_v20_masked_cl.py` trong `paper_repro/evidence/figure4`. [Điểm, số trúng theo loại và kiểm loss từng fold](../paper_repro/evidence/figure4/fork-round2/fork-fit-only-cl-five-folds.json)

### Hình 4a v2.0 · Đổi seed huấn luyện và giữ nguyên năm fold

Phép thử dùng seed huấn luyện 1234 đã chọn ở mục trước. Mã chuẩn bị dữ liệu vẫn dùng seed 1 và đối chiếu danh sách cặp dương fit/test theo đúng thứ tự với phân hoạch đã lưu. Sau bước chia dữ liệu ở fold 1, đặt seed 1234 cho Python, NumPy và PyTorch. Từ fold 2, cả hai nhánh cùng lấy trạng thái của ba bộ sinh số ngẫu nhiên ở cuối fold trước của mô hình đầy đủ. So sánh SHA-256 của toàn bộ tham số ngay trước bước huấn luyện đầu tiên của hai nhánh ở từng fold. Seed huấn luyện chi phối cả khởi tạo và các thao tác ngẫu nhiên khi huấn luyện, gồm lấy mẫu cặp âm. Hiệu F1 được tính bằng F1 tắt CL trừ F1 đầy đủ trên từng fold, rồi lấy trung bình đều năm hiệu.

Để chạy, dùng `replay_v20_fork_anchor.py --fit-only --all-folds --train-seed 1234` lần lượt cho nhánh đầy đủ và nhánh thêm `--no-cl`. Dùng `score_v20_masked_cl.py --train-seed 1234` để chấm từ điểm đã lưu.

| Fold, seed 1234 | F1 đầy đủ | F1 tắt CL | Hiệu F1 |
|---|---:|---:|---:|
| 1 | 0,48895 | 0,60261 | +0,11367 |
| 2 | 0,53558 | 0,50641 | −0,02916 |
| 3 | 0,50719 | 0,56860 | +0,06141 |
| 4 | 0,52430 | 0,58832 | +0,06402 |
| 5 | 0,49255 | 0,46480 | −0,02775 |
| Trung bình | 0,50971 | 0,54615 | +0,03644 |

Đã chấm lại hai nhánh từ điểm từng ID và đối chiếu với scorer của fork trên đủ mười lượt. Hash tham số khởi tạo khớp trong từng cặp nhánh ở cả năm fold. Trên 1.340 cặp test riêng biệt, tắt CL làm 173 cặp chuyển từ sai sang đúng và 108 cặp chuyển từ đúng sang sai, số trúng tăng từ 646 lên 711. Macro-recall tăng từ 0,54129 lên 0,56315. Khi lần lượt bỏ từng fold khỏi phép tính, hiệu F1 trung bình còn từ +0,01713 đến +0,05284.

Ở seed 1234, F1 đầy đủ cách số trong hình 0,08729 và F1 tắt CL cách 0,02705. Cả hai nằm trong dung sai tuyệt đối 0,1. Hiệu trung bình dương ở cả seed 1 (+0,02340) và seed 1234 (+0,03644), trái chiều với −0,02380 trong hình. Hai seed dùng chung một phân hoạch. Kết quả cho thấy đổi seed huấn luyện sang 1234 chưa giải thích được sai khác về chiều tác động. Tác động trên từng fold còn biến động.

Ưu tiên tiếp theo là kiểm nghĩa của thao tác bỏ hai mô-đun CL trong Hình 4a. Trên cùng một batch, khởi tạo và trạng thái ngẫu nhiên, đối chiếu nhánh tắt loss hiện tại với phép bỏ tính các hạng đối sánh nhưng giữ đủ hai embedding trước hợp nhất. Ghi nhận tensor đầu tiên sai khác và gradient của tham số dùng chung trước khi quyết định chạy thêm năm fold. Nhánh `no_cl_rebuild` của fork gán embedding của view thứ hai bằng embedding của view đầu, nên thay đồng thời cả thông tin đưa vào bước hợp nhất. [Kết quả và hash theo fold](../paper_repro/evidence/figure4/fork-round2/fork-fit-only-cl-seed1234-five-folds.json)

### Hình 4a v2.0 · Bỏ tính loss CL ở bước AdamW đầu

Fork `07fd964`, fold 1 đã che, seed chia 1, seed huấn luyện 1234. Dùng cùng 1.072 cặp dương fit, 268 cặp dương test và khớp hash tham số đầu với lượt 650 epoch đã lưu. Nhánh tham chiếu dùng `no_cl` gốc. Hai nhánh đối chứng giữ cả bốn encoder và toàn bộ tham số trong L2, bỏ các phép chiếu và tính loss đối sánh nội view, bỏ gọi loss liên view. Một nhánh để luồng ngẫu nhiên chạy tự nhiên, nhánh còn lại đặt trạng thái PyTorch CPU bằng trạng thái nhánh gốc ngay trước decoder miRNA. Chỉ quan sát một bước cập nhật thật của trainer.

| So với nhánh tắt loss gốc | Bỏ tính CL | Bỏ tính CL và đồng bộ ngẫu nhiên |
|---|---:|---:|
| Sai khác tuyệt đối lớn nhất ở bốn embedding và hai đầu ra hợp nhất | 0 | 0 |
| Sai khác tại dropout đầu tiên của decoder | 0,886112 | 0 |
| Sai khác lớn nhất ở logits loại sau chia nhiệt độ | 0,581845 | 0 |
| Tensor gradient khác trước khi cắt chuẩn | 71/80 | 0/80 |
| Tensor tham số khác sau AdamW | 68/80 | 0/80 |

Một lần `randperm(188513)` đưa bộ sinh số ngẫu nhiên từ trạng thái sau hợp nhất đến đúng trạng thái trước decoder của nhánh gốc. Hai lớp đầu của decoder (tuyến tính, ReLU) vẫn khớp trong nhánh tự nhiên. Điểm rẽ đầu tiên quan sát được trên đường dùng chung là dropout sau đó. Đồng bộ lại cho sai khác tối đa bằng 0 ở cả đầu ra dự đoán, tái dựng, gradient và tham số sau bước cập nhật. Hai lượt chạy độc lập sinh cùng hash JSON. Phép thử giải thích sai khác của bước đầu giữa hai cách tắt CL; dấu hiệu ứng F1 sau 650 epoch và giao thức của tác giả vẫn là những câu hỏi riêng. Có thể khép phép thử một batch tại đây. [Số liệu ba nhánh](../paper_repro/evidence/figure4/fork-round2/cl-first-step.json) · [Mã chạy](../paper_repro/evidence/figure4/check_v20_cl_first_step.py)

### Bảng 3 v3.2 · Chấm cùng dự đoán TDRC bằng các định nghĩa recall

Đã tìm được đủ ID, năm điểm theo loại và nhãn đa loại cho toàn bộ 8.735 cặp dương trong phép chạy TDRC cục bộ, seed 42. Kiểm hash điểm và phân hoạch, hash nhãn theo hợp đồng dữ liệu và thứ tự cột dùng khi sinh điểm. Có 4.152 dự đoán trúng một nhãn thật, không có hòa ở vị trí cao nhất. Gọi lại mã `CV_type` của TDRC với đúng năm danh sách test và các điểm ngoài tập fit đã lưu. Bước này dùng đầu ra từ lượt chạy cục bộ; không có liên kết đã xác minh với phân hoạch hay tensor điểm của bài.

| Chỉ số, trung bình đều năm fold | Trên cùng điểm TDRC | Hàng TDRC của Bảng 3 |
|---|---:|---:|
| Precision, số trúng chia số cặp | 0,47533 | 0,4926 |
| Recall của mã TDRC, số trúng chia tổng số nhãn thật trong fold | 0,35343 | 0,3671 |
| F1 tự tính bằng trung bình điều hòa P và R trong fold | 0,40541 | 0,4207 |

Mã CV theo cặp của TDRC chỉ trả P và R. Giữ nguyên năm dự đoán ngoài tập fit (một tập dự đoán mỗi fold), recall trung bình theo từng cặp là 0,36721; tính recall riêng cho từng loại rồi trung bình đều cho 0,22845. Chỉ thay mẫu số đã tạo ra hai cách đọc rất khác nhau, trong đó một số tình cờ gần ô recall công bố. Chưa thể nhận diện scorer tác giả từ độ gần đó. Theo công thức gốc của TDRC, mỗi cặp có ít nhất một nhãn và do đó R ≤ P trong từng fold lẫn trung bình cùng trọng số. Riêng hàng DHGCMDA v3.2 có R = 0,9421 > P = 0,7915, nên quy tắc này không thể sinh ra đồng thời hai ô của hàng đó. Phạm vi loại trừ chỉ áp dụng khi cùng cặp, cùng dự đoán Top-1, cùng cách gộp.

Ưu tiên tiếp theo là đối chiếu hàng SPLDHyperAWNTF trên các fold có đủ điểm đã lưu. Evaluator SPLD trả đồng thời recall theo tổng nhãn và recall trung bình theo cặp. Kiểm xem hai định nghĩa cùng phù hợp được bao nhiêu ô P/R/F1 với một cách gộp cố định; tiếp tục giữ riêng kết quả của từng phương pháp. [Kết quả từng fold và hash](../paper_repro/evidence/table3-v32/tdrc-frozen-scorers.json) · [Mã chấm](../paper_repro/check_tdrc_table3_scores.py)

### Bảng 3 v3.2 · Chạy evaluator SPLD trên cả 15 fold có điểm theo ID

Mỗi phân hoạch phủ đủ 8.735 cặp dương, mang tổng cộng 11.748 nhãn thật. Đã đưa ID và điểm ngoài tập fit vào vòng `CV_type` phục hồi của SPLD theo thứ tự kênh gốc. Thay bước chia fold và huấn luyện bằng ID và điểm đã lưu. Trên cả 15 fold không có hòa ở điểm cao nhất. Đối chiếu độc lập với dữ liệu của các lượt CPU gốc theo ID cho cùng số liệu từng fold. Phép chấm xác nhận lại các trung bình precision, micro-recall và F1 micro đã ghi ở báo cáo trước; phần kiểm thêm là đầu ra gốc theo từng phân hoạch và so hai cách tính F1 trên cùng dự đoán.

| Seed | Cặp trúng | Precision | R theo tổng nhãn | F1 từ R theo tổng nhãn | R theo từng cặp | F1 từ R theo từng cặp |
|---|---:|---:|---:|---:|---:|---:|
| 1234 | 5.307 | 0,60756 | 0,45181 | 0,51820 | 0,49428 | 0,54506 |
| 42 | 5.410 | 0,61935 | 0,46047 | 0,52821 | 0,50400 | 0,55574 |
| 2025 | 5.345 | 0,61191 | 0,45497 | 0,52189 | 0,49812 | 0,54917 |

Mã SPLD trả ba đại lượng: precision, số trúng chia tổng nhãn thật, và trung bình trên các cặp của số trúng chia số nhãn thật của cặp. Hai cột F1 do phép kiểm tính thêm, lấy trung bình điều hòa của precision và recall trong từng fold rồi lấy trung bình đều các fold. Mốc SPLD công bố trong Bảng 3 là 0,6219 / 0,4624 / 0,5304. Với cả ba seed, cả hai cách đọc đều đưa 3/3 ô vào dung sai 0,1; cách dùng tổng nhãn gần hơn ở cả R và F1 trong từng seed.

Nếu thay bằng cộng số đếm trên cả 8.735 cặp trước khi chia, chỉ có 5.432 lần trúng cho đồng thời ba số làm tròn đúng: 5.432/8.735, 5.432/11.748 và 10.864/20.483. Các điểm quan sát được thiếu lần lượt 125, 22 và 87 lần trúng so với con số điều kiện này. Dấu vân tay số học chỉ ra một giao thức khả dĩ cho hàng SPLD; không chứng minh tác giả dùng nó. Cả hai recall SPLD đều nhỏ hơn hoặc bằng precision trên một fold vì mỗi cặp dương có ít nhất một nhãn. Bất đẳng thức giữ sau trung bình cùng trọng số. Vì vậy cả hai đều không thể cho hàng DHGCMDA với 0,9421 > 0,7915 theo cùng cách chấm.

Khép phép đối chứng SPLD trên ba bộ điểm này. Đối với Bảng 3 v3.2, ưu tiên hiện vật phân biệt mẫu số hoặc có số đếm theo lớp của chính DHGCMDA. Đối với Hình 4a v2.0, bước có thể thực hiện độc lập là kiểm kê các lượt phủ đủ 1.498 cặp xem có hai nhánh đầy đủ/tắt CL dùng cùng trainer, mặt nạ và scorer hay chưa, trước khi quyết định huấn luyện thêm. [Kết quả 15 fold](../paper_repro/evidence/table3-v32/spld-frozen-scorers.json) · [Mã chấm](../paper_repro/check_spld_table3_scores.py)

### Hình 4a v2.0 · Kiểm kê cặp chạy đầy đủ và tắt CL trên 1.498 ID

Round 2 có cả hai nhánh trên 1.498 cặp. Từ tensor và seed 1234 của mã chia fold, dựng lại năm tập test cỡ 300/300/300/299/299, đối chiếu support và số trúng theo loại với kết quả lưu. Hai nhánh dùng K=13, Adam, tập validation riêng và nhãn đa loại. Ma trận liên kết đầu vào lấy từ fit theo cấu hình; hai trường vắng trong tệp baseline cũ được đọc theo mặc định đã nêu trong báo cáo Hình 2–4. F1 đầy đủ là 0,40911 và F1 tắt CL là 0,41409, hiệu +0,00498. Hiệu theo fold lần lượt là −0,05663, +0,08210, +0,00605, +0,00253 và −0,00916. Nếu bỏ fold thứ hai khỏi trung bình thì hiệu còn −0,01430. Checkpoint tốt nhất của hai nhánh lần lượt ở epoch 300/250/440/340/440 và 50/420/640/200/340. Dữ liệu đủ để báo cáo hiệu ứng trong giao thức round 2; điểm tổng hợp của nhánh tắt CL không cung cấp dự đoán riêng cho từng ID.

Fork K=7 dùng AdamW, nhãn scalar và chấm tại epoch 650. Trong các hiện vật đã rà, hai bộ điểm ghép cặp đã che đầu vào (seed huấn luyện 1 và 1234) đều chỉ có 1.340 ID test riêng biệt. Các log no_cl cũ được kiểm có 1.072 cặp dương fit mỗi fold. Ngoài ra có C1 chấm 1.498 cặp với nhãn test hiện trong đồ thị, và có lượt Haswell trên 1.498 cặp cho nhánh đầy đủ/bỏ HGT. Những hiện vật này không tạo được cặp đầy đủ/tắt CL cùng giao thức fork đã che trên 1.498 cặp. Các trục ID dương của round 2 và fork khớp nhau. Có 158 cặp nằm ngoài cả năm fold fork, phân bố vào năm fold round 2 tương ứng 29/28/35/29/37.

**Có thể suy ra chiều F1 cho fork đủ cặp từ các điểm đã lưu không?** Để kiểm, giữ nguyên mọi ID trong các fold fork hiện tại. Xáo 158 ID còn lại từ danh sách tọa độ đã sắp, dùng NumPy default_rng seed 1 rồi chia 32/32/32/31/31. Việc gán fold chỉ dùng ID. Mỗi ID test đúng một lần, với 1.198 hoặc 1.199 ID dương còn lại làm fit. Trong nhóm bổ sung, số nhãn scalar theo mã 1–4 là 38/18/29/73.

Giả sử các dự đoán trên 1.340 ID cũ giữ nguyên. Với từng nhánh, xét hai đầu mút khi tất cả cặp mới đều sai hoặc tất cả đều đúng. Precision và macro-recall cùng tăng theo số trúng của từng lớp nên hai đầu mút cũng cho min/max F1. Với hiệu tắt CL trừ đầy đủ, cho hai nhánh lần lượt nhận hai đầu mút đối nhau trong từng fold. Trung bình năm fold cho [−0,08502; +0,12677] ở seed 1 và [−0,07381; +0,13800] ở seed 1234. Đã dựng dự đoán và tính lại bằng ma trận nhầm lẫn ở đủ 20 đầu mút từng fold × seed. Đây là cận cực trị cho dự đoán chưa biết dưới phân hoạch vừa khóa. Chúng không phải khoảng tin cậy hay cận cho kết quả sau huấn luyện mới.

**Quyết định.** Dùng lại kết quả round 2 cho câu hỏi của round 2. Để trả lời riêng cho fork đã che trên đủ 1.498 ID, cần chạy hai nhánh với cùng dữ liệu đã mở rộng. Chọn trước seed huấn luyện 1234 và giữ trạng thái khởi tạo của từng fold đối chiếu với lượt fork cũ. Giữ K=7, epoch 650 và scorer cũ; tính lại ma trận loại và GIP từ mặt nạ mới trong từng fold. Khi có điểm, chấm cùng checkpoint trên cả tập test mở rộng và riêng 268 ID cũ mỗi fold. Hai phép chấm này cho phép tách ảnh hưởng của việc thêm ID vào tập chấm khỏi thay đổi dự đoán trên các ID cũ sau khi mở rộng fit. [Danh sách ID bổ sung và kết quả kiểm kê](../paper_repro/evidence/figure4/fork-round2/cl-coverage-inventory.json) · [Mã kiểm](../paper_repro/evidence/figure4/check_v20_cl_coverage.py)


### Hình 4a v2.0 · Đối chứng fork K=7 trên đủ 1.498 cặp

Chạy hai nhánh trên phân hoạch mở rộng đã khóa, seed huấn luyện 1234, commit fork `07fd964`, epoch 650. Trong từng fold, khởi tạo của cả hai nhánh khớp SHA-256 của lượt đầy đủ trước đây. Các danh sách cặp âm của loader được giữ lại, số mẫu âm dùng để fit vẫn bằng 10 lần số cặp dương nên tăng từ 10.720 lên 11.980 hoặc 11.990. Giữ trọng số lớp ghi trong fork, vốn dùng số đếm toàn bộ 1.498 nhãn scalar. Ma trận loại ở đầu vào và cạnh HGT đã được kiểm ở lần forward đầu. GIP sau che dùng 5.130 liên kết ở ba fold đầu và 5.131 ở hai fold cuối. Nhánh tắt CL giữ các encoder và cho hai hạng CL bằng 0 trong cả 3.250 bước. Đã chấm độc lập theo ID đủ 30 bộ P/R/F1 của hai nhánh trên ba tập con trong năm fold.

| Tập fit và tập chấm | Số ID test phân biệt | F1 đầy đủ | F1 tắt CL | Hiệu F1 |
|---|---:|---:|---:|---:|
| Fit cũ, test cũ | 1.340 | 0,50971 | 0,54615 | +0,03644 |
| Fit mở rộng, chỉ chấm ID cũ | 1.340 | 0,54716 | 0,56368 | +0,01651 |
| Fit mở rộng, chấm toàn bộ | 1.498 | 0,54500 | 0,56518 | +0,02017 |
| Fit mở rộng, chỉ chấm ID bổ sung | 158 | 0,52952 | 0,57579 | +0,04627 |

Trên cả 1.498 ID, hiệu F1 từng fold là +0,02734 / −0,00437 / +0,06156 / +0,00224 / +0,01411. Bỏ lần lượt từng fold cho hiệu trung bình còn lại từ +0,00983 đến +0,02631. Chấm trên ID cũ, việc huấn luyện lại làm hiệu giảm 0,01992. Với cùng hai mô hình vừa huấn luyện, bổ sung ID vào tập chấm làm hiệu tăng 0,00366. Đây là hai phép so theo trình tự đã khóa. Huấn luyện lại thay đồng thời ví dụ fit, ma trận đầu vào dẫn xuất và số mẫu âm. Các hiệu trên chưa xác định đóng góp riêng của từng thay đổi.

Tắt CL làm số trúng tăng từ 766 lên 821. Theo mã scalar 1–4, số trúng lần lượt đổi +10/−16/−3/+64 trên support 367/157/293/681. Precision tăng từ 0,51137 lên 0,54807; recall trung bình theo lớp chỉ tăng từ 0,58344 lên 0,58401. Kiểm bổ sung sau kết quả bằng scorer round 2, giữ mọi nhãn thật của cặp và giữ nguyên dự đoán, cho F1 0,54872 và 0,56870 (hiệu +0,01998).

Hai mức F1 chính cách Hình 4a lần lượt 0,05200 và 0,00802. Dù đạt dung sai tuyệt đối 0,1, chiều tác động của CL vẫn ngược mức −0,02380 của hình. Chốt rằng việc mở rộng phân hoạch này lên đủ cặp chưa giải thích được chiều tác động. Giới hạn vẫn là một phân hoạch mở rộng và một seed huấn luyện, với mã và quy ước nhãn của fork. Giữ bộ điểm này làm đối chứng cho các phép so có giả thuyết mới.

Lệnh chạy trong `paper_repro/evidence/figure4` là `replay_v20_fork_anchor.py --fit-only --all-folds --train-seed 1234 --expanded` cho nhánh đầy đủ, thêm `--no-cl` cho nhánh tắt CL. Chấm bằng `score_v20_cl_expanded.py`. [Điểm theo fold, theo tập ID và theo nhánh](../paper_repro/evidence/figure4/fork-round2/cl-expanded-five-folds.json)

### Hình 4a v2.0 · Cách chọn nhãn tham chiếu có giải thích được hiệu ứng CL?

Giữ cố định hai tập điểm vừa huấn luyện trên đủ 1.498 ID và năm fold, mỗi cặp lấy loại có điểm cao nhất. Có 1.337 cặp đơn nhãn và 161 cặp đa nhãn. Chỉ thay nhãn dùng để chấm. Cả hai nhánh luôn dùng chung một nhãn thuộc tập nhãn thật của từng ID. Trong từng fold, P là tỷ lệ dự đoán đúng, R là recall trung bình đều của bốn loại, F1 là trung bình điều hòa của P và R. Hiệu là điểm tắt CL trừ điểm đầy đủ, sau đó lấy trung bình đều năm fold.

| Cách chọn một nhãn thật | Hiệu P | Hiệu F1 |
|---|---:|---:|
| Nhãn cuối CSV đã khóa | +0,03670 | +0,02017 |
| Toàn bộ 24 thứ tự ưu tiên bốn loại | +0,02468 đến +0,03937 | +0,01213 đến +0,02361 |
| Mọi quy tắc cố định chọn cùng một nhãn cho cùng tập nhãn thật (1.728 quy tắc) | +0,02401 đến +0,04070 | +0,00967 đến +0,02793 |
| Hình 4a, hiệu từ hai số công bố | −0,02210 | −0,02380 |

Cho phép chọn riêng theo từng ID sau khi biết dự đoán, mỗi ID đóng góp −1, 0 hoặc +1 vào chênh lệch số trúng. Lấy min/max trên các nhãn thật rồi cộng theo fold cho cận đạt được. Kể cả ở cực tiểu, nhánh tắt CL vẫn trúng nhiều hơn 30 cặp trên toàn bộ test và hiệu P trung bình năm fold ít nhất là 3581/448500, xấp xỉ +0,00798. Chọn nhãn để đạt cực tiểu P rồi xử lý hòa bằng mã nhỏ nhất cho hiệu F1 −0,00318. Đây là ví dụ có thể đảo dấu khi dùng nhãn được chọn dựa vào hai dự đoán.

Để kiểm riêng độ lớn F1, với mỗi lớp giữ bắt buộc các ID đơn nhãn và nới lỏng cho lớp đó tự chọn các ID đa nhãn có chứa nó. Với từng số lượng ID được thêm, sắp đóng góp đúng/sai để tính cận recall của mỗi nhánh và cận chênh lệch recall giữa hai nhánh. Trên đoạn nối hai điểm (P,R), chặn hai đạo hàm riêng của hàm 2PR/(P+R) rồi nhân với các khoảng chênh lệch P,R của fold. Cộng bằng phân số chính xác cho **cận dưới bảo thủ −0,017462** (làm tròn ra ngoài). Mức giảm nhỏ nhất về độ lớn phù hợp với hai thanh F1 công bố, sau khi nới sai số làm tròn, là 0,02370. Do đó việc đổi nhãn khi chấm riêng nó không thể tái tạo mức giảm F1 của hình từ các điểm này. Chênh lệch R của hình vẫn nằm trong cận ngoài, chưa đủ để kết luận riêng ô R. Đã kiểm độc lập 1.728 quy tắc qua histogram dự đoán theo tập nhãn và vét cạn mọi cách gán nhãn trên 40 ví dụ nhỏ để kiểm các cận.

Khép giả thuyết đổi nhãn tham chiếu ở Hình 4a cho bộ điểm và scorer này. Thay nhãn khi huấn luyện, thay scorer hoặc thay phân hoạch sẽ tạo câu hỏi khác. Đối chứng tiếp theo có thể chuyển sang Hình 4b v2.0: kiểm hiện vật của CV bộ ba cho hai nhánh, cách chọn mẫu âm và ngưỡng F1 trước khi tính hiệu; điểm theo cặp ở đây không cung cấp trực tiếp các số đó. [Kết quả và cận chính xác](../paper_repro/evidence/figure4/fork-round2/cl-expanded-label-choice.json) · [Mã kiểm](../paper_repro/evidence/figure4/check_v20_cl_reference.py)

### Hình 4b v2.0 · Đối chứng tắt CL trên cùng bộ ba

Đã chạy nhánh `no_cl` gốc của R4 trên năm fold của nhánh đầy đủ đã lưu. Hai hệ số của loss tương phản đổi từ (1,0; 0,3) thành (0; 0). Đã kiểm từng ID và thứ tự ở train, validation, test và toàn bộ mẫu chưa ghi nhận giữa hai nhánh. Mỗi bộ ba dương trong 1.679 bộ ba được kiểm tra đúng một lần. Phân hoạch dùng seed 1234, khởi tạo huấn luyện dùng 1234 cộng chỉ số fold. Mỗi nhánh tự chọn epoch có AUPR validation cao nhất, rồi dùng ngưỡng cho F1 validation cao nhất của epoch đó để chấm test. Chỉ số chính lấy trung bình mười lượt lấy mẫu chưa ghi nhận tỷ lệ 1:1 trong mỗi fold rồi trung bình đều năm fold. AUPR là diện tích hình thang dưới đường precision–recall.

| Chỉ số | R4 đầy đủ | R4 tắt CL | Hiệu tắt CL − đầy đủ | Hiệu đọc từ Hình 4b |
|---|---:|---:|---:|---:|
| AUPR | 0,92053 | 0,91739 | −0,00314 | −0,01230 |
| AUC | 0,92475 | 0,92087 | −0,00388 | −0,01270 |
| F1 với ngưỡng validation | 0,84823 | 0,84780 | −0,00043 | −0,01550 |

Cả ba hiệu trung bình cùng chiều với hình. Cả sáu mức điểm của hai nhánh nằm trong dung sai tuyệt đối 0,1, với sai khác lớn nhất 0,07957 ở F1 nhánh đầy đủ. Độ giảm F1 rất nhỏ do bốn fold giảm và một fold tăng. Ở fold chỉ số 3, số dương dự đoán đúng tăng từ 283 lên 311 trên 336, số dương giả trung bình mỗi lượt tăng từ 45,5 lên 69,4 và F1 tăng 0,01649. AUC và AUPR của fold này đều giảm. Khi tối đa F1 trực tiếp trên từng lượt test để kiểm độ nhạy, hiệu F1 trung bình là −0,00352. Nếu chỉ dùng lượt âm đầu tiên tách riêng (draw0), hiệu F1 với ngưỡng validation là −0,00281.

Kết luận chỉ áp dụng cho một phân hoạch và một cấu hình seed của triển khai R4 thích nghi. Ở v2.0, dấu hiệu ứng trung bình của CL trong đối chứng bộ ba phù hợp với Hình 4b, nhưng độ lớn chưa được tái hiện. Đối chứng theo cặp ở Hình 4a phía trên vẫn cho dấu ngược. Ưu tiên tiếp theo cho Hình 4b là giữ toàn bộ ID và mẫu âm hiện tại, đổi riêng seed khởi tạo và quá trình huấn luyện thành 42 cộng chỉ số fold cho cả hai nhánh. Chấm đủ năm fold theo cùng quy tắc để kiểm dấu và độ lớn có ổn định qua hai lần khởi tạo hay không.

Có thể chấm lại bằng `.venv/Scripts/python -B paper_repro/score_figure4b_v20_cl.py`. Để dựng điểm tắt CL, đặt `OPENBLAS_NUM_THREADS=1` và `MKL_NUM_THREADS=1` rồi chạy `paper_repro/replay_r4_v32_fold.py --dataset v2.0 --fold N --no-cl` bằng cùng Python với N từ 0 đến 4. [Điểm, ngưỡng và hiệu theo fold](../paper_repro/evidence/table4-v20/fig4b-cl-paired.json) · [Hình công bố](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/12859_2026_6436_Fig4_HTML.jpg)

### Hình 4b v2.0 · Đổi riêng seed huấn luyện

Đã chạy đủ hai nhánh × năm fold, đổi seed huấn luyện từ `1234 + fold` sang `42 + fold`. Giữ seed 1234 để lập phân hoạch và chọn các cặp âm cho loss tồn tại. Đã đối chiếu từng ID train, validation, test và thứ tự toàn bộ mẫu âm validation/test với lượt trước. Mỗi lượt phủ 1.679 bộ ba dương trên cùng năm fold. Giữ nguyên cách chọn epoch bằng AUPR validation, cách đặt ngưỡng F1 trên validation và cách gộp mười lượt âm trong mỗi fold. Đã kiểm thêm cả 110 bộ điểm test của seed mới (gồm draw0) bằng cách đếm cặp thắng/hòa cho AUC, tích phân hình thang theo các nhóm đồng điểm cho AUPR và đếm TP/FP cho F1. Sai khác với trình chấm nằm trong 1e−12.

| Chỉ số | Đầy đủ, seed 42 | Tắt CL, seed 42 | Hiệu seed 42 | Hiệu seed 1234 | Hiệu Hình 4b |
|---|---:|---:|---:|---:|---:|
| AUPR | 0,91290 | 0,92107 | +0,00817 | −0,00314 | −0,01230 |
| AUC | 0,91769 | 0,92685 | +0,00916 | −0,00388 | −0,01270 |
| F1 với ngưỡng validation | 0,84155 | 0,85374 | +0,01219 | −0,00043 | −0,01550 |

Hiệu là tắt CL trừ đầy đủ. Với seed 42, AUPR và AUC tăng ở cả năm fold, F1 tăng ở ba fold. Từng chỉ số đổi dấu trên bốn trong năm fold khi chuyển seed. Dùng riêng draw0 vẫn cho ba hiệu dương. Dùng max-F1 trên từng lượt test cho hiệu +0,00933 tại seed 42 và −0,00352 tại seed 1234. Cả sáu mức điểm của seed 42 vẫn trong dung sai 0,1, sai khác lớn nhất 0,08625 ở F1 nhánh đầy đủ. Hai seed dùng cùng một phân hoạch nên chỉ cho biết độ nhạy với ngẫu nhiên huấn luyện trên phân hoạch này. Chiều tác động CL trong Hình 4b chưa tái hiện ổn định.

**Kiểm cơ chế.** Trên fold 0, seed 42, hai nhánh cho tensor điểm tồn tại và loại khớp từng phần tử ở lần forward đầu. Hash trạng thái RNG sau forward giống nhau (`5e8491a7…`). Nhánh đầy đủ gọi `torch.randperm(188477)` trong inter-loss. Từ trạng thái chung, tái thực hiện riêng phép hoán vị đó cho đúng trạng thái đầu epoch 2 của nhánh đầy đủ (`5cb266f3…`). Nhánh tắt CL giữ trạng thái `5e8491a7…`. Đã xác định nguồn làm lệch chuỗi sinh dropout, còn đóng góp của nó vào độ lệch điểm cuối chưa đo được.

**Quyết định tiếp theo.** Ưu tiên đối chứng tắt CL có đồng bộ chuỗi số ngẫu nhiên với nhánh đầy đủ ở cả hai seed. Giữ gradient CL bằng 0, thực hiện cùng bước tiêu thụ RNG mỗi epoch, kiểm trạng thái trước dropout rồi so điểm với cả hai nhánh đã lưu. Có thể tái sử dụng toàn bộ điểm của nhánh đầy đủ. Ghi riêng đây là phép chẩn đoán trên R4 thích nghi.

Dựng lượt mới bằng `replay_r4_v32_fold.py --dataset v2.0 --fold N --train-seed 42`, thêm `--no-cl` cho nhánh tắt CL và dùng biến môi trường như lượt trước. Chấm bằng `score_figure4b_v20_cl.py --train-seed 42`. [Từng fold ở seed 42](../paper_repro/evidence/table4-v20/fig4b-cl-paired-train42.json) · [Từng fold ở seed 1234](../paper_repro/evidence/table4-v20/fig4b-cl-paired.json)

### Hình 4b v2.0 · Tắt CL và đồng bộ dropout

Giữ các hệ số CL bằng 0. Sau mỗi forward huấn luyện của nhánh tắt CL, thực hiện đúng một phép hoán vị CPU với cùng số phần tử như phép lấy mẫu trong inter-loss của nhánh đầy đủ. Scorer tiếp tục dùng các điểm nhánh đầy đủ đã lưu. Để kiểm chuỗi dropout, chạy lại nhánh đầy đủ đến đúng số epoch đã huấn luyện của nhánh chẩn đoán. So từng epoch theo chuỗi có thứ tự gồm tên module, kích thước và kiểu tensor, xác suất dropout cùng trạng thái bộ sinh số ngẫu nhiên ngay trước mỗi lần gọi. Cả **12.540 lần gọi trên 2.090 epoch** khớp ở 10/10 tổ hợp fold–seed. Ở 8 tổ hợp, lượt kiểm đi qua epoch được chọn của nhánh đầy đủ và tái tạo đúng từng phần tử của vector điểm validation đã lưu. Ở fold 3 và 4 của seed 42, lượt kiểm kết thúc trước epoch đó.

| Hiệu tắt CL trừ đầy đủ | Hình 4b | Seed 1234, gốc | Seed 1234, đồng bộ | Seed 42, gốc | Seed 42, đồng bộ |
|---|---:|---:|---:|---:|---:|
| AUPR | −0,01230 | −0,00314 | −0,00141 | +0,00817 | +0,00865 |
| AUC | −0,01270 | −0,00388 | −0,00154 | +0,00916 | +0,00621 |
| F1, ngưỡng validation | −0,01550 | −0,00043 | −0,00291 | +0,01219 | +0,00414 |

Mỗi hiệu là trung bình mười lượt âm 1:1 trong fold rồi trung bình đều năm fold. Cả hai seed dùng cùng phân hoạch với 1.679 bộ ba dương. Khi đồng bộ, ở seed 42 AUPR tăng trong cả năm fold, AUC và F1 tăng ở bốn fold. Ở seed 1234 từng chỉ số giảm ở ba fold. Riêng F1 tại seed 42, việc đổi chuỗi dropout trong nhánh tắt CL dịch hiệu xuống 0,00805. Đối với cả hai seed, dấu của ba hiệu trung bình vẫn giữ nguyên khi dùng riêng lượt âm đầu tiên. Dùng max-F1 trên từng lượt test cho hiệu F1 −0,00405 và +0,00617. Đã chấm kiểm độc lập AUC, AUPR và F1 theo ngưỡng validation trên cả 110 bộ điểm test của nhánh đồng bộ, sai khác tối đa trong dung sai 1e−12.

**Quyết định.** Lệch chuỗi dropout có ảnh hưởng đến độ lớn, nhưng đồng bộ chuỗi này vẫn để hai seed cho chiều tác động trái nhau trên cả ba chỉ số. Phép tái hiện độc lập R4 chưa xác nhận được lợi ích CL công bố ở Hình 4b. Kết quả giới hạn ở hai seed và một phân hoạch. Tạm khép giả thuyết rằng riêng lệch chuỗi dropout đủ giải thích kết quả đảo dấu.

**Câu hỏi kế tiếp** là ảnh hưởng của việc chọn epoch riêng cho từng nhánh. Epoch có AUPR validation cao nhất của nhánh đầy đủ và nhánh đồng bộ khác nhau ở 8/10 tổ hợp. Đề xuất chốt mốc chung bằng epoch sớm hơn trong hai epoch đã chọn của mỗi tổ hợp, giữ ngưỡng F1 chọn trên validation riêng từng nhánh ở đúng mốc đó. Hai tổ hợp đã trùng mốc dùng ngay điểm hiện có. Tám tổ hợp còn lại chỉ cần dựng điểm cho nhánh thiếu tại mốc chung. Đây là kiểm tra tác động của thời điểm dừng trên R4.

Lệnh dựng cho từng seed S ∈ {1234, 42}, fold N từ 0 đến 4 là `replay_r4_v32_fold.py --dataset v2.0 --fold N --train-seed S --no-cl --match-dropout` trong môi trường như trên. Chấm ba nhánh bằng `score_figure4b_v20_cl.py --train-seed S --match-dropout`. [Seed 1234](../paper_repro/evidence/table4-v20/fig4b-cl-paired-matched.json) · [Seed 42](../paper_repro/evidence/table4-v20/fig4b-cl-paired-train42-matched.json) · [Phép kiểm dropout](../paper_repro/r4_dropout_control.py)

### Hình 4b v2.0 · Hai nhánh ở cùng epoch

Trong từng tổ hợp fold–seed, lấy epoch sớm hơn giữa hai mốc có AUPR validation cao nhất của nhánh đầy đủ và nhánh tắt CL đã đồng bộ dropout. Theo thứ tự fold 0 đến 4, mốc chung là **70, 220, 70, 140, 70** cho seed 1234 và **130, 90, 70, 110, 80** cho seed 42. Dùng lại 12 bộ điểm và dựng tám bộ còn thiếu. Ở lượt dựng, validation chỉ chấm tại mốc chung để R4 phục hồi đúng trọng số và đồ thị của epoch đó. Trên một fixture dùng R4, chấm mỗi 10 epoch chọn epoch 10 cho cả hai nhánh. Chấm một lần tại epoch 20 lấy đúng điểm validation của epoch 20, với cùng chuỗi dropout ở cả 20 epoch. Ngưỡng F1 vẫn lấy riêng trên validation của từng nhánh.

| Hiệu tắt CL trừ đầy đủ | Hình 4b | Seed 1234, epoch riêng | Seed 1234, epoch chung | Seed 42, epoch riêng | Seed 42, epoch chung |
|---|---:|---:|---:|---:|---:|
| AUPR | −0,01230 | −0,00141 | +0,00065 | +0,00865 | +0,00111 |
| AUC | −0,01270 | −0,00154 | +0,00093 | +0,00621 | +0,00052 |
| F1, ngưỡng validation | −0,01550 | −0,00291 | −0,00009 | +0,00414 | +0,00576 |

Ở cùng epoch, hiệu AUPR và AUC trung bình của hai seed đều dương và dưới 0,00112. Quy tắc chọn epoch riêng góp phần tạo chênh lệch giữa hai seed ở hai chỉ số xếp hạng. F1 của seed 1234 gần như bằng nhau, F1 của seed 42 tăng ở cả năm fold khi tắt CL. Các số là trung bình mười lượt âm ghép cặp trong fold rồi trung bình đều năm fold. Hai seed dùng chung 1.679 bộ ba dương và cùng phân hoạch.

**Kiểm bổ sung từ điểm lưu.** Có 264 bộ ba dương test thuộc cặp miRNA–bệnh đã có loại khác trong fit và 1.415 thuộc cặp chưa xuất hiện trong fit. Cho từng bộ ba dương so với toàn bộ mẫu âm của chính lượt đó, tính một điểm cho mỗi lần thắng và nửa điểm cho lần hòa. Riêng trên nhóm 1.415, hiệu AUC trung bình năm fold còn +0,00080 và +0,00065 lần lượt theo seed 1234 và 42. Việc các cặp đã gặp có mặt trong test chưa giải thích được dấu dương của AUC.

Nếu cho chọn tùy ý một trong 11 lượt âm đã lưu của mỗi fold, dùng cùng lượt cho cả hai nhánh, hiệu nhỏ nhất có thể đạt là **−0,00481/−0,00214/−0,00862** (AUPR/AUC/F1) ở seed 1234 và **−0,00547/−0,00320/−0,00341** ở seed 42. Các cực trị tính riêng cho từng chỉ số. Đã tính lại trực tiếp từ điểm và kiểm đủ 161.051 tổ hợp mỗi seed. Cả ba mức giảm công bố đều nằm ngoài khoảng đạt được bằng cách chọn lại trong 11 lượt này. Phép loại trừ có phạm vi là các checkpoint, scorer và lượt âm đã xét.

**Quyết định.** Khép phép kiểm đồng bộ dropout và epoch trên phân hoạch này. Chưa tái hiện được lợi ích CL về xếp hạng và F1 trong Hình 4b theo giao thức R4 thích nghi. Câu hỏi tiếp theo có thể kiểm trực tiếp là liệu định nghĩa quần thể âm có làm đổi hiệu AUC. Dùng tensor điểm ở đúng mốc chung, đối chiếu hai tập ứng viên là bộ ba chưa ghi nhận loại và bộ ba thuộc cặp chưa có loại nào. Với cùng tập dương test, tính AUC trên toàn bộ mỗi tập ứng viên cho hai nhánh. Cần xác minh tensor khớp điểm đã lưu trước khi diễn giải. Các cặp âm từng dùng để fit cần được nhận diện khi xác định quần thể đánh giá.

Để dựng phần thiếu, chạy `replay_r4_v32_fold.py --dataset v2.0 --fold N --train-seed S --common-epoch` với S ∈ {1234, 42} và N từ 0 đến 4. Lệnh tự xác định nhánh, mốc chung và bỏ qua hai tổ hợp đã có đủ điểm. Chấm bằng `score_figure4b_v20_common_epoch.py`. [Điểm, ngưỡng, nguồn checkpoint và cận từng fold](../paper_repro/evidence/table4-v20/fig4b-cl-common-epoch.json) · [Mã chấm](../paper_repro/score_figure4b_v20_common_epoch.py)

### Hình 4b v2.0 · AUC trên toàn bộ quần thể âm ở cùng epoch

Giữ nguyên hai seed, năm fold, tập dương test, quy tắc đồng bộ dropout và các checkpoint ở mốc chung. Dùng lại ba tensor đầy đủ đã lưu và dựng 17 tensor còn thiếu. Mỗi tensor có 495 × 383 × 4 điểm. Đã đối chiếu đúng từng phần tử ở toàn bộ ID validation và 11 lượt test trong mỗi tensor. AUC tính bằng tỷ lệ dương thắng âm, hòa được nửa điểm. Phép chấm thứ hai bằng `roc_auc_score` khớp trong dung sai 1e−12 trên từng quần thể, từng nhánh và từng fold. Kết quả dưới đây là trung bình đều năm fold.

| Quần thể âm | Seed 1234, đầy đủ | Seed 1234, tắt CL | Hiệu | Seed 42, đầy đủ | Seed 42, tắt CL | Hiệu |
|---|---:|---:|---:|---:|---:|---:|
| Tất cả 756.661 bộ ba chưa ghi nhận | 0,924972 | 0,925494 | +0,000522 | 0,925170 | 0,925587 | +0,000416 |
| 752.348 bộ ba thuộc cặp chưa có loại nào trong tensor nhãn | 0,927286 | 0,927788 | +0,000502 | 0,927453 | 0,927887 | +0,000434 |
| Tất cả bộ ba chưa ghi nhận, bỏ cặp lấy làm âm khi fit | 0,924793 | 0,925304 | +0,000510 | 0,924992 | 0,925407 | +0,000415 |
| Cặp chưa có loại nào, bỏ cặp lấy làm âm khi fit | 0,927251 | 0,927740 | +0,000489 | 0,927417 | 0,927851 | +0,000434 |

**Giải thích chênh lệch.** Trong quần thể lớn có 4.313 bộ ba mà cặp đã có loại khác được ghi nhận. Khi chỉ dùng nhóm này làm âm, AUC của nhánh đầy đủ là 0,521335 và 0,526913 theo thứ tự seed 1234 và 42. Nhóm này chỉ chiếm 0,57% quần thể lớn. Loại nhóm này làm AUC tuyệt đối của cả hai nhánh tăng, còn hiệu tắt CL trừ đầy đủ đổi dưới 0,000021 ở mỗi seed. Mỗi fold có từ 11.060 đến 11.150 cặp đã lấy làm âm cho loss tồn tại. Bỏ riêng các cặp này ở bước chấm vẫn cho hiệu dương ở cả hai seed.

**Cận cho việc đổi tỷ trọng.** Giữ phân bố đều bên trong từng nhóm âm và cùng trọng số cho hai nhánh, nhưng cho phép chọn một tỷ trọng bất kỳ từ 0 đến 1 riêng ở mỗi fold. Hiệu AUC của fold là tổ hợp tuyến tính của hai hiệu ở hai đầu. Trung bình năm giá trị nhỏ nhất theo fold cho cận dưới đạt được. Đã kiểm độc lập cả 32 tổ hợp đầu mút. Cận dưới là +0,00000079 và −0,00446089 cho hai seed. Sau khi bỏ cặp âm đã dùng khi fit, cận dưới lần lượt là −0,00000895 và −0,00445613. Các cận đều cao hơn mức −0,01270 công bố, kể cả khi nới biên do làm tròn hai thanh. Kết luận này áp dụng cho AUC trên quần thể hoặc kỳ vọng của cách lấy mẫu nêu trên. Một lần rút mẫu hữu hạn hoặc quy tắc lựa chọn từng ID theo điểm có thể cho hiệu khác.

**Quyết định.** Với các checkpoint R4 thích nghi này, đổi định nghĩa quần thể âm và đổi tỷ trọng hai nhóm chưa giải thích được mức giảm AUC của Hình 4b. Bước tiếp theo dùng lại các tensor để kiểm AUPR và F1 ở tỷ lệ dương:âm 1:1. Cần phân biệt diện tích dưới đường PR có trọng số ở mức quần thể với trung bình AUPR của các lượt lấy mẫu, và giữ ngưỡng F1 đã khóa trên validation.

Dùng `figure4b_v20_population.py score` để chấm từ tensor. Khi thiếu tensor dùng `build --seed S --fold N` với các biến môi trường CPU như lượt trước. [Kết quả từng fold, số ứng viên, hash tensor và cận](../paper_repro/evidence/table4-v20/fig4b-common-negative-populations.json) · [Mã tính](../paper_repro/figure4b_v20_population.py)

### Hình 4b v2.0 · AUPR và F1 ở tỷ lệ dương–âm 1:1

Dùng 20 tensor của phép kiểm AUC, giữ 1.679 bộ ba dương test, cùng epoch và cùng dropout cho các nhánh so sánh. Xét hai đại lượng. Đại lượng thứ nhất chấm toàn bộ quần thể với tổng trọng số của lớp âm bằng tổng trọng số của lớp dương trong từng fold. Đại lượng thứ hai là kỳ vọng của chỉ số nếu lấy đều, không hoàn lại, đúng một mẫu âm cho mỗi dương. Hai nhánh dùng cùng quần thể và quy tắc rút. F1 dùng ngưỡng validation đã khóa riêng cho mỗi nhánh. Cả hai đại lượng gộp bằng trung bình đều năm fold.

AUPR dùng tích phân hình thang và gộp các điểm hòa. Ở mỗi mức điểm có dương, số âm có điểm cao hơn và số âm có điểm cao hơn hoặc bằng mức đó đều có phân phối siêu bội khi rút 1:1. Lấy kỳ vọng precision ở từng đầu đoạn rồi cộng diện tích cho kỳ vọng AUPR. Với F1, số dương đúng đã cố định ở ngưỡng validation. Lấy kỳ vọng của 2TP/(n + TP + FP) theo phân phối siêu bội của FP, với n là số dương trong fold. Các kỳ vọng được tính trực tiếp từ phân phối hữu hạn.

| Quần thể âm | Seed | Hiệu AUPR có trọng số | Hiệu AUPR kỳ vọng 1:1 | Hiệu F1 có trọng số | Hiệu F1 kỳ vọng 1:1 |
|---|---:|---:|---:|---:|---:|
| Mọi bộ ba chưa ghi nhận | 1234 | +0,000216 | +0,000216 | −0,000647 | −0,000652 |
| Cặp chưa có loại nào | 1234 | +0,000437 | +0,000144 | −0,000637 | −0,000642 |
| Mọi bộ ba chưa ghi nhận | 42 | +0,000363 | +0,000362 | +0,005236 | +0,005231 |
| Cặp chưa có loại nào | 42 | +0,000711 | +0,000411 | +0,005317 | +0,005312 |

Hiệu là tắt CL trừ đầy đủ. Hình 4b ghi −0,01230 cho AUPR và −0,01550 cho F1. Trên 756.661 bộ ba chưa ghi nhận ở seed 1234, AUPR kỳ vọng của hai nhánh lần lượt là 0,924146 và 0,924362, F1 là 0,848169 và 0,847517. Sau khi bỏ các cặp đã dùng làm âm khi fit, hiệu AUPR kỳ vọng vẫn dương ở cả hai seed và hai quần thể. Hiệu F1 kỳ vọng nằm trong khoảng −0,000662 đến −0,000651 ở seed 1234 và +0,005253 đến +0,005340 ở seed 42, tính theo các giá trị làm tròn.

Đã đối chiếu chỉ số có trọng số bằng scikit-learn cho từng fold, nhánh và quần thể. Công thức kỳ vọng khớp phép vét cạn trên 28 fixture nhỏ (430 tập con), bao gồm hòa điểm và ngưỡng không dự đoán dương. Khi dùng riêng tập âm draw0 làm toàn bộ quần thể để rút, công thức khôi phục đúng AUPR và F1 draw0 của cả 20 checkpoint trong dung sai 1e−12. Báo cáo AUC trước đó vẫn tái tạo cùng SHA-256 sau khi dùng chung mã lập quần thể âm.

**Quyết định.** Khép giả thuyết rằng đổi giữa hai định nghĩa âm và cân bằng 1:1 đủ để tái hiện hiệu CL công bố trên các checkpoint R4 v2.0 này. Các số kỳ vọng không loại trừ một lượt chọn ID cụ thể. Ghi nhận tái hiện một phần. Hướng ưu tiên tiếp theo là đối chiếu nhánh bỏ HGT trong Hình 4b v2.0, bắt đầu bằng kiểm kê hiện vật CV bộ ba và xác định chính xác đầu vào predictor khi bỏ HGT. Đây là một đối chứng kiến trúc riêng có số công bố để kiểm tra.

Chấm lại bằng `.venv/Scripts/python -B paper_repro/score_figure4b_v20_balanced.py`. [Kết quả hai nhánh theo fold và quần thể](../paper_repro/evidence/table4-v20/fig4b-common-balanced-pr-f1.json) · [Mã tính kỳ vọng](../paper_repro/score_figure4b_v20_balanced.py)

### Hình 4b v2.0 · Bỏ HGT trong CV bộ ba

**Kiểm kê.** Lượt `v2.0_type_no_hgt_s1234.json` của round 2 chấm theo CV loại trên cặp. `results/fig4_verify_no_hgt.json` được tổng hợp từ log fork với seed 1, K=7. Trong các kết quả cục bộ đã kiểm, chưa tìm được bộ điểm R4 bỏ HGT cho CV bộ ba v2.0 để ghép với nhánh đầy đủ. Đọc lại phía v2.0 của panel b trong PDF VOR trang 18, thanh đầy đủ và thanh “w/o HGT” lần lượt ghi AUPR 0,9738 và 0,9354, AUC 0,9669 và 0,9287, F1 0,9278 và 0,8896.

**Hai đường vào predictor.** Bài mô tả đưa embedding hợp nhất trực tiếp vào bộ dự đoán khi bỏ HGT. R4 gốc bỏ qua hai block HGT nhưng vẫn thực hiện phép chiếu affine 256→256 cho mỗi loại nút trước lớp 256→128 của predictor. Ở đường trực tiếp, gộp hai phép affine lúc khởi tạo bằng W₂W₁ và W₂b₁+b₂, rồi đưa chính tensor hợp nhất vào predictor và huấn luyện. Phép gộp là lựa chọn cho đối chứng R4, chưa có hiện vật xác nhận cách tác giả khởi tạo. Ở cả năm fold, kiểm tensor đầu vào thực tế của hai loại nút ngay lần forward đầu và gắn kiểm tra sẽ báo lỗi nếu một block HGT được gọi trong lượt bỏ HGT. Sai khác tuyệt đối lớn nhất của đầu ra affine trước LayerNorm lúc đầu dưới 2,4×10⁻⁷. Sau cập nhật, hai cách tham số hóa có thể học khác nhau. Đối chứng này đo tác động của cả nhánh bỏ HGT theo từng cách nối.

**Phép so.** Dùng lại năm bộ điểm đầy đủ seed 1234, huấn luyện năm fold cho mỗi đường bỏ HGT với cùng ID train, validation, test và cùng 11 lượt âm. Tập test phủ 1.679 bộ ba dương đúng một lần. Khởi tạo huấn luyện dùng 1234 cộng chỉ số fold. Từng nhánh chọn checkpoint có AUPR validation cao nhất, đặt ngưỡng F1 bằng validation của chính checkpoint đó. Tính trung bình mười lượt âm 1:1 trong mỗi fold rồi trung bình đều năm fold.

| Chỉ số | R4 đầy đủ | Bỏ HGT, giữ chiếu | Bỏ HGT, trực tiếp | Hiệu giữ chiếu | Hiệu trực tiếp | Hiệu Hình 4b |
|---|---:|---:|---:|---:|---:|---:|
| AUPR | 0,920526 | 0,909435 | 0,910838 | −0,011091 | −0,009688 | −0,03840 |
| AUC | 0,924750 | 0,914280 | 0,917800 | −0,010470 | −0,006950 | −0,03820 |
| F1, ngưỡng validation | 0,848235 | 0,843009 | 0,846767 | −0,005225 | −0,001467 | −0,03820 |

Hai cách bỏ HGT đều cho ba hiệu trung bình cùng chiều với bài báo. Trên đường trực tiếp, AUPR giảm ở cả năm fold, AUC và F1 giảm ở bốn fold. Mức giảm F1 chỉ bằng khoảng 4% độ giảm trong hình. Cho chọn riêng một trong 11 lượt âm đã lưu ở mỗi fold và giữ cùng ID âm cho hai nhánh, hiệu nhỏ nhất của đường trực tiếp lần lượt là −0,019875, −0,013614 và −0,015016. Đường giữ chiếu cũng không đạt mức giảm công bố trong phạm vi các lượt âm đã lưu. Đã đối chiếu lại trung bình từng fold từ vector điểm bằng đếm cặp thắng/hòa, tích phân PR theo nhóm đồng điểm và đếm TP/FP tại ngưỡng đã khóa.

**Quyết định.** Ghi nhận tái hiện được chiều giảm ở seed 1234 trên CV bộ ba. Độ lớn và tính ổn định qua seed vẫn chưa được xác nhận. Ưu tiên tiếp theo là chạy riêng đường trực tiếp ở seed huấn luyện 42 cộng chỉ số fold, giữ nguyên phân hoạch và ghép với năm bộ điểm đầy đủ seed 42 đã có. Quy tắc chọn checkpoint và ngưỡng giữ như trên.

Dựng từng nhánh với `replay_r4_v32_fold.py --dataset v2.0 --fold N --no-hgt projected` hoặc `--no-hgt direct`, N từ 0 đến 4, môi trường một luồng như lượt trước. Chấm bằng `score_figure4b_v20_hgt.py`. [Kết quả theo fold và cận](../paper_repro/evidence/table4-v20/fig4b-hgt-paired.json) · [Mã kiểm đường truyền](../paper_repro/r4_hgt_bypass.py) · [Hình 4 bản công bố](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/12859_2026_6436_Fig4_HTML.jpg)

### Hình 4b v2.0 · Bỏ HGT trực tiếp ở seed huấn luyện thứ hai

Dùng lại năm lượt R4 đầy đủ của seed huấn luyện 42 cộng chỉ số fold. Chạy nhánh bỏ HGT với embedding hợp nhất đi trực tiếp vào predictor trên cùng năm fold và cùng ID âm. Phân hoạch và bộ sinh mẫu âm khi fit dùng seed 1234. Mỗi nhánh chọn checkpoint có AUPR validation lớn nhất, rồi đặt ngưỡng F1 trên validation. Chấm 1.679 bộ ba dương ngoài fit, trung bình mười lượt âm 1:1 trong mỗi fold rồi lấy trung bình đều năm fold.

| Chỉ số | Đầy đủ, seed 42 | Bỏ HGT, seed 42 | Hiệu seed 42 | Hiệu seed 1234 | Hiệu Hình 4b |
|---|---:|---:|---:|---:|---:|
| AUPR | 0,912900 | 0,913089 | +0,000189 | −0,009688 | −0,03840 |
| AUC | 0,917690 | 0,915755 | −0,001936 | −0,006950 | −0,03820 |
| F1, ngưỡng validation | 0,841549 | 0,838091 | −0,003458 | −0,001467 | −0,03820 |

Hiệu là điểm bỏ HGT trừ điểm đầy đủ, tính trước khi làm tròn. Với seed 42, AUPR giảm ở bốn fold nhưng tăng 0,016555 ở fold chỉ số 4, khiến trung bình đổi dấu so với seed 1234. AUC và F1 cũng giảm ở bốn trong năm fold. Kiểm tra riêng việc chọn lượt âm cho thấy ngay cả khi được chọn lượt có hiệu âm nhất trong 11 lượt lưu ở từng fold cho từng chỉ số, trung bình năm fold ở seed 42 chỉ xuống đến −0,015482 (AUPR), −0,009820 (AUC) và −0,018255 (F1). Cận này chỉ áp dụng cho các checkpoint, ID âm và quy tắc chấm đã lưu. Đã đối chiếu cả 220 vector điểm (hai nhánh × hai seed × năm fold × 11 lượt) với phép đếm cặp thắng/hòa cho AUC, tích phân PR theo nhóm đồng điểm và đếm TP/FP ở ngưỡng validation, sai số tuyệt đối dưới 10⁻¹².

**Quyết định.** Trong thiết kế R4 này, hai seed cùng cho AUC và F1 giảm trung bình khi bỏ HGT. Chiều AUPR phụ thuộc seed và cả hai seed đều chưa tái hiện được độ giảm công bố. Hai seed dùng chung một phân hoạch. Epoch validation chọn cho hai nhánh khác nhau ở cả mười cặp seed–fold, độ lệch từ 10 đến 240 epoch. Ưu tiên đối chiếu ở cùng số bước cập nhật bằng cách khóa trước epoch sớm hơn trong hai checkpoint validation của từng cặp, giữ nguyên điểm đo và mẫu âm. Phép đối chiếu đó kiểm tra độ nhạy với thời điểm đánh giá; việc xác định quy tắc của tác giả vẫn cần bằng chứng riêng.

Chạy từng fold bằng `replay_r4_v32_fold.py --dataset v2.0 --fold N --train-seed 42 --no-hgt direct` với N từ 0 đến 4. Chấm bằng `score_figure4b_v20_hgt.py --train-seed 42`. [Điểm từng fold, epoch, ngưỡng và cận của seed 42](../paper_repro/evidence/table4-v20/fig4b-hgt-paired-train42.json) · [Đối chứng seed 1234](../paper_repro/evidence/table4-v20/fig4b-hgt-paired.json)

### Hình 4b v2.0 · Đối chứng bỏ HGT trực tiếp tại cùng epoch

Trong từng cặp seed–fold, dùng epoch sớm hơn giữa hai mốc có AUPR validation cao nhất đã lưu ở lượt trước. Theo thứ tự fold 0 đến 4, mốc chung là 130, 160, 70, 140, 70 cho seed 1234 và 130, 90, 70, 150, 80 cho seed 42. Dùng lại 13 bộ điểm đúng epoch, trong đó có ba bộ của mô hình đầy đủ đã lưu từ đối chứng CL. Dựng bảy bộ còn thiếu (năm lượt bỏ HGT và hai lượt đầy đủ). Mỗi nhánh đặt ngưỡng F1 trên validation của chính nó tại mốc chung. Tập test vẫn gồm 1.679 bộ ba dương. Các nhánh dùng cùng ID và mười lượt âm 1:1 để lấy trung bình trong từng fold, sau đó lấy trung bình đều năm fold.

| Hiệu bỏ HGT trực tiếp trừ đầy đủ | Seed 1234, epoch riêng | Seed 1234, epoch chung | Seed 42, epoch riêng | Seed 42, epoch chung | Hình 4b |
|---|---:|---:|---:|---:|---:|
| AUPR | −0,009688 | −0,006779 | +0,000189 | −0,004303 | −0,038400 |
| AUC | −0,006950 | −0,009308 | −0,001936 | −0,008537 | −0,038200 |
| F1 tại ngưỡng validation | −0,001467 | −0,006303 | −0,003458 | −0,009977 | −0,038200 |

Ở mốc chung, cả AUPR và AUC giảm trong 10/10 cặp seed–fold, F1 giảm trong 8/10. Riêng fold 4 của seed 42, hiệu AUPR từ +0,016555 khi chọn mốc riêng chuyển thành −0,00948 khi so hai nhánh tại epoch 80. Điểm của nhánh bỏ HGT ở fold này giữ nguyên. Mốc đánh giá nhánh đầy đủ đổi từ 320 xuống 80. Kết quả cho thấy việc chọn mốc đủ để làm đổi dấu AUPR trung bình ở seed 42. Cả hai seed dùng chung phân hoạch. Mười cặp seed–fold là các phép so ghép cặp trên phân hoạch này.

Nếu cho chọn lượt âm bất lợi nhất cho nhánh bỏ HGT trong 11 lượt lưu ở từng fold, cận nhỏ nhất của hiệu trung bình (AUPR, AUC, F1) là (−0,014562, −0,013432, −0,020208) cho seed 1234 và (−0,010972, −0,011731, −0,020845) cho seed 42. Mỗi cận tính riêng cho một chỉ số. Mức giảm của Hình 4b nằm ngoài các cận đó. Với cùng các ID và ngưỡng đã lưu, một phép chấm riêng từ 220 vector điểm cho kết quả khớp trong dung sai tuyệt đối 10⁻¹².

**Quyết định.** Đối chứng R4 ở mốc chung tái hiện được chiều của cả ba hiệu trung bình ở hai seed. Độ lớn của cả ba hiệu vẫn thấp hơn số công bố. Kết quả áp dụng cho cách nối trực tiếp của R4, với mốc chung do validation xác định. Câu hỏi kế tiếp là mức giảm AUC có phụ thuộc vào cách chọn bộ ba âm hay không. Ở đúng các checkpoint này, ưu tiên đo AUC trên toàn bộ bộ ba chưa ghi nhận và trên bộ ba thuộc cặp chưa có loại nào, sau khi loại cặp âm dùng để fit. Kiểm tensor khớp điểm validation và test đã lưu trước khi diễn giải.

Lệnh dựng cho seed S và fold N là `replay_r4_v32_fold.py --dataset v2.0 --fold N --train-seed S --no-hgt direct --common-epoch`, với S bằng 1234 hoặc 42 và N từ 0 đến 4. Chấm bằng `score_figure4b_v20_hgt.py --train-seed S --common-epoch`. [Chi tiết seed 1234](../paper_repro/evidence/table4-v20/fig4b-hgt-paired-common.json) · [Chi tiết seed 42](../paper_repro/evidence/table4-v20/fig4b-hgt-paired-train42-common.json)

### Hình 4b v2.0 · Ảnh hưởng của tập âm khi bỏ HGT trực tiếp

Giữ hai seed và các mốc epoch chung của lượt trước. Dùng lại tám tensor và dựng 12 tensor còn thiếu đến đúng epoch đã khóa. Mỗi tensor chứa 495 × 383 × 4 điểm. Cả 20 tensor khớp từng điểm với ID validation và 11 lượt test đã lưu. Trong từng seed, các fold test phủ đúng một lần toàn bộ 1.679 bộ ba dương. Hai seed dùng chung một phân hoạch.

Bảng ghi hiệu bỏ HGT trực tiếp trừ mô hình đầy đủ, trung bình đều năm fold. Cả hai tập âm đã loại mọi cặp dùng làm âm khi huấn luyện loss tồn tại. AUC dùng toàn bộ quần thể đủ điều kiện. AUPR và F1 là kỳ vọng khi rút đều, không hoàn lại, một âm cho mỗi dương trong fold. Ngưỡng F1 được khóa riêng trên validation của mỗi nhánh.

| Tập âm sau khi loại cặp dùng làm âm khi fit | Seed | Δ AUC | Δ AUPR kỳ vọng 1:1 | Δ F1 kỳ vọng 1:1 |
|---|---:|---:|---:|---:|
| Mọi bộ ba chưa ghi nhận | 1234 | −0,010451 | −0,007650 | −0,008758 |
| Chỉ cặp chưa có loại nào trong tensor nhãn | 1234 | −0,010511 | −0,007765 | −0,008920 |
| Mọi bộ ba chưa ghi nhận | 42 | −0,009453 | −0,005906 | −0,011202 |
| Chỉ cặp chưa có loại nào trong tensor nhãn | 42 | −0,009488 | −0,005898 | −0,011403 |
| Hình 4b | | −0,038200 | −0,038400 | −0,038200 |

Tập thứ nhất có 712.061–712.421 ứng viên mỗi fold. Tập thứ hai bỏ thêm 4.313 bộ ba chưa ghi nhận loại đang xét nhưng cùng cặp đã ghi nhận một loại khác. Đổi tập âm làm hiệu AUC dịch dưới 0,000061 ở cả hai seed. Cả năm fold ở mỗi seed đều cho AUC giảm ở cả hai tập. Phép đếm tỷ lệ thắng với nửa điểm cho hòa khớp với ROC-AUC trong dung sai tuyệt đối 10⁻¹².

Cho từng fold tự chọn tỷ trọng hai nhóm âm, với cùng tỷ trọng cho hai nhánh và phân bố đều bên trong mỗi nhóm. Cận nhỏ nhất của hiệu AUC trung bình là −0,010511 ở seed 1234 và −0,012451 ở seed 42. Đã kiểm cả 32 cách chọn đầu mút theo fold cho mỗi seed. Ngay cả cận nhỏ hơn cũng còn cách −0,038200 trong hình khoảng 0,02575. Đây là cận cho AUC quần thể hoặc kỳ vọng theo cách lấy mẫu trên. Một lượt âm hữu hạn cụ thể có thể nằm ngoài cận của kỳ vọng.

**Quyết định.** Phép bỏ HGT trực tiếp trong R4 tái hiện được chiều giảm trên phân hoạch này. Hai định nghĩa âm đã kiểm chưa giải thích được độ giảm công bố ở cả ba chỉ số. Để phân biệt khả năng xếp hạng cặp với khả năng xếp hạng loại, phép kiểm tiếp theo có thể giữ cố định từng cặp miRNA–bệnh test, so thứ hạng loại đã ghi nhận với các loại chưa ghi nhận của chính cặp đó giữa hai nhánh. Điểm tồn tại là thừa số chung trong cặp. Có thể dùng 20 tensor hiện có cho phép chẩn đoán này.

Dùng `figure4b_v20_population.py score --direct-hgt-bypass` để chấm AUC. Nếu thiếu tensor, chạy `build --seed S --fold N --direct-hgt-bypass` từ cùng script với OPENBLAS_NUM_THREADS và MKL_NUM_THREADS bằng 1. Chấm AUPR và F1 bằng `score_figure4b_v20_balanced.py --direct-hgt-bypass`. [AUC, nguồn tensor và cận từng fold](../paper_repro/evidence/table4-v20/fig4b-hgt-common-negative-populations.json) · [AUPR và F1 cân bằng](../paper_repro/evidence/table4-v20/fig4b-hgt-common-balanced-pr-f1.json)

### Hình 4b v2.0 · HGT ảnh hưởng đến thứ hạng cặp hay thứ hạng loại?

Dùng lại 20 tensor ở mốc epoch chung của hai seed. Với mỗi bộ ba dương test, giữ miRNA và bệnh cố định, so điểm loại đã ghi nhận với từng loại chưa ghi nhận trên chính cặp đó. Loại mọi loại đã biết khác khỏi tập đối chiếu. Một lần thắng được một điểm, hòa được nửa điểm. Lấy trung bình trên các loại đối chiếu của từng bộ ba, rồi trên các bộ ba trong fold và cuối cùng trên năm fold. Cả 1.679 bộ ba đủ điều kiện, tạo 4.635 phép so trong mỗi seed. Có 264 bộ ba mà cặp đã xuất hiện với loại khác trong fit và 1.415 bộ ba thuộc cặp chưa xuất hiện trong fit.

| Đại lượng (bỏ HGT trực tiếp trừ đầy đủ) | Seed 1234 | Seed 42 |
|---|---:|---:|
| Thứ hạng loại trong cùng cặp, toàn bộ | −0,010720 | +0,000904 |
| Thứ hạng loại, cặp đã gặp trong fit | +0,016231 | +0,019021 |
| Thứ hạng loại, cặp chưa gặp trong fit | −0,015546 | −0,002707 |
| Thứ hạng loại, trung bình đều các loại có mẫu trong fold | −0,006088 | −0,002510 |
| AUC xếp hạng cặp theo tổng điểm các loại | −0,010802 | −0,011354 |

Thứ hạng loại trên toàn bộ bộ ba đạt 0,589527 ở mô hình đầy đủ và 0,578807 ở nhánh bỏ HGT cho seed 1234. Seed 42 lần lượt đạt 0,572741 và 0,573645. Ở phép chấm AUC theo cặp, mỗi cặp dương test xuất hiện một lần trong mỗi fold. Nhóm đối chiếu gồm mọi cặp chưa có loại trong tensor nhãn, đã loại các cặp âm dùng khi fit. Tổng bốn điểm loại của mỗi cặp xấp xỉ điểm tồn tại do R4 nhân điểm tồn tại với phân bố softmax của bốn loại.

**Đối chiếu trực tiếp trên AUC bộ ba.** Tách tensor của từng nhánh thành tổng điểm của cặp và phân bố loại chuẩn hóa theo tổng đó. Lần lượt thay một thành phần của nhánh đầy đủ bằng thành phần tương ứng của nhánh bỏ HGT, chấm AUC trên đúng bộ ba dương và quần thể âm thuộc cặp chưa có loại đã loại âm fit. Thử cả hai thứ tự thay và lấy trung bình phần thay đổi ứng với từng thành phần. Ghép lại hai thành phần của cùng nhánh khôi phục đúng toàn bộ tensor float32 ban đầu. Đếm độc lập với ROC-AUC cho đủ 40 tổ hợp nhánh, seed và fold khớp trong dung sai 10⁻¹².

| Phần thay đổi AUC bộ ba | Seed 1234 | Seed 42 |
|---|---:|---:|
| Thay tổng điểm của cặp | −0,010998 | −0,011583 |
| Thay phân bố loại trong cặp | +0,000486 | +0,002094 |
| Hiệu AUC bộ ba quan sát | −0,010511 | −0,009488 |

Hiệu của phần tổng điểm cặp âm ở cả mười tổ hợp seed–fold. Ở cả hai seed, phần phân bố loại bù lại một phần độ giảm trung bình. Đây là phân tích đầu ra ở các checkpoint đã chọn, với cách chia phần tương tác đều theo hai thứ tự. Hai seed dùng chung một phân hoạch. Dấu thay đổi thứ hạng loại còn phụ thuộc nhóm cặp và cách lấy trung bình. Kết quả làm rõ độ giảm trong R4; độ giảm AUC −0,0382 trong Hình 4b vẫn chưa được tái hiện.

**Hướng tiếp theo.** Kiểm tra hiện tượng này khi chỉ dùng cặp âm chưa có liên kết trong ma trận nhị phân của release. Release có 5.430 cặp liên kết, gồm cả 3.932 cặp chưa có nhãn loại. Tách riêng nhóm đó, giữ nguyên trạng thái fit, tập dương và cách ghép điểm để đo tác động của các liên kết có thật nhưng thiếu nhãn loại đối với phép so hai nhánh.

Chạy `paper_repro/score_figure4b_v20_hgt_ranks.py` bằng Python của workspace. [Kết quả, số lần thắng và hòa theo fold](../paper_repro/evidence/table4-v20/fig4b-hgt-common-ranks.json) · [Mã chấm](../paper_repro/score_figure4b_v20_hgt_ranks.py)

### Hình 4b v2.0 · Tách các liên kết nhị phân chưa có nhãn loại

Ba tệp liên kết ở release `06f9ba3` cho cùng 5.430 cặp có liên kết. Đối chiếu trực tiếp 1.679 bộ ba R4 với ID của release xác nhận 1.498 cặp có nhãn loại. Còn 3.932 cặp chỉ biết có liên kết. Kiểm trên 20 tensor cũ, giữ nguyên mô hình, mốc epoch chung, ID dương và phân hoạch. Sau khi loại các cặp từng dùng làm âm khi fit, mỗi fold còn 3.697–3.739 cặp chỉ biết có liên kết và 173.207–173.310 cặp chưa ghi nhận liên kết trong release.

| Đối chứng cho cùng bộ ba dương test | Seed | AUC đầy đủ | AUC bỏ HGT | Hiệu bỏ HGT trừ đầy đủ |
|---|---:|---:|---:|---:|
| Cả hai nhóm cặp chưa có loại (lượt trước) | 1234 | 0,928988 | 0,918476 | −0,010511 |
| Chỉ cặp chưa ghi nhận liên kết | 1234 | 0,933331 | 0,922810 | −0,010520 |
| Chỉ cặp đã có liên kết, chưa có loại | 1234 | 0,726355 | 0,716275 | −0,010080 |
| Cả hai nhóm cặp chưa có loại (lượt trước) | 42 | 0,926859 | 0,917371 | −0,009488 |
| Chỉ cặp chưa ghi nhận liên kết | 42 | 0,931202 | 0,921712 | −0,009490 |
| Chỉ cặp đã có liên kết, chưa có loại | 42 | 0,724253 | 0,714863 | −0,009389 |

Mỗi cặp đối chứng đóng góp bốn bộ ba ứng viên. Khi cặp có liên kết nhưng chưa biết loại, cả bốn loại đều mang trạng thái chưa ghi nhận. AUC thấp hơn trên nhóm này thể hiện độ khó của phép xếp hạng. Lọc nhóm này ra làm AUC tuyệt đối của mỗi nhánh tăng khoảng 0,00434, nhưng hiệu chỉ dịch −0,0000090 và −0,0000017 theo thứ tự seed. Ngay cả khi cho từng fold chọn tỷ trọng tùy ý giữa hai nhóm, với cùng tỷ trọng cho hai nhánh và lấy đều trong mỗi nhóm, cận dưới của hiệu AUC quần thể là −0,011655 và −0,011850. Cả hai còn cách mức −0,0382 trong hình trên 0,026. Đã kiểm toàn bộ 32 tổ hợp đầu mút ở mỗi seed.

**Nguồn chênh lệch.** Trên các cặp chưa ghi nhận liên kết, thay tổng điểm cặp giữa hai nhánh làm AUC bộ ba đổi −0,011024 và −0,011603. Thay phân bố loại đóng góp +0,000504 và +0,002113. Hai thành phần dùng trung bình cả hai thứ tự thay. Tái tổ hợp AUC của hai nhóm theo số ứng viên ở từng fold khôi phục cả bốn phép ghép điểm của lượt trước trong dung sai 10⁻¹². Phép đếm thắng/hòa và ROC-AUC độc lập khớp ở cùng dung sai.

**Đọc theo nhãn nhị phân.** Khi dùng chính các cặp chỉ biết có liên kết làm dương, so với các cặp chưa ghi nhận liên kết và xếp hạng bằng tổng điểm cặp, AUC đầy đủ/bỏ HGT là 0,817712/0,816550 và 0,820250/0,819207. Phép này đo thứ hạng liên kết nhị phân, không cần suy ra loại nào trong bốn loại là đúng. Đây là đánh giá hồi cứu trên cùng dữ liệu nguồn.

**Quyết định.** Có thể khép giả thuyết rằng việc đưa cặp chỉ biết liên kết vào tập âm **khi chấm** giải thích độ giảm AUC công bố, trong phạm vi checkpoint, tập dương và hai nhóm đã kiểm. Vẫn còn một sai khác cụ thể ở **khâu huấn luyện**. Theo thứ tự fold 0 đến 4, mẫu âm cho loss tồn tại chứa 235, 193, 202, 234 và 229 cặp đã được release ghi nhận có liên kết, tương ứng 1,75–2,12% số cặp âm khi fit. Hai seed dùng cùng các ID này.

Phép kiểm tiếp theo ưu tiên fold 0, seed huấn luyện 1234, epoch chung 130. Thay 235 cặp có liên kết bằng 235 cặp chưa ghi nhận liên kết đủ điều kiện. Đối chứng thay cùng số lượng cặp âm chưa ghi nhận, giữ các cặp có liên kết trong mẫu fit. Dùng chung 235 ID thay thế cho hai can thiệp, khóa trước ID, số mẫu, đồ thị ban đầu, quy tắc cập nhật, seed và tập chấm, để đồ thị động cập nhật theo đúng huấn luyện. So hiệu bỏ HGT trừ đầy đủ trên cùng tập đánh giá đã khóa, dùng checkpoint gốc làm tham chiếu. Đây là kiểm tra độ nhạy của R4 với nhãn tồn tại khi fit. Giao thức lấy âm của tác giả vẫn chưa xác định.

Chấm bằng `paper_repro/score_figure4b_v20_binary_links.py` trong Python của workspace. [Số liệu theo fold và cận khi thay tỷ trọng](../paper_repro/evidence/table4-v20/fig4b-hgt-binary-links.json) · [Mã đối chiếu](../paper_repro/score_figure4b_v20_binary_links.py)

### Hình 4b v2.0 · Thay 235 cặp âm khi huấn luyện trên fold 0

Pilot dùng phân hoạch 1234, fold 0, seed huấn luyện 1234 và epoch 130 như đã chốt. Trong 11.080 cặp lấy làm âm cho loss tồn tại, 235 cặp được ghi nhận là có liên kết trong release. Lượt can thiệp thay cả 235 cặp đó. Lượt đối chứng giữ chúng và thay 235 cặp chưa ghi nhận liên kết, chọn đều không hoàn lại từ mẫu fit ban đầu. Hai lượt dùng chung 235 cặp mới chưa ghi nhận liên kết, đủ điều kiện fit và nằm ngoài mẫu ban đầu. ID và mặt nạ chấm được lưu trước khi huấn luyện. Seed rút ID là 1234, dùng bộ sinh riêng với mô hình. Can thiệp chỉ đổi các hàng tương ứng của tensor âm dùng trong loss tồn tại. Siêu tham số, dữ liệu đầu vào, khởi tạo từng nhánh và quy tắc cập nhật đồ thị giữ như lượt R4 gốc.

Chấm cùng 336 bộ ba dương trên 330 cặp test. Trong tập 173.310 cặp chưa ghi nhận liên kết đủ điều kiện chấm ở lượt trước, 235 cặp mới được dùng làm âm khi fit ở cả hai can thiệp. Loại trước các ID này khỏi tập chấm của cả ba điều kiện, kể cả tham chiếu gốc, để giữ chung 173.075 cặp (692.300 bộ ba đối chiếu). Đã khớp lại điểm tham chiếu với báo cáo cũ trên mặt nạ cũ. Dựng lại hai lượt gốc qua cùng cơ chế cấp tensor âm và kiểm toàn bộ hai tensor đầu ra khớp từng phần tử với bản lưu. Mỗi lượt can thiệp kiểm đã bắt đúng tensor âm một lần, đúng epoch và điểm chấm mười lượt âm theo evaluator R4.

| Mẫu âm khi fit | AUC bộ ba đầy đủ | AUC bộ ba bỏ HGT | Hiệu bỏ HGT trừ đầy đủ |
|---|---:|---:|---:|
| Gốc | 0,933525 | 0,932521 | −0,001004 |
| Thay 235 cặp đã biết có liên kết | 0,931716 | 0,934640 | +0,002924 |
| Đối chứng thay 235 cặp chưa ghi nhận liên kết | 0,928537 | 0,930442 | +0,001905 |

So với lượt gốc, việc thay các cặp đã biết có liên kết làm hiệu AUC tăng 0,003928. Riêng lượt đối chứng đã làm hiệu tăng 0,002909 và đổi dấu. Hiệu giữa hai can thiệp là **+0,001019**. Hai chỉ số phụ cho cùng chiều với độ lớn khác nhau. Hiệu giữa hai can thiệp là +0,000118 cho AUC theo cặp và +0,003050 cho AUC bộ ba trung bình trên mười lượt âm cũ. Điểm AUC quần thể được chấm theo số cặp thắng/hòa và đối chiếu bằng ROC-AUC, dung sai tuyệt đối 10⁻¹².

**Quyết định.** Trong pilot này, bỏ các nhãn âm mâu thuẫn ở khâu fit không đưa hiệu bỏ HGT về phía mức −0,0382 của Hình 4b. Việc đổi dấu còn xảy ra khi thay các cặp âm thông thường. Số +0,001019 phụ thuộc một fold, một seed và một bộ ID thay thế. Chưa có căn cứ dùng nó làm ước lượng cho năm fold hoặc kết luận việc xử lý liên kết thiếu loại vô tác dụng. Ưu tiên kế tiếp là truy nguồn các ID âm từ bộ nạp dữ liệu tới loss tồn tại trong release đã khóa, kiểm số phần tử và giao với 3.932 liên kết thiếu loại tại đúng điểm gọi loss. Cần phân biệt giao thức CV của release và CV bộ ba R4 trước khi quyết định có mở rộng pilot.

Tái chạy với OPENBLAS_NUM_THREADS và MKL_NUM_THREADS bằng 1. Trong `pilot_hgt_fit_negatives.py`, chạy `lock`, rồi `run --condition C --arm A` cho C thuộc {remove_linked, control} và A thuộc {full, direct}, cuối cùng chạy `score`. [ID đã khóa](../paper_repro/evidence/table4-v20/hgt-fit-negatives-fold0/ids.npz) · [Kết quả và hash các tensor](../paper_repro/evidence/table4-v20/hgt-fit-negatives-fold0/results.json) · [Mã pilot](../paper_repro/pilot_hgt_fit_negatives.py)

### HMDD v2.0 · Truy các cặp âm tại loss tồn tại của release

Chạy mã gốc ở `06f9ba3` trên CPU với cấu hình C1. Loader đọc CSV gồm 1.679 bộ ba có loại, ghi giá trị loại cuối lên ma trận 495 × 383 và thu được 1.498 cặp khác 0. Trong 188.087 ô bằng 0 có toàn bộ 3.932 cặp chỉ biết có liên kết theo ba tệp nhị phân của release. Hàm `preprocess_indices` xáo trộn và chia fold trên cặp. `Dataset` chuyển tập ID train cho `train_epoch_optimized`. Trainer rút bằng `torch.randperm` tối đa mười âm cho mỗi dương **trước** vòng lặp epoch và dùng lại tensor đó trong các lần gọi loss của fold. Cả năm fold đều có 1.072 cặp dương fit và 135.416 ứng viên âm.

| Fold (từ 0) | Cặp chỉ có nhãn nhị phân trong tập ứng viên âm | Đã vào loss, trên 10.720 âm | Tỷ trọng trong tổng hạng tử loss âm, lần gọi đầu |
|---:|---:|---:|---:|
| 0 | 2.827 | 258 | 2,31% |
| 1 | 2.860 | 257 | 2,29% |
| 2 | 2.821 | 232 | 2,02% |
| 3 | 2.833 | 219 | 1,85% |
| 4 | 2.847 | 210 | 1,87% |

Trace chạy qua forward của mô hình và hàm loss nguyên bản, dừng trước cập nhật trọng số. Kiểm từng ID sau bước lọc chỉ số và đối chiếu gradient theo xác suất tồn tại ở kênh 0. Đạo hàm loss dương tại tất cả ID giao nhau, nên hạng tử này gây áp lực giảm xác suất tồn tại ở các cặp đã ghi nhận liên kết. Tỷ trọng trong bảng chỉ đo thành phần âm của focal loss ở lần gọi đầu. Mỗi fold được khởi tạo độc lập bằng seed 1234. Riêng fold 0, SHA-256 của 10.720 ID theo thứ tự và loss tồn tại 0,74973649 khớp trace C1 cũ. Các số fold 1–4 mô tả lần truy này. Chuỗi RNG của một lượt C1 chạy liên tiếp đủ 650 epoch mỗi fold sẽ phụ thuộc các fold trước. Với cách rút đều của trainer, số cặp mâu thuẫn kỳ vọng theo tập ứng viên là 223,32–226,41 mỗi fold.

**Tác động khi chấm, dùng điểm đã lưu của lượt C1 đủ epoch.** Từng fold có 268 dương test và 33.854 cặp được xem là âm, trong đó 687–726 cặp đã ghi nhận liên kết nhưng thiếu loại. Giữ cố định toàn bộ dương test và điểm kênh tồn tại. AUC trung bình đều năm fold là 0,974127 khi dùng tất cả âm, 0,977736 khi chỉ dùng cặp chưa ghi nhận liên kết và 0,805766 khi chỉ dùng nhóm đã ghi nhận liên kết nhưng thiếu loại làm đối chiếu. Ở từng fold, trung bình theo kích thước hai nhóm khôi phục AUC gốc trong dung sai 10⁻¹². Đây là AUC theo cặp trên toàn bộ ứng viên test của C1. Việc lọc khi chấm tăng AUC khoảng 0,003609 và không đo tác động của việc thay mẫu âm khi fit.

**Quyết định.** Đã xác nhận cơ chế dùng liên kết thiếu loại làm âm trong mã tác giả công khai và đã quan sát trực tiếp tại hàm loss. C1 theo CV cặp và R4 theo CV bộ ba có tập fit, ID và scorer riêng. Kết quả này cùng pilot thay 235 ID chưa đủ cơ sở mở rộng can thiệp đó trên cả năm fold để giải thích độ giảm AUC Hình 4b. Chốt nhánh truy nguồn ở đây. Ưu tiên tái hiện tiếp theo là đối chiếu cách tạo **điểm bộ ba** từ đầu ra của release với scorer trong các hiện vật CV bộ ba có nguồn, trước khi quyết định chạy thêm mô hình.

Chạy `paper_repro/trace_release_fit_negatives.py` bằng Python của workspace trên CPU, đặt PYTHONIOENCODING=utf-8. [Số liệu và thông tin giao thức](../paper_repro/evidence/release-reproduction/v20-fit-loss-trace.json) · [ID âm và tập giao, chỉ số từ 0](../paper_repro/evidence/release-reproduction/v20-fit-loss-ids.npz) · [Mã truy](../paper_repro/trace_release_fit_negatives.py)

### HMDD v2.0 · Một vector điểm của DHGCMDA được chấm thế nào trên bộ ba?

Release `06f9ba3` trả năm giá trị cho mỗi cặp, gồm xác suất tồn tại và bốn xác suất loại có tổng bằng một. Nhánh test đã truy lấy kênh đầu cho bài toán tồn tại và lấy argmax trên bốn kênh sau cho Top-1. Nhánh này chưa cho biết tác giả chuyển năm giá trị thành một điểm cho một bộ ba ở Bảng 4 bằng cách nào. TDRC cung cấp phép đối chiếu độc lập. Mã CV bộ ba của TDRC tra trực tiếp ô (miRNA, bệnh, loại) trong tensor dự đoán của chính mô hình. Mỗi tập dương được ghép với mười mẫu âm 1:1, rút từ các ô bằng 0. Hàm chấm dùng 999 ngưỡng và lấy F1 cao nhất trên mẫu test. Hai tệp mã TDRC trong workspace khớp SHA-256 sau chuẩn hóa xuống dòng với phiên bản nguồn đã kiểm. [Evaluator TDRC](https://github.com/BioMedicalBigDataMiningLab/TDRC/blob/1de1a878f5d79d3676ecf66f3b2329c3c90e5796/experiments.py) · [Mô hình TDRC](https://github.com/BioMedicalBigDataMiningLab/TDRC/blob/1de1a878f5d79d3676ecf66f3b2329c3c90e5796/method.py)

**C1, năm fold chia theo cặp.** Kiểm lại 1.679 bộ ba và thứ tự bốn loại với CSV release. Chỉ dùng các cặp có điểm test đã lưu, khôi phục tất cả nhãn thật trên từng cặp. Năm fold có tổng 1.509 lượt bộ ba dương. Dùng sampler TDRC trong tập cặp test của từng fold, rồi chấm cùng ID bằng ba cách đọc vector gốc. Cột cuối so sánh một loại đã ghi nhận với một loại chưa ghi nhận ngay trong cùng cặp, thắng tính 1 và hòa tính ½. Có 4.149 so sánh, các fold được lấy trung bình đều.

| Điểm gán cho loại k | AUPR | AUC | F1 cao nhất trên test | Tỷ lệ thắng trong cùng cặp |
|---|---:|---:|---:|---:|
| Xác suất tồn tại của cặp | 0,96316 | 0,97166 | 0,92785 | 0,50000 |
| Xác suất loại k | 0,71227 | 0,62665 | 0,66708 | 0,74790 |
| Tích hai xác suất | 0,88314 | 0,86707 | 0,79405 | 0,74790 |

F1 của kênh tồn tại gần 0,9278 công bố dù mọi loại trong cùng cặp nhận điểm bằng nhau. Đây là phản ví dụ cho việc lấy độ gần F1 làm bằng chứng nhận diện scorer. C1 giữ nguyên phân hoạch theo cặp và mẫu âm chỉ trải trên các cặp test có điểm. Số này không ước lượng hiệu năng của mô hình được huấn luyện theo CV bộ ba của tác giả.

**R4, năm fold chia theo bộ ba.** Áp dụng cùng hàm chấm cho hai nhánh đầy đủ và bỏ HGT trực tiếp tại epoch chung từng fold. Hai seed huấn luyện dùng cùng phân hoạch 1234, gồm 1.679 dương, và dùng chung mười lượt âm lưu sẵn mỗi fold. Đây là các ID của R4. Từ tensor tích đã lưu, cộng theo trục loại để khôi phục xác suất tồn tại và chia từng ô cho tổng để khôi phục xác suất loại. Ở ba fold có đầu ra thô cùng epoch (0, 2, 4 của nhánh đầy đủ seed 1234), sai số tuyệt đối lớn nhất của hai phép khôi phục dưới 1,1 × 10⁻⁷.

| Điểm bộ ba | ΔAUC seed 1234 | ΔAUC seed 42 | ΔF1 seed 1234 | ΔF1 seed 42 |
|---|---:|---:|---:|---:|
| Xác suất tồn tại | −0,00948 | −0,01064 | −0,01584 | −0,01525 |
| Xác suất loại | +0,00153 | +0,00439 | +0,00338 | +0,00400 |
| Tích hai xác suất | −0,00931 | −0,00854 | −0,00983 | −0,00938 |
| Hình 4b, hiệu bỏ HGT trừ đầy đủ | −0,03820 | −0,03820 | −0,03820 | −0,03820 |

Hàng cuối là cùng một mốc trên hình, lặp để tiện đối chiếu. Cả ba quy tắc trên hai seed đều cho độ giảm AUC nhỏ hơn mức trên hình, hoặc đổi dấu. Chỉ riêng việc đổi cách đọc ba kênh điểm ứng viên trên các đầu ra này chưa giải thích được hiệu HGT. Kết quả không đặt cận cho một phân hoạch hoặc checkpoint chưa quan sát. Giữ kết luận tái hiện một phần. Bước nghiên cứu kế tiếp là đối chiếu hàng TDRC v2.0 của Bảng 4 với baseline TDRC cục bộ và giao thức CV bộ ba nguyên bản, xác định phần nào của sai khác có thể tách được khi mô hình vốn đã trả một điểm cho mỗi bộ ba. Các JSON B7 hiện có chứa chỉ số tổng hợp theo fold, nên cần kiểm kê điểm có ID trước khi quyết định chạy lại baseline.

Chạy `paper_repro/check_triplet_score_contract.py` bằng Python của workspace với OPENBLAS_NUM_THREADS và MKL_NUM_THREADS bằng 1. [Điểm và hiệu từng fold](../paper_repro/evidence/table4-v20/fig4b-tdrc-score-contract.json) · [Mã kiểm](../paper_repro/check_triplet_score_contract.py)

### Bảng 4 v2.0 · Tách ảnh hưởng cách chấm, mẫu âm và fold trên hàng TDRC

TDRC xuất trực tiếp một điểm cho mỗi bộ ba. Bản xuất bản của DHGCMDA ghi AUPR 0,9085, AUC 0,8973 và F1 0,8578 cho hàng TDRC v2.0. Trong workspace, 15 tệp điểm TDRC v2.0 thuộc giao thức theo cặp. Ba lượt B7 theo bộ ba (seed 1, 2, 1234) lưu kết quả theo fold. Dựng lại seed 1234 đã chọn từ trước trên tensor DHGCMDA 495 × 383 × 4. Cả năm fold dừng đúng số vòng của lượt B7 cũ. F1 bằng nhau ở cả năm fold, sai khác tuyệt đối lớn nhất ở AUPR và AUC dưới 0,000002. [Bảng 4 bản xuất bản](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4) · [Kết quả B7 lưu trước](../faithful_repro/results_r5/B7_tdrc_v2.0_triplet_s1234.json)

| Điều kiện, cùng 1.679 bộ ba dương | AUPR | AUC | F1 cao nhất trên test |
|---|---:|---:|---:|
| B7 dựng lại, chia fold và rút âm như B7 | 0,90744 | 0,87627 | 0,83926 |
| Giữ nguyên fold, điểm và ID của hàng trên, dùng hàm chấm TDRC | 0,90744 | 0,87627 | 0,83926 |
| Giữ nguyên mô hình và dương từng fold B7, đổi sang mười mẫu âm của TDRC | 0,91289 | 0,88044 | 0,84351 |
| Chia lại năm fold theo mã TDRC seed 0, fit lại, giữ cách rút âm và chấm TDRC | 0,91177 | 0,87990 | 0,83651 |
| Hàng TDRC trong Bảng 4 | 0,90850 | 0,89730 | 0,85780 |

Mỗi phép so dùng mười lượt 1:1 mỗi fold, lấy trung bình đều. Hàm chấm B7 và TDRC cho cùng ba chỉ số trên các tập đã thử, sai khác lớn nhất giữa các trung bình từng fold dưới 4 × 10⁻¹⁶. Thay mẫu âm làm AUC tăng 0,00417 và F1 tăng 0,00425. Thay phân hoạch và fit lại làm AUC giảm 0,00054 và F1 giảm 0,00700 so với hàng ngay trước. Ở bước này, kích thước tập test cũng đi theo quy tắc chia fold tương ứng. Cả hai lượt dùng cùng tensor nhãn, ma trận bệnh sim_d2 và siêu tham số. Đã chạy lại vòng CV_triplet nguyên bản với tensor dự đoán từng fold, kiểm mặt nạ huấn luyện và ba số làm tròn. Chấm độc lập AUC của cả 150 lượt từ ID và điểm đã lưu. Trên dữ liệu 495 × 383, giao thức TDRC cho AUC thấp hơn bài 0,01740 và F1 thấp hơn 0,02129. Phép kiểm này tách được nguyên nhân bên trong lần chạy cục bộ. Nó chưa định danh được đầu vào hoặc phân hoạch của nhóm DHGCMDA.

**Kiểm tra trực tiếp gói datav2.zip của TDRC.** Bộ này có 324 miRNA, 169 bệnh và 1.675 bộ ba. Trong ma trận tương đồng bệnh, 3.597/28.561 ô là NaN. Chúng phủ đúng toàn bộ hàng và cột của 11 bệnh có tổng cộng 26 bộ ba dương. Giữ giá trị trong gói, đọc bốn kênh theo thứ tự Type1–4 và áp dụng cách xử lý đường chéo của GetData công khai. Ở fold đầu (335 dương test), cả 219.024 điểm dự đoán đều không hữu hạn sau 500 vòng. Ma trận tương đồng miRNA đầu vào vẫn hữu hạn. Vì vậy bộ dữ liệu này ở dạng đã thử chưa cung cấp chỉ số để đối chiếu. Mã GetData công khai đọc v3.2 theo mặc định, nên cách nạp bốn kênh v2.0 ở đây là quyết định của phép kiểm. [Gói dữ liệu TDRC](https://github.com/BioMedicalBigDataMiningLab/TDRC/blob/1de1a878f5d79d3676ecf66f3b2329c3c90e5796/datav2.zip) · [11 tên và kết quả fold đầu](../paper_repro/evidence/table4-v20/tdrc-datav2-triplet.json)

**Quyết định.** Dừng việc đổi hàm chấm trên các điểm TDRC này. Bước đáng làm tiếp là tìm phiên bản ma trận bệnh hoặc quy tắc xử lý 11 tên có nguồn. Kiểm ứng viên trên khối 158 × 158 đã có giá trị và trục tên trước khi điền phần thiếu. Nếu chỉ khôi phục được một phương án độc lập, ghi rõ giả định đó khi diễn giải. Chưa có căn cứ thay đổi mô hình DHGCMDA.

Chạy Python của workspace với OPENBLAS_NUM_THREADS, MKL_NUM_THREADS và OMP_NUM_THREADS bằng 1. Chạy mã kiểm với tham số mặc định để dựng hai phân hoạch, thêm `--distributed-data` để kiểm gói TDRC. [Mã kiểm](../paper_repro/check_tdrc_table4_v20.py) · [Kết quả từng fold](../paper_repro/evidence/table4-v20/tdrc-triplet-v20.json) · [ID và điểm](../paper_repro/evidence/table4-v20/tdrc-triplet-v20-scores.npz)

### TDRC v2.0 · Đối chiếu nguồn ma trận bệnh trước khi xử lý 11 hàng thiếu

Khôi phục RAR từ commit ngày 22/04/2020 của TDRC, trước khi nhóm tác giả thay bằng ZIP ngày 12/09/2021. Ma trận bệnh và cả bốn ma trận liên kết đều khớp từng byte giữa hai bản. Như vậy 3.597 ô NaN đã có trong bản phân phối cũ. Trong gói NMCMDA công khai được kiểm, ma trận bệnh MCD4 là 171 × 171, mọi cặp ngoài đường chéo đều khác 0. TDRC có 8.849 cặp bằng 0 trong khối đã biết. Lấy tập con và đổi thứ tự hàng cột của ma trận MCD4 này không thể khôi phục khối đó. [RAR TDRC năm 2020](https://github.com/BioMedicalBigDataMiningLab/TDRC/blob/358297577556a29a67a1f2bda4ab2ffbfd0e267b/datav2.0.rar) · [Kho NMCMDA được kiểm](https://github.com/ljatynu/NMCMDA/tree/f6941e3eff73f126eb86cfa294529a25ae639479)

Ghép tên bằng cách chuẩn hóa hoa thường, khoảng trắng và dấu phẩy. Chỉ so các tên có đúng một ứng viên, đếm mỗi cặp khác bệnh một lần. Hai ma trận release v2.0 D_SSM1 và D_SSM2 có tên cho cả 11 hàng thiếu. Tuy nhiên chúng lệch lần lượt 2.296 và 3.405 trên 11.325 cặp quan sát ghép được, với sai số trên 10⁻⁶. Ma trận TDRC v3.2 có tên cho ba hàng thiếu và lệch trên 170/4.095 cặp quan sát. Việc ghép tên đơn thuần chưa đủ cơ sở chuyển các giá trị sang phiên bản v2.0.

| Cây MeSH, chỉ dùng vị trí nhánh C và lấy trọng số lớn nhất cho từng đề mục tổ tiên | Tên có điểm ghép được / 158 | Tên thiếu có vị trí C / 11 | Cặp sai trên 10⁻⁶ / số cặp so |
|---|---:|---:|---:|
| Bản xuất Ilios lưu năm 2015 | 152 | 0 | 375 / 11.476 |
| Bản cập nhật MeSH 2017 | 158 | 0 | 120 / 12.403 |
| MeSH 2018 | 158 | 0 | 314 / 12.403 |
| MeSH 2019 | 158 | 0 | 340 / 12.403 |

Bản xuất lưu năm 2015 có đường dẫn thiếu tổ tiên nên chỉ chấm các tên đủ đường dẫn. Các bản 2017–2019 đều xác định đúng toàn bộ 158 hàng có điểm và 11 hàng thiếu bằng tiêu chí có tên trong nhánh C. Nếu xét mọi nhánh MeSH, chín trong 11 tên thiếu lại có vị trí. Kết quả xác định mặt nạ quan sát, chưa xác định quy tắc mà tác giả dùng để đưa ma trận có giá trị thiếu vào huấn luyện.

**Khối điểm tái tạo chính xác.** Trước khi so điểm, tách 158 tên trên cây 2017 theo việc chúng chỉ có vị trí ở nhánh C hay còn có vị trí ở nhánh khác. Toàn bộ khối 152 × 152 của nhóm chỉ có vị trí C khớp từng giá trị, kể cả đường chéo và 3.434 cặp có điểm dương ngoài đường chéo. Cả 120 cặp lệch trong phép dựng theo nhánh C đều liên quan đến ít nhất một trong sáu tên Alzheimer Disease, Dementia, Tourette Syndrome, Huntington Disease, Obesity và Pain. Ví dụ, Dementia–Pain là 0,09375 theo phép dựng và 0,46055568 trong bản TDRC. Dùng toàn bộ nhánh ở phiên bản 2017 cũng còn 120 cặp lệch. Khớp trên khối 152 bệnh chưa định danh duy nhất phiên bản cây tác giả hoặc cách xử lý sáu tên này. [Bản cập nhật cây 2017](https://github.com/ilios/ilios/commit/cf0b53c559da6326bef20fe83b8dc61eb6d9d856) · [Cây 2018 dùng đối chiếu](https://github.com/italodovalle/polyphenols/blob/6822ced08fe10e5463a3706eaac1b5bc5caba815/data/mtrees2018.bin)

**Quyết định.** Giữ nguyên 11 hàng thiếu trong dữ liệu gốc. Bước tiếp theo là dùng các cặp giữa từng tên đa nhánh và 152 bệnh đã khớp để kiểm quy tắc đóng góp của tổ tiên ngoài C. Có thể giữ riêng 15 cặp giữa sáu tên làm phép kiểm dự đoán cho một quy tắc chung. Phép kiểm này có số thật để bác bỏ giả thuyết trước khi cân nhắc xử lý các hàng thiếu hoặc fit lại TDRC. Kết luận tái hiện DHGCMDA vẫn ở mức một phần.

Chạy `paper_repro/check_tdrc_v20_semantic_sources.py` với đường dẫn tới RAR TDRC cũ, RAR NMCMDA và thư mục đệm cho cây công khai. [Kết quả và dấu vân tay tệp](../paper_repro/evidence/table4-v20/tdrc-semantic-sources.json) · [Mã kiểm](../paper_repro/check_tdrc_v20_semantic_sources.py)

### TDRC v2.0 · Khôi phục toàn bộ giá trị ma trận bệnh và chấm một quy ước cho ô thiếu

Đã dựng lại đúng cả 24.964 giá trị hữu hạn (158 × 158) và vị trí của 3.597 ô NaN trên ma trận 169 bệnh. Dùng MeSH 2017, ghép tên như lượt trước và chỉ nhận bệnh có ít nhất một vị trí ở nhánh C. Với vị trí thuộc C, mỗi tổ tiên nhận trọng số 2 mũ âm khoảng cách tới đề mục. Với **vị trí ngoài C của bệnh đã được nhận**, đọc chuỗi mã từ phải sang trái theo từng ký tự, kể cả dấu chấm. Ký tự ở vị trí cuối nhận trọng số 1, mỗi bước sang trái giảm một nửa. Trong một bệnh, giữ trọng số lớn nhất cho từng khóa riêng biệt qua tất cả đường dẫn. Điểm bằng tổng trọng số của các khóa chung ở hai bệnh, chia cho tổng trọng số hai bệnh. Đây là quy tắc thực nghiệm khôi phục được tệp. Chưa tìm thấy mã tạo ma trận để xác nhận thao tác của tác giả hoặc ý nghĩa sinh học của các ký tự.

Suy ra phần trọng số bổ sung từ 105 cặp có điểm dương giữa sáu bệnh đa nhánh và 152 bệnh chỉ thuộc C. Ví dụ, cả 15 cặp dương đối chiếu của Dementia cho cùng phần bổ sung 1,4892578125. Đọc mã F03.615.400 theo quy tắc trên cho đúng giá trị đó. Đã ghi mã ở commit bfda1a7 trước khi chấm 15 cặp giữa sáu bệnh bằng quy tắc vừa tìm được. Ma trận đích đã được khảo sát ở các lượt trước, nên đây là kiểm tra hồi cứu tách theo cặp.

| Quy tắc | Hai bệnh chỉ thuộc C | Một bệnh đa nhánh, một bệnh chỉ thuộc C | Hai bệnh đa nhánh |
|---|---:|---:|---:|
| Chỉ dùng vị trí C | 11.476 / 11.476 | 807 / 912 | 0 / 15 |
| Dùng đề mục tổ tiên ở mọi nhánh | 11.476 / 11.476 | 807 / 912 | 0 / 15 |
| Đề mục cho C, ký tự cho mã ngoài C | 11.476 / 11.476 | 912 / 912 | 15 / 15 |

Bảng đếm số cặp có điểm khớp chính xác. Dựng lại bằng tích ma trận trọng số và chấm riêng theo giao các tập khóa cho cùng kết quả. Sai số tuyệt đối lớn nhất trên toàn khối hữu hạn bằng 0. [Quy tắc và điểm từng cặp](../paper_repro/evidence/table4-v20/tdrc-multibranch.json) · [Mã kiểm](../paper_repro/check_tdrc_v20_multibranch.py)

**Đối chứng huấn luyện.** Giữ đủ 324 miRNA, 169 bệnh và 1.675 bộ ba của datav2.zip. Sau bước xử lý đường chéo của GetData, gán 0 cho ô thiếu trong ma trận bệnh truyền vào TDRC. Khi dựng ma trận tương đồng miRNA từ nhãn huấn luyện, hàm gốc dùng đường chéo bệnh bằng 1. Đây là một giả định độc lập, chọn trước khi chạy. Nó cho phép cả 26 bộ ba thuộc 11 bệnh thiếu dữ liệu xuất hiện trong test, mỗi bộ ba đúng một lần. Cả năm fold seed 0 hội tụ sau 128–135 vòng. Dùng mười lượt âm 1:1 mỗi fold và F1 cao nhất trên test theo evaluator TDRC.

| HMDD v2.0, hàng TDRC | AUPR | AUC | F1 |
|---|---:|---:|---:|
| Gói TDRC, đối chứng ô thiếu bằng 0 | 0,85514 | 0,81822 | 0,77887 |
| Bảng 4 DHGCMDA | 0,90850 | 0,89730 | 0,85780 |
| Đối chứng trừ số công bố | −0,05336 | −0,07908 | −0,07893 |

Đã kiểm hash của điểm lưu và tính lại ba chỉ số từng fold từ nhãn cùng ID của 50 lượt bằng cách đếm TP/FP tại các ngưỡng TDRC. AUC theo ROC chuẩn lệch AUC của evaluator tối đa 0,00000446 trên một lượt. Ba khoảng cách tới bảng đều dưới dung sai thực dụng 0,1. Việc thay NaN bằng 0 là giả định chưa được xác nhận và khoảng cách tới Bảng 4 không đo tác động riêng của giả định đó. Ma trận bệnh của baseline đã được tái tạo đầy đủ ở định dạng phân phối. Mức tái hiện DHGCMDA vẫn là một phần. [Kết quả năm fold](../paper_repro/evidence/table4-v20/tdrc-datav2-zero.json) · [ID và điểm của 50 lượt](../paper_repro/evidence/table4-v20/tdrc-datav2-zero-scores.npz) · [Bảng 4 bản xuất bản](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

**Bước kế tiếp.** Quay lại điểm DHGCMDA đã lưu để kiểm ảnh hưởng của phạm vi cặp ứng viên khi chấm Bảng 4. Dùng các ID miRNA, bệnh và loại ánh xạ duy nhất giữa hai bộ v2.0, công bố số bộ ba giữ lại sau khi kiểm nhãn ở cả hai nguồn. Trên cùng điểm và cùng dương test từng fold, so mẫu âm từ toàn trục release với mẫu âm trong phần trục chung. Phép so này tách hiệu ứng quần thể chấm khỏi thay đổi mô hình và khỏi khác biệt khi dựng ma trận bệnh. Tái chạy đối chứng TDRC bằng `paper_repro/check_tdrc_table4_v20.py --distributed-data-zero` với một luồng BLAS.

### Bảng 4 v2.0 · AUC của R4 khi thu hẹp tập âm sang phần trục chung với TDRC

Đối chiếu tên và nhãn trước khi mở điểm. Trong 324 miRNA và 169 bệnh của TDRC, ghép được duy nhất cả 324 miRNA và 162 bệnh với trục 495 × 383 của release DHGCMDA. Dùng thứ tự loại TDRC 1–4 tương ứng mã release 4, 1, 2, 3 theo phép đối chiếu trước. Ba tên bệnh ánh xạ tới nhiều ID và bốn tên thiếu ánh xạ theo quy tắc chuẩn hóa hiện dùng. Giữ 1.550 bộ ba dương có nhãn ở cả hai nguồn. Trên phần trục chung, chỉ TDRC ghi nhận thêm ba bộ ba, đã loại cả ba khỏi tập âm ở cả hai điều kiện. Bên ngoài phần trục chung còn 129 dương của release và 122 dương của TDRC. Các ô đối chiếu bên ngoài lấy trạng thái chưa ghi nhận theo release.

Dùng mô hình R4 đầy đủ, seed 1234 và điểm tích từ epoch đã chọn theo validation của từng fold. Khớp lại hash năm tensor và điểm test với bản lưu. Mỗi dương chung xuất hiện đúng một lần trong test (307, 317, 299, 308, 319). Giữ nguyên điểm và dương ở mọi phép so. Tính ROC-AUC trên toàn bộ ứng viên âm bằng đếm thứ hạng, hòa tính nửa điểm. Đây cũng là kỳ vọng AUC nếu rút âm đều 1:1. Đối chiếu với roc_auc_score và kiểm phân rã theo kích thước bốn nhóm trục trong từng fold, dung sai tuyệt đối 10⁻¹².

| Điều kiện áp dụng cho âm | Toàn trục release | Chỉ miRNA và bệnh chung | Hiệu chung trừ toàn trục |
|---|---:|---:|---:|
| Tất cả bộ ba chưa ghi nhận đủ điều kiện | 0,92687 | 0,83016 | −0,09671 |
| Loại cặp đã dùng làm âm khi fit | 0,92670 | 0,82976 | −0,09694 |
| Cả miRNA và bệnh đều từng xuất hiện trong bộ ba dương khi fit | 0,79360 | 0,79524 | +0,00164 |

Ở hàng đầu, số ứng viên giảm từ 756.658 còn 208.399. Cả năm fold đều giảm AUC, mức giảm từ 0,08876 đến 0,10378. Với các âm chỉ có miRNA thuộc phần chung, chỉ có bệnh thuộc phần chung, hoặc cả hai đều nằm ngoài, AUC trung bình lần lượt là 0,95137, 0,96095 và 0,98882. Số tham chiếu của DHGCMDA v2.0 trong Bảng 4 là 0,9669. Khoảng cách tuyệt đối từ kỳ vọng AUC tăng từ 0,04003 lên 0,13674 khi giới hạn vào hai trục chung. Dung sai 0,1 phụ thuộc vào tập ứng viên trong phép so này.

Hàng cuối là kiểm tra bổ sung sau khi xem kết quả chính, chỉ lọc âm và vẫn giữ toàn bộ 1.550 dương. Ở toàn trục, chỉ 22,71–24,28% ứng viên có cả hai đầu từng xuất hiện trong nhãn dương dùng khi fit. Tỷ lệ này trên trục chung là 76,36–82,17%. Khi giới hạn hai tập âm về điều kiện đó, hiệu AUC chỉ còn +0,00164. Điều này cho thấy thành phần ứng viên theo mức độ xuất hiện trong dữ liệu fit có ảnh hưởng lớn đến phép so. Nó chưa xác định cách tác giả rút âm, hoặc tác động nhân quả của việc có một liên kết trong fit.

**Quyết định.** Giữ kết luận tái hiện một phần. Thu hẹp tập âm theo trục TDRC làm kỳ vọng AUC của R4 đi xa số công bố. Bước tiếp theo có thể so R4 và đối chứng TDRC trên cùng bộ ba dương ngoài fit và cùng ID âm đã lưu của TDRC, đồng thời báo cáo các cặp từng được dùng làm âm khi fit R4. Phép so đó trực tiếp kiểm tra thứ hạng hai mô hình trên các ứng viên giống nhau. Cần ghi rõ mỗi mô hình dùng phân hoạch huấn luyện riêng.

Tái chạy bằng `paper_repro/check_r4_tdrc_candidate_axes.py`. [Kết quả, số ID và hash theo fold](../paper_repro/evidence/table4-v20/r4-tdrc-candidate-axes.json) · [Mã kiểm](../paper_repro/check_r4_tdrc_candidate_axes.py)

### Bảng 4 v2.0 · So trực tiếp R4 và TDRC trên cùng ID

**Giữ các mô hình đã lưu.** Dùng R4 đầy đủ seed 1234 và TDRC đã chạy trên datav2.zip với quy ước độ tương đồng bệnh thiếu bằng 0. Lấy giao giữa fold test của hai mô hình theo ID bộ ba, chỉ giữ dương được cả hai nguồn ghi nhận. Có 1.550 dương phân bố trong 25 giao fold, từ 49 đến 89 dương mỗi giao. Không ghép điểm của các checkpoint khác nhau vào cùng một đường ROC. Trong mỗi giao fold và mỗi lượt rút, tính AUC của từng mô hình trên đúng cùng ID dương và âm, hòa tính ½. Sau đó lấy trung bình đều mười lượt âm và cho mỗi dương trọng số bằng nhau. Các lượt âm TDRC sau ghép tên có 317–328 ID, tổng cộng 3.195 ID âm phân biệt. Mã TDRC lặp lại danh sách âm cùng seed giữa các fold. Một bộ ba chưa ghi nhận trong tensor TDRC có thể tham gia hạng tử tái tạo bằng 0. “Ngoài fit” ở đây xác nhận bộ ba dương được giữ lại để test ở cả hai bên.

| AUC ghép theo ID, hai phân hoạch huấn luyện ban đầu | R4 | TDRC | R4 trừ TDRC |
|---|---:|---:|---:|
| Toàn bộ âm có ID và nhãn phù hợp | 0,83014 | 0,81871 | +0,01143 |
| Loại ở cả hai bên các cặp đã dùng làm âm cho loss tồn tại của R4 | 0,82978 | 0,81830 | +0,01148 |

Theo lượt âm × fold R4 (khử lặp năm fold TDRC), loại 991/16.090 lượt ID ở hàng thứ hai. Hiệu dương ở 16/25 giao fold. Đây là so sánh mô tả, các giao fold và các lượt âm có dùng chung dữ liệu. Các mô hình ở phép so này vẫn dùng hai bộ dữ liệu và hai phân hoạch fit riêng. [Kết quả ghép từng giao fold và lượt âm](../paper_repro/evidence/table4-v20/r4-tdrc-paired-auc.json) · [Mã chấm](../paper_repro/check_r4_tdrc_paired_auc.py)

**Khớp cả bộ ba huấn luyện.** Chạy thêm năm lượt TDRC với siêu tham số B7 đã cố định, trên cùng tensor nhãn v2.0 (495 × 383 × 4) và đúng 1.209–1.210 bộ ba dương dùng để fit R4 từng fold. Tách đủ 134 dương validation và 335–336 dương test, tính lại tương đồng miRNA cho TDRC từ liên kết fit. Ma trận bệnh sim_d2 dùng theo baseline B7. Giữ nguyên checkpoint R4. Mỗi mô hình chọn ngưỡng F1 trên cùng các ID validation. TDRC hội tụ trong 140–151 vòng. So sánh áp cùng cách chia nhãn dương và chấm điểm, mỗi mô hình vẫn có hàm huấn luyện và cách dùng đặc trưng riêng.

| Điều kiện chấm | Chỉ số | R4 | TDRC | R4 trừ TDRC |
|---|---|---:|---:|---:|
| 1.679 dương, mười mẫu âm 1:1 của R4 mỗi fold | AUPR | 0,92053 | 0,89759 | +0,02294 |
| Như trên | AUC | 0,92475 | 0,86184 | +0,06291 |
| Như trên, ngưỡng validation | F1 | 0,84823 | 0,81907 | +0,02916 |
| 1.550 dương chung, toàn bộ ID đủ điều kiện trên trục release | AUC | 0,92670 | 0,86319 | +0,06350 |
| Cùng dương, chỉ lấy âm trên phần trục chung | AUC | 0,82976 | 0,83027 | −0,00052 |
| Cùng dương, phần trục chung, cả hai đầu của âm đều từng xuất hiện trong dương fit | AUC | 0,79481 | 0,81712 | −0,02231 |

Ba hàng cuối đều loại cặp âm đã dùng cho loss tồn tại R4 và loại bộ ba đã ghi nhận theo nguồn có ID ghép được. Các hàng này dùng cùng 1.550 dương, cùng điểm và cùng cách lấy trung bình đều năm fold. Khi thu hẹp trục, hiệu AUC chuyển từ dương ở cả năm fold sang dương ở hai và âm ở ba fold. Ở hàng cuối R4 thấp hơn trong bốn trên năm fold. Trên 50 lượt test 1:1 đã lưu, kiểm điểm R4 với bản cũ, chấm lại ba chỉ số TDRC từ điểm lưu và kiểm ngưỡng F1 đạt cực đại trên validation của từng fold. Khi ghép theo ID ở phép so thứ nhất, trọng số theo dương và mẫu âm khác với phép so thứ hai, nên hai bảng không tạo thành ước lượng riêng cho tác động của việc đổi dữ liệu fit.

**Kết luận.** R4 cho AUC cao hơn TDRC trên tập ứng viên rộng trong cấu hình v2.0 đã thử. Ngay cả khi đồng nhất các dương huấn luyện, hiệu AUC hầu như biến mất trên phần trục chung. Hàng DHGCMDA và hàng TDRC trong Bảng 4 cho hiệu AUC v2.0 +0,0696 (0,9669 trừ 0,8973). Độ gần của hiệu trên tập rộng chưa xác định được giao thức của paper. Giữ kết luận tái hiện một phần. Bước có thể kiểm tiếp là đối chiếu cùng giả thuyết về phạm vi ứng viên trên v3.2, bắt đầu từ độ phủ của ánh xạ ID và năm loại giữa các nguồn v3.2. [Bảng 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4) · [Số liệu cùng phân hoạch](../paper_repro/evidence/table4-v20/tdrc-r4-fit.json) · [Điểm validation và test của TDRC](../paper_repro/evidence/table4-v20/tdrc-r4-fit-scores.npz) · [Mã chạy cùng fold](../paper_repro/check_tdrc_on_r4_fit.py)

### Bảng 4 v3.2 · Ảnh hưởng của phạm vi ứng viên khi hai mô hình dùng cùng fold

**Đối chiếu nhãn.** Ghép được 410/411 miRNA và 228/271 bệnh của đầu vào R4 với từ điển TDRC (713 miRNA, 447 bệnh). Giữ ghép tên duy nhất, chuẩn hóa chữ hoa, chữ thường và dấu câu theo mã đối chiếu. Đọc năm ma trận trực tiếp từ HMDD3.2_processed.rar và kiểm từng dòng với bản Git 18d165e. Theo thứ tự genetics, epigenetics, circulation, target, tissue của R4, hai nguồn khớp từng nhãn trên phần giao, gồm 1.098, 397, 2.257, 3.847 và 3.486 bộ ba dương. Tổng 11.085/11.748 dương R4. Trong 119 hoán vị khác của năm loại, phương án gần nhất chỉ khớp 9.740 dương. Còn 663 dương R4 và 5.256 dương TDRC ngoài phần ghép tên. Kết quả này xác nhận thứ tự kênh và giới hạn của phép ghép hiện tại. [Số liệu ánh xạ và AUC từng fold](../paper_repro/evidence/table4-v32/r4-tdrc-candidate-axes.json)

**So sánh cùng phân hoạch.** Giữ năm checkpoint R4 seed 1234. Fit TDRC với tham số cố định của baseline B7 v3.2, trên đúng 8.458–8.459 dương huấn luyện của R4 mỗi fold. Dành riêng 940 dương validation và 2.349–2.350 dương test. TDRC hội tụ sau 132–134 vòng. Tính lại tương đồng miRNA bằng nhãn fit, đối chiếu trên mẫu với hàm gốc của TDRC. Hàm gốc đặt đường chéo tương đồng bệnh bằng 1 khi tính tương đồng miRNA. TDRC nhận ma trận bệnh sim_d2 ban đầu khi fit. Cả hai mô hình dùng cùng ID lúc chấm và ngưỡng F1 riêng chọn trên validation. Các hàm huấn luyện và đặc trưng vẫn theo từng mô hình.

| Cách chọn ID để chấm | Chỉ số | R4 | TDRC | R4 trừ TDRC |
|---|---|---:|---:|---:|
| 11.748 dương, mười lượt âm 1:1 đã lưu mỗi fold | AUPR | 0,87412 | 0,89996 | −0,02584 |
| Như trên | AUC | 0,88167 | 0,88813 | −0,00646 |
| Như trên, ngưỡng validation | F1 | 0,80665 | 0,81982 | −0,01317 |
| 11.085 dương chung, âm trên toàn bộ trục R4 | AUC | 0,85920 | 0,87244 | −0,01324 |
| Cùng dương, âm giới hạn ở miRNA và bệnh ghép được | AUC | 0,84657 | 0,86356 | −0,01699 |
| Cùng dương, thêm điều kiện hai đầu của âm đều từng xuất hiện trong dương fit | AUC | 0,84588 | 0,86305 | −0,01717 |

Ba hàng cuối chấm toàn bộ bộ ba chưa ghi nhận đủ điều kiện, loại ở cả hai mô hình các cặp đã dùng làm âm cho loss tồn tại R4. Mỗi hàng lấy trung bình đều năm fold. Chuyển từ toàn bộ trục R4 sang phần trục chung làm hiệu AUC giảm 0,00375 ở v3.2, nhỏ hơn mức giảm 0,06402 ở v2.0. R4 thấp hơn TDRC ở cả năm fold v3.2 trong cả ba hàng này. Chấm lại 50 lượt từ điểm TDRC đã lưu và kiểm lại ngưỡng trên validation bằng đường precision–recall. Kết quả chấm R4 khớp số đã lưu ở cả 50 lượt. [Kết quả theo fold](../paper_repro/evidence/table4-v32/tdrc-r4-fit.json) · [Điểm TDRC theo ID](../paper_repro/evidence/table4-v32/tdrc-r4-fit-scores.npz)

**Phân rã hiệu AUC.** Với cùng 50 lượt cân bằng, mỗi cặp so sánh gồm một bộ ba dương và một bộ ba âm. Chia thành 25 nhóm theo loại của hai bộ ba, giữ nguyên trọng số thực tế. Các so sánh cùng loại đóng góp +0,00125 cho R4, các so sánh khác loại đóng góp −0,00772. Tổng trước làm tròn khôi phục hiệu AUC −0,00646. Khi cộng theo loại của bộ ba dương, target và tissue đóng góp lần lượt −0,00604 và −0,00794, ba loại còn lại đều đóng góp dương. Đây là đóng góp có trọng số vào AUC chung. [Ma trận từng fold](../paper_repro/evidence/table4-v32/matched-auc-by-type.json)

**Kết luận và bước kế tiếp.** Trong Bảng 4 v3.2, hiệu AUC DHGCMDA trừ TDRC là +0,0219. Trong phép tái lập độc lập này, cả tập rộng và tập hẹp đều cho hiệu ngược dấu. Riêng cách giới hạn trục đã kiểm chưa giải thích được thứ hạng công bố. Giao thức gốc vẫn thiếu ID fold, tập âm và điểm theo bộ ba. Hướng kiểm tiếp là cố định 50 lượt và phân rã hai phần đóng góp của target và tissue theo việc cặp miRNA–bệnh đã có loại liên kết khác trong fit hay chưa. Điều này phân biệt tín hiệu nhận diện cặp đã biết với khả năng xếp hạng đúng loại trên cặp mới, trước khi cân nhắc một lượt huấn luyện khác. [Bảng 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

Lệnh chạy theo thứ tự là `python paper_repro/check_r4_tdrc_v32_axes.py`, `python paper_repro/check_r4_tdrc_v32_axes.py --matched-fit` và `python paper_repro/check_v32_matched_auc_types.py`.

### Bảng 4 v3.2 · Phần hụt ở target và tissue thuộc về những cặp nào?

Dùng lại 50 lượt âm 1:1 và năm fold của phép so R4–TDRC ở trên. Một cặp được gọi là **đã gặp** khi cùng miRNA và bệnh có ít nhất một bộ ba dương trong tập fit của fold. Loại của bộ ba đang chấm đã được giữ ngoài fit. **Cặp mới** có thể gồm miRNA và bệnh đều đã xuất hiện riêng lẻ. Chỉ dùng nhãn fit để xác định hai nhóm.

| Loại dương | Trạng thái cặp dương | Số bộ ba test | AUC R4 | AUC TDRC | Đóng góp vào hiệu AUC chung |
|---|---|---:|---:|---:|---:|
| target | Mới | 2.626 | 0,84939 | 0,87032 | −0,00468 |
| target | Đã gặp | 1.371 | 0,96361 | 0,97524 | −0,00136 |
| tissue | Mới | 2.678 | 0,82656 | 0,85567 | −0,00663 |
| tissue | Đã gặp | 1.222 | 0,96366 | 0,97623 | −0,00131 |

Cột AUC là tỷ lệ thắng có điều kiện cho nhóm dương so với cùng các lượt âm. Cột cuối giữ trọng số số phép so trong mỗi lượt, rồi lấy trung bình đều mười lượt và năm fold. Với hai loại cộng lại, cặp dương mới chiếm 80,94% phần hụt của hai loại. R4 thấp hơn trong cả năm fold trên cặp mới của từng loại. Khi phân nhóm theo phía âm trên **cả năm loại**, 5.064/117.480 lượt bộ ba âm có cặp đã gặp trong fit (4,31%). Các lượt này đóng góp −0,00458 vào hiệu −0,00646, tương ứng 70,92% phần hụt ròng. Hai tỷ lệ 80,94% và 70,92% dùng hai mẫu số khác nhau. Mã kiểm khôi phục AUC của cả hai mô hình bằng ROC theo từng fold và khôi phục phần đóng góp của từng loại đã lưu. [Phân rã theo fold và trạng thái hai cặp](../paper_repro/evidence/table4-v32/matched-auc-fit-pairs.json) · [Mã phân rã](../paper_repro/check_v32_auc_fit_pairs.py)

**Kiểm tra khả năng phân biệt loại trên cùng cặp.** Với mỗi bộ ba dương test, giữ nguyên miRNA và bệnh, đối chiếu điểm của loại dương với từng loại chưa ghi nhận trên cặp đó trong toàn bộ tensor v3.2. Thắng tính 1, hòa tính ½. Lấy trung bình trên các loại đối chiếu của mỗi dương, rồi trung bình trên dương trong nhóm và trên năm fold. Có 11.628 dương đủ điều kiện và 38.658 phép so. Bỏ 120 bộ ba dương thuộc các cặp đã được ghi nhận cả năm loại. Tính lại TDRC bằng đúng cấu hình và fold đã khóa để lấy đủ năm kênh trên mỗi cặp test. Toàn bộ điểm validation, dương test và 50 lượt âm test khớp chính xác với mảng điểm đã lưu. Dùng thêm đối chứng xếp loại theo số bộ ba dương từng loại trong fit, mọi cặp của một fold nhận cùng thứ tự.

| Bộ ba dương đủ điều kiện | Số dương | Tỷ lệ thắng R4 | Tỷ lệ thắng TDRC | Xếp theo tần suất loại trong fit |
|---|---:|---:|---:|---:|
| Tất cả | 11.628 | 0,53838 | 0,77076 | 0,76866 |
| Cặp mới | 7.534 | 0,58900 | 0,74912 | 0,74292 |
| Cặp đã gặp | 4.094 | 0,44534 | 0,81047 | 0,81619 |
| target, cặp mới | 2.626 | 0,50955 | 0,83757 | 1,00000 |
| target, cặp đã gặp | 1.347 | 0,46428 | 0,94162 | 1,00000 |
| tissue, cặp mới | 2.678 | 0,61959 | 0,80271 | 0,76507 |
| tissue, cặp đã gặp | 1.198 | 0,40522 | 0,92626 | 0,92507 |

Ở phép chấm trên cùng cặp, khoảng cách R4–TDRC lớn hơn trên cặp đã gặp (−0,36512) so với cặp mới (−0,16012). Đối chứng tần suất xếp target đầu và epigenetics cuối ở cả năm fold, nên đạt 1 cho target và 0 cho epigenetics. TDRC cao hơn đối chứng 0,00210 trên trung bình chung và cao hơn ở một trong năm fold. Do đó tỷ lệ thắng tổng hợp 0,77076 của TDRC tự nó chưa cho biết ưu thế riêng từ thông tin miRNA–bệnh. Các số này mô tả năm fold của phép tái lập độc lập. Bộ ba chưa ghi nhận vẫn có thể mang liên kết sinh học. Phép so cùng cặp là phép chẩn đoán ngoài Bảng 4. [Điểm theo nhóm và fold](../paper_repro/evidence/table4-v32/matched-within-pair.json) · [Năm kênh điểm TDRC trên cặp test](../paper_repro/evidence/table4-v32/tdrc-r4-fit-test-channels.npz) · [Mã chấm](../paper_repro/check_v32_matched_within_pair.py)

**Quyết định.** Giữ kết luận tái hiện một phần. Trước khi chạy thêm mô hình, dùng năm kênh đã lưu để đếm các lần mỗi mô hình đảo thứ tự so với đối chứng tần suất trên từng cặp loại. So sánh số lần đảo đúng và đảo sai khi giữ cùng hai loại đối chiếu sẽ cho biết liệu hiệu chung gần 0 của TDRC che đi các thay đổi xếp hạng bù trừ nhau. Đồng thời có thể định vị loại nào thường vượt lên trên target hoặc tissue trong dự đoán R4. Dùng nhãn test chỉ để chấm các thứ tự cố định.

### Bảng 4 v3.2 · Đối chiếu các lần đảo thứ tự loại với đối chứng tần suất

Giữ cố định mô hình, năm fold và 38.658 phép so của mục trước. Mỗi phép so chọn loại có ghi nhận và một loại chưa ghi nhận trên cùng cặp miRNA–bệnh. Đối chứng xếp theo số bộ ba dương của từng loại trong tập fit của fold. Thứ tự này, R4 và TDRC đều không có điểm hòa trên các phép so. Tổng điểm vẫn lấy trung bình lần lượt theo loại đối chiếu của mỗi bộ ba, theo bộ ba và theo fold. Do đó chênh lệch giữa hai **số lần** đảo thứ tự chia cho 38.658 có thể khác chênh lệch có trọng số trong bảng.

| Mô hình | Đảo từ sai sang đúng | Đảo từ đúng sang sai | Điểm tăng có trọng số | Điểm mất có trọng số | Hiệu so với tần suất |
|---|---:|---:|---:|---:|---:|
| R4 | 5.821 | 13.344 | +0,14401 | −0,37430 | −0,23029 |
| TDRC | 3.376 | 3.200 | +0,07777 | −0,07568 | +0,00209 |

TDRC cho hiệu dương rõ nhất với hai cặp loại target/tissue (+0,00735 vào điểm chung) và circulation/tissue (+0,00715). Với genetics/target, hiệu là −0,00412. Các thay đổi ngược chiều giải thích vì sao điểm TDRC rất gần đối chứng khi lấy trung bình. Hiệu +0,00209 được tính từ các điểm chưa làm tròn, thay cho ước lượng +0,00210 từ hai số hiển thị ở mục trước.

| Loại dương của bộ ba test | Loại đối chiếu có số lần R4 xếp cao hơn nhiều nhất | Loại đối chiếu có tỷ lệ R4 xếp cao hơn lớn nhất |
|---|---|---|
| target | epigenetics, 1.838/3.796 (48,42%) | tissue, 1.586/2.830 (56,04%) |
| tissue | circulation, 1.698/3.289 (51,63%) | circulation, 1.698/3.289 (51,63%) |

Cũng đã tính tỷ lệ thắng riêng cho hai chiều của mỗi cặp loại, rồi cho hai chiều trọng số bằng nhau trong từng fold. Khi đó mọi quy tắc xếp hai loại theo thứ tự cố định đều đạt 0,5. Với circulation/tissue, TDRC đạt 0,66472 và R4 đạt 0,56176. Với target/tissue, hai số là 0,57030 và 0,56057. TDRC vượt 0,5 trên cả năm fold ở cả hai cặp loại này. Tính trung bình đều cả mười cặp loại cho R4 0,55216 và TDRC 0,55862. Kết quả cho thấy thứ tự dự đoán có phân biệt hai chiều trên một số cặp loại, nhưng phép đo này có trọng số khác với Bảng 4 và chưa xác định cơ chế mô hình. Đã khôi phục số phép so và điểm số của cả 18 nhóm trong từng fold từ các kết quả mới. [Số liệu từng cặp loại, trạng thái và fold](../paper_repro/evidence/table4-v32/matched-type-order-cells.csv) · [Tổng hợp và kiểm tra hai chiều](../paper_repro/evidence/table4-v32/matched-type-order.json) · [Mã chấm](../paper_repro/check_v32_type_reversals.py)

### Bảng 4 v3.2 · Đối chiếu trực tiếp hàng TDRC với mã CV bộ ba công khai

Trên tensor 411 miRNA × 271 bệnh × 5 loại (11.748 bộ ba dương), chạy hai phân hoạch TDRC, mỗi phân hoạch gồm năm fold. Mỗi lần fit dùng toàn bộ dương ngoài fold test và dựng lại tương đồng miRNA từ fit. Giữ sim_d2, thứ tự kênh, tham số cố định của B7 và mô hình TDRC. Đối chiếu lần lượt bộ chấm, cách rút âm và phân hoạch. F1 của các hàng chạy dưới đây dùng ngưỡng cho F1 cao nhất trong các ngưỡng xét trên từng lượt test. Các hàng này khác với phép so ngưỡng validation và dương fit khớp R4 ở mục trước.

| Fold và mô hình đã fit | Mẫu âm | Bộ chấm | AUPR | AUC | F1 |
|---|---|---|---:|---:|---:|
| B7, seed 1234 | B7 | B7 | 0,90537 | 0,89574 | 0,83001 |
| Giữ fold và điểm B7 | B7 | TDRC | 0,90507 | 0,89574 | 0,82984 |
| Giữ fold và điểm B7 | TDRC | TDRC | 0,90432 | 0,89525 | 0,82982 |
| CV_triplet của TDRC, seed 0 | TDRC | TDRC | 0,90323 | 0,89347 | 0,82776 |
| Hàng TDRC công bố trong Bảng 4 DHGCMDA | | | 0,90590 | 0,89620 | 0,83090 |

Mỗi hàng thực nghiệm lấy trung bình 50 lượt âm 1:1. Chạy lại B7 khớp lưu trữ cũ với sai số lớn nhất dưới 0,00000066 trên từng chỉ số và fold. So với bài, sai số lớn nhất trong ba chỉ số là 0,00089 với B7 và 0,00314 với CV_triplet của TDRC trên cùng dữ liệu. Cách chia fold công khai dùng 2.349 dương test cho bốn fold đầu và 2.352 dương cho fold cuối. Đã chạy lại vòng CV_triplet gốc, kiểm toàn bộ mặt nạ fit trước khi cấp tensor điểm mỗi fold và thu lại đúng ba số làm tròn. Kiểm độc lập 150 lượt của ba tổ hợp fold/mẫu âm từ ID và điểm đã lưu bằng đếm thứ hạng ở 999 ngưỡng của bộ chấm TDRC. [Kết quả theo fold](../paper_repro/evidence/table4-v32/tdrc-triplet-v32.json) · [ID và điểm từng lượt](../paper_repro/evidence/table4-v32/tdrc-triplet-v32-scores.npz) · [Bảng 4 công bố](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

**Gói dữ liệu phân phối cùng TDRC.** Chạy cùng vòng CV_triplet seed 0 trên đủ 713 miRNA × 447 bệnh trong HMDD3.2_processed.rar. Đọc đúng trật tự target, circu, epic, genetic, tissue của hàm nạp TDRC. Số bộ ba dương từng loại lần lượt là 5.844, 3.310, 519, 1.581 và 5.087, tổng 16.341. Ma trận bệnh Dis_sim.csv có đủ giá trị hữu hạn, bỏ đường chéo như hàm nạp gốc. Tính tương đồng miRNA từ fit bằng công thức đã đối chiếu với hàm gốc trên một mẫu mỗi fold. Giữ tham số mặc định trong experiments.py và dùng bộ giải TDRC với lớp tương thích TensorLy của dự án. Năm fold hội tụ trong 140–144 vòng, cho AUPR **0,92461**, AUC **0,91090** và F1 **0,85490**. Kiểm độc lập cả 50 lượt từ ID và điểm. Ba số cao hơn hàng TDRC trong Bảng 4 DHGCMDA lần lượt 0,01871, 0,01470 và 0,02400. So với lượt 411 × 271 dùng cùng mã CV, lần đổi gói này đổi cả quần thể, thứ tự ID và ma trận bệnh. Chênh lệch giữa hai gói chưa đo riêng tác động của từng yếu tố. [Kết quả trên gói TDRC](../paper_repro/evidence/table4-v32/tdrc-distributed-v32.json) · [ID và điểm](../paper_repro/evidence/table4-v32/tdrc-distributed-v32-scores.npz) · [Mã chạy](../paper_repro/check_tdrc_distributed_v32.py)

**Đối chiếu trực tiếp với R4.** Năm danh sách dương test của B7 trùng R4 cả ID lẫn thứ tự. Chấm cùng 50 lượt âm của TDRC trên tensor 411 × 271 bằng bộ chấm TDRC. R4 đạt AUPR/AUC/F1 **0,87284/0,88180/0,81255**, B7–TDRC đạt **0,90432/0,89525/0,82982**. Hiệu AUC R4 trừ TDRC là −0,01345, âm ở cả năm fold. Trong 117.480 lượt bộ ba âm, 72.833 lượt thuộc cặp đã dùng làm âm cho loss tồn tại của R4. Loại cùng các lượt đó cho cả hai mô hình, giữ tất cả dương, tính AUC chính xác theo thứ hạng: R4 **0,85350**, TDRC **0,87547**, hiệu **−0,02196**, âm ở cả năm fold. Trước lọc, AUC chính xác lần lượt là 0,88180 và 0,89525. Số âm sau lọc ít hơn số dương nên chỉ so AUC ở bước này. TDRC B7 dùng tất cả dương ngoài test khi fit, R4 còn giữ riêng dương validation. Phép so cùng fit ở mục trước đã kiểm một bộ mẫu âm khác. [Điểm và số lượt bị loại theo fold](../paper_repro/evidence/table4-v32/matched-native-draws.json) · [Mã chấm](../paper_repro/check_v32_matched_native_draws.py)

**Quyết định.** Đã xác nhận lại mốc số cho riêng hàng TDRC v3.2. Với dữ liệu 11.748 bộ ba, có hơn một cấu hình cho cả ba chỉ số gần bài báo. Độ gần này chưa xác định được dữ liệu và giao thức tác giả dùng. Trong phép so cùng ID vừa chạy, việc đưa bộ chấm và mẫu âm TDRC vào vẫn cho thứ hạng R4–TDRC ngược với Bảng 4. Ưu tiên tiếp theo trở về phía DHGCMDA: đối chiếu trên một fold cách tạo nhãn loại, trọng số từng loại và cách ghép điểm tồn tại với điểm loại giữa mã release và R4. Ghi rõ phần nào có thể kiểm trực tiếp ở năm loại trước khi cân nhắc chạy lại năm fold. [Bảng 4 DHGCMDA](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

### Bảng 4 v3.2 · Lần theo nhãn, trọng số và điểm từ release đến R4 trên fold 0

**Phạm vi.** Cố định phân hoạch R4 seed 1234, 8.458 dương fit, 940 dương validation và 2.350 dương test. Dùng đúng đầu vào và mã R4 có hash trong hồ sơ fold. Với Python của workspace và cấu hình luồng mặc định của môi trường, chạy lại đến epoch 30 do validation của R4 chọn, khớp từng phần tử trong toàn bộ tensor điểm đã lưu. Hai lần chạy đặt OPENBLAS_NUM_THREADS và MKL_NUM_THREADS bằng 1 sai tối đa 0,00702 trên lượt test đầu tiên và đã bị loại khỏi phân tích. Chưa phân lập được thư viện nào gây sai khác đó. R4 vẫn tự đặt số luồng PyTorch bằng 1 theo cấu hình fold.

**Sai khác đầu tiên trong ba bước được kiểm là biểu diễn nhãn.** R4 ghi mỗi bộ ba vào một ô của tensor đa nhãn. Khi cấp cùng các bộ ba fit cho hàm đọc CSV nguyên bản tại 06f9ba3, mỗi dòng ghi đè giá trị của cặp trước đó. Ghép đúng tên năm kênh, lấy mã 5 cho tissue theo bản chuyển v3.2 của dự án và chỉ lấy vùng 411 × 271 trong ma trận 495 × 383 của hàm gốc. Có 6.731 cặp fit, trong đó 1.297 cặp có nhiều loại. Nếu sắp theo mã của bản chuyển trước khi đọc, hàm nạp giữ 6.731 nhãn và bỏ 1.727/8.458 nhãn (20,42%). Ví dụ tại ID (0, 0) tính từ 0, tập fit có circulation, epigenetics, target và genetics. Cách sắp này chỉ giữ genetics. Đảo thứ tự dòng làm cả 1.297 cặp đa loại đổi nhãn. Nếu dùng nguyên thứ tự các hàng trong mảng train của fold, 709 cặp đổi nhãn so với cách sắp theo mã. Đây là phép thử hàm đọc trên cùng phân hoạch, còn release chia theo cặp và chưa cung cấp fold bộ ba v3.2 của tác giả.

| Loại theo thứ tự của bản chuyển | Số nhãn fit R4 | Số còn lại sau ghi đè theo mã tăng | Trọng số R4 | Trọng số bản chuyển năm loại |
|---|---:|---:|---:|---:|
| circulation | 1.616 | 1.053 | 0,52966 | 0,41722 |
| epigenetics | 298 | 139 | 2,85338 | 3,50852 |
| target | 2.901 | 2.108 | 0,29694 | 0,21069 |
| genetics | 842 | 630 | 1,01262 | 0,72150 |
| tissue | 2.801 | 2.801 | 0,30739 | 0,14207 |

**Hàm mất mát.** Ba cấu hình có nguồn số đếm khác nhau. Release dùng cố định bốn số 367/157/293/681. Bản chuyển năm loại dùng 1.311/155/2.613/756/3.900 từ ma trận scalar toàn tập. R4 dùng số bộ ba từng loại trong fit của riêng fold. Khi cấp nhãn scalar 5 với bốn cột loại, hàm loss gốc đưa cả 2.801 nhãn tissue còn lại về chỉ số lớp 0, cùng đích với circulation. Khi cấp đủ năm cột loại, PyTorch báo kích thước vector trọng số chỉ bằng bốn. Bản chuyển năm loại có xử lý riêng cho tissue. Do đó kết quả fixture trước đây cho nhãn 5 phải đọc theo phiên bản mã đã chạy.

Trên đúng các xác suất đầu tiên của R4 trước khi cập nhật, tính gradient theo logits sau chia nhiệt độ. Chỉ gộp nhãn, giữ trọng số R4 và công thức loss R4 cho cosine 0,76852 với gradient gốc và tỷ lệ chuẩn 0,80751. Dùng toàn bộ hạng tử loss loại của bản chuyển (nhãn scalar, trọng số cố định, smoothing 0,1 và cross entropy nhận xác suất softmax) cho cosine 0,72940 và tỷ lệ chuẩn 0,44273. So sánh này cô lập hạng tử loại ở cùng một điểm đầu vào, chưa tính hệ số ngoài của loss tổng, đồ thị hay bộ tối ưu.

**Điểm đầu ra.** Trên mười lượt âm gốc TDRC với cùng 2.350 dương test, AUC ở epoch 30 của R4 là 0,87184 với điểm tồn tại, 0,55196 với điểm loại và 0,87581 với tích hai điểm. Khi giữ cùng cặp miRNA–bệnh, nhân mọi điểm loại của cặp với điểm tồn tại không làm đổi thứ tự ở cả 7.832 phép so. Đưa các kênh R4 vào hàm đánh giá nhị phân nguyên bản của release trên lượt âm đầu, đảo năm cột loại giữ nguyên cả vector chỉ số nhị phân; đảo riêng điểm tồn tại thành 1 trừ điểm đó làm AUC đổi từ 0,86919 xuống 0,13081. Đây là phép dò đầu vào của evaluator với nhãn bộ ba quy ước. Nó chưa chỉ ra tác giả đã dùng phép ghép điểm nào cho Bảng 4. [Số liệu, hash và gradient](../paper_repro/evidence/table4-v32/release-r4-fold0-contract.json) · [Mã kiểm](../paper_repro/check_v32_release_r4_contract.py)

**Đối chứng trực tiếp trên dữ liệu đi kèm release.** File CSV v2.0 ở chính commit 06f9ba3 có 1.679 dòng với số đếm 443/199/356/681. Chạy hàm nạp gốc trên file này rồi đếm 1.498 cặp còn lại cho 367/157/293/681, trùng từng số với hằng số trong loss và khôi phục cả bốn trọng số. Như vậy có thể giải thích chính xác nguồn số đếm trên v2.0. Việc suy ra cùng quy tắc trên v3.2 vẫn là giả thuyết.

### Bảng 4 v3.2 · Pilot cùng fold để đo tác động của ghi đè nhãn và cách tính trọng số

Huấn luyện sáu điều kiện trên fold 0, giữ cùng đầu vào đồ thị, tập âm, seed, số bước và cách chấm. Đầu ra của lần forward đầu tiên trùng hash ở tất cả các nhánh. Chấm mô hình ngay sau epoch 30 (epoch validation của R4 gốc), kể cả khi một nhánh có epoch validation tốt nhất khác. Nhánh đa nhãn khớp từng phần tử với tensor đã lưu. Chỉ thay nhãn trong hạng tử loss loại. Hai hàng cuối còn thay số đếm để tính trọng số theo đúng nhãn fit còn giữ. Các hàng vẫn dùng hàm loss R4. Thứ tự của CSV cục bộ được lấy tại commit 18d165e sau khi lọc đúng các bộ ba fit; nó làm 213 cặp đổi nhãn so với sắp theo mã của bản chuyển. Mọi lượt test đều chấm bằng nhãn đa loại ban đầu.

| Nhãn trong loss loại | Cơ sở tính trọng số | AUPR validation | AUC test trên 10 lượt TDRC | AUC chính xác sau loại cặp âm fit | Tỷ lệ thắng loại trong cùng cặp | Số cặp test xếp tissue đầu / 2.218 |
|---|---|---:|---:|---:|---:|---:|
| Đủ loại của cặp | Đủ bộ ba fit | 0,88856 | 0,87581 | 0,84713 | 0,55624 | 148 |
| Một loại, giữ mã lớn nhất | Đủ bộ ba fit | 0,89623 | 0,88579 | 0,86220 | 0,70751 | 2.218 |
| Một loại, giữ mã nhỏ nhất | Đủ bộ ba fit | 0,88465 | 0,87450 | 0,84630 | 0,56540 | 0 |
| Một loại, dòng cuối CSV cục bộ | Đủ bộ ba fit | 0,90443 | 0,89292 | 0,87110 | 0,75340 | 2.215 |
| Một loại, giữ mã lớn nhất | Nhãn scalar còn giữ trong fit | 0,88956 | 0,87506 | 0,84695 | 0,60159 | 193 |
| Một loại, dòng cuối CSV cục bộ | Nhãn scalar còn giữ trong fit | 0,88965 | 0,87437 | 0,84649 | 0,58924 | 93 |

**Vì sao hàng đạt 0,89292 chưa đủ để chọn giao thức.** Quy tắc dòng cuối CSV với trọng số đa nhãn cho tissue đứng đầu trên 2.215 cặp dương test phân biệt. Giữ điểm tồn tại của chính nhánh này rồi thay năm xác suất loại bằng cùng một vector cho mọi cặp. Vector được tính từ trọng số nhân số nhãn từng loại còn lại trong fit, sau đó chuẩn hóa tổng bằng 1. AUC chính xác vẫn đạt 0,89248 so với 0,89292 khi dùng đầu loại đã học. Trên cùng cặp, tỷ lệ thắng của vector hằng là 0,75999 so với 0,75340 của đầu loại đã học. Khi tính lại trọng số trên nhãn scalar của đúng thứ tự CSV đó, hiệu AUC so với đa nhãn đổi từ +0,01711 thành −0,00144. Đối chứng TDRC B7 ở fold này đạt 0,89544 trên cùng ID, với dương huấn luyện bao gồm cả phần R4 dành cho validation. Các số này đo hiệu ứng trên một fold ở epoch đã cố định, chưa ước lượng trung bình năm fold.

**Quyết định.** Giữ trạng thái tái hiện một phần. Ghi nhận quy tắc ghi đè và nguồn số đếm lớp là hai chi tiết phải xác định cùng nhau. Chưa có căn cứ mở rộng nhánh giữ trọng số đa nhãn lên năm fold chỉ vì AUC cao. Phép kiểm tiếp theo có nguồn gốc rõ hơn nằm ở v2.0: dùng CSV bốn loại nguyên bản, giữ thứ tự dòng và bốn trọng số đã xác minh, đối chiếu loss release với loss R4 trên cùng split bộ ba và cùng cách chấm. Khi đó không phải tự quy ước loại thứ năm hay thứ tự của tác giả. [Kết quả và đối chứng đầu loại hằng](../paper_repro/evidence/table4-v32/scalar-target-fold0.json) · [Điểm theo ID](../paper_repro/evidence/table4-v32/scalar-target-fold0-scores.npz) · [Mã pilot](../paper_repro/check_v32_scalar_target_pilot.py)

Chạy `python paper_repro/check_v32_release_r4_contract.py` và `python paper_repro/check_v32_scalar_target_pilot.py` bằng Python trong .venv với cấu hình luồng mặc định của workspace. Thêm `--score-saved` vào lệnh thứ hai để kiểm AUC chính xác và tỷ lệ thắng từ điểm lưu. Đã đối chiếu thêm AUPR, AUC và F1 của 60 lượt bằng cách đếm độc lập tại 999 ngưỡng của bộ chấm TDRC.

### Bảng 4 v2.0 · So sánh hai hàm mất mát trên cùng fold bộ ba và đúng CSV phát hành

**Câu hỏi.** Khi giữ nguyên mô hình R4 và cách chấm Bảng 4, thay phần loss giám sát liên kết bằng hàm của release có đưa R4 tới gần kết quả công bố trên HMDD v2.0 hay không? Phương trình 33 của bài báo đặt một chỉ báo nhị phân riêng cho mỗi loại liên kết của một cặp. Hàm đọc CSV và loss trong mã gốc 06f9ba3 dùng một nhãn scalar cho mỗi cặp. Cả hai cách được chạy trên cùng đầu vào bốn loại có thứ tự đã xác minh. [Phương trình 32–34 và giao thức đánh giá](https://link.springer.com/article/10.1186/s12859-026-06436-w) · [Mã giám sát phát hành](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/main_experiments_hetero1.py)

**Thiết kế.** Fold 0, seed 1234, có 1.209 bộ ba fit, 134 bộ ba validation và 336 bộ ba test. Với thứ tự circulation/epigenetics/target/genetics, số nhãn fit là 317/137/266/489. Lọc các dòng CSV theo bộ ba fit trước rồi chạy bộ nạp scalar gốc cho 274/115/230/489 nhãn. 1.108 cặp fit có 94 cặp đa loại, nên mất tổng cộng 101 nhãn. Với 33 cặp fit, gộp toàn bộ CSV trước khi chia sẽ chọn nhãn khác do dòng giữ lại thuộc phần ngoài fit. Các nhánh dùng trọng số release lấy đúng bốn hằng số trong mã gốc đã kiểm trên toàn CSV. Việc biết bốn số đếm toàn tập là một đặc điểm của đối chứng mã phát hành.

Không đổi đồ thị đầu vào, K, khởi tạo, tập âm huấn luyện, optimizer, loss tương phản, tái tạo hay nhãn test. Mỗi nhánh chạy đến epoch 130 đã được validation chọn cho đối chứng lưu tại máy này; log VM cũ từng chọn epoch 70. Nhánh R4 gốc khớp từng ô của tensor 495 × 383 × 4 và từng điểm dương/âm đã lưu. Xác minh cùng hash đầu ra lần forward đầu tiên giữa các nhánh. Đối với mỗi nhánh, chọn ngưỡng F1 riêng trên cùng ID validation rồi giữ nguyên cho test. Chấm cả mười lượt âm R4 và mười lượt âm TDRC đã lưu, mỗi lượt có 336 dương và 336 bộ ba chưa ghi nhận. AUC là ROC theo mọi ngưỡng phân biệt, AUPR tính bằng diện tích hình thang. Số đo chọn loại trên cùng cặp lấy trung bình theo bộ ba dương, với hòa tính nửa điểm.

| Điều kiện ở epoch 130 | AUPR test R4 | AUC test R4 | F1 theo ngưỡng validation | AUC với mẫu âm TDRC | Thắng loại trong cùng cặp |
|---|---:|---:|---:|---:|---:|
| Đa nhãn, loss R4 | 0,91536 | 0,92236 | 0,83792 | 0,93080 | 0,63442 |
| Một nhãn theo CSV, giữ trọng số R4 theo số bộ ba fit | 0,91031 | 0,91653 | 0,84176 | 0,92520 | 0,63046 |
| Cùng nhãn scalar, dùng bốn trọng số release | 0,90276 | 0,91039 | 0,84115 | 0,91785 | 0,57440 |
| Gọi hàm loss loại release, hệ số loại 1 như R4 | 0,88545 | 0,89490 | 0,81712 | 0,90352 | 0,45238 |
| Gọi toàn bộ hàm loss liên kết release (0,7 loại, 0,3 tồn tại) | 0,88781 | 0,89993 | 0,82584 | 0,90798 | 0,40079 |

Hai hàng đầu đo tác động của riêng thao tác ghi đè nhãn tại cùng epoch. Hàng thứ ba tách thay đổi về nguồn trọng số lớp. Hàng thứ tư dùng chính hàm cross entropy của release nhận các xác suất đã qua softmax và làm trơn nhãn 0,1, với cách chuẩn hóa của PyTorch. Hàng cuối dùng nguyên hàm forward cho hai nhiệm vụ liên kết của release. Kiến trúc R4, các hạng tử loss còn lại và phép ghép điểm khi chấm vẫn cố định. Kết quả riêng lẻ của fold này không thể so như một trung bình năm fold với hàng công bố.

**Phần thay đổi thuộc về điểm nào?** Trên mười lượt âm R4, giữ điểm tồn tại của R4 đa nhãn và thay điểm loại bằng điểm từ nhánh loss liên kết release cho AUC 0,89896. Giữ điểm loại R4 và thay điểm tồn tại theo chiều ngược lại cho AUC 0,92485. Hai nhánh chấm nguyên cặp đầu ra đạt 0,92236 và 0,89993. Trên mẫu âm TDRC, bốn số tương ứng là 0,90651; 0,93300; 0,93080; 0,90798. Phép ghép điểm mô tả đóng góp vào xếp hạng của hai đầu ra đã học, với cùng ID và cùng phép nhân. Trên 938 so sánh loại trong cùng cặp, tỷ lệ thắng trung bình theo 336 bộ ba dương giảm từ 0,63442 xuống 0,40079. Với riêng 35 dương test mà nhãn bị ghi đè khi đọc *toàn* CSV, tỷ lệ là 0,37143 và 0,38571. Với 301 dương còn giữ nhãn, tỷ lệ là 0,66501 và 0,40255 (xem số chưa làm tròn trong JSON). Nhãn toàn CSV ở đây chỉ dùng sau khi chấm để phân nhóm dương test. [Kết quả theo nhóm và phép ghép hai đầu ra](../paper_repro/evidence/table4-v20/release-loss-fold0/summary.json)

**Kiểm tra thiên lệch do epoch.** Cho hai điều kiện đầu và cuối tự chọn checkpoint theo AUPR validation, kiểm tra mỗi 10 epoch, patience 10 lần kiểm tra, giới hạn 650 epoch theo cấu hình R4 đã lưu. R4 dừng ở epoch 230 và chọn epoch 130. Loss liên kết release dừng ở epoch 190 và chọn epoch 90. AUPR validation tốt nhất tương ứng là 0,95742 và 0,93990. Trên lượt âm R4, AUPR/AUC/F1 test của nhánh release khi tự chọn checkpoint là 0,88706/0,89548/0,82302. So với đa nhãn 0,91536/0,92236/0,83792, hiệu AUC ở fold này là −0,02687. Trên lượt âm TDRC, AUC lần lượt là 0,90309 và 0,93080; khi loại cặp âm từng dùng trong fit R4, AUC là 0,90368 và 0,93119. Tỷ lệ thắng trong cùng cặp ở checkpoint của nhánh release là 0,35119. Do đó việc cố định ở epoch 130 chưa giải thích được chiều chênh lệch. Các số mô tả một fold, một seed và kiến trúc R4. [Đường validation của R4](../paper_repro/evidence/table4-v20/release-loss-fold0/multi-selected.json) · [Đường validation của nhánh loss release](../paper_repro/evidence/table4-v20/release-loss-fold0/release_association-selected.json)

**Quyết định.** Giữ kết luận tái hiện một phần. Thay riêng phần giám sát liên kết trên nền R4 làm ba chỉ số test đi xa hàng DHGCMDA v2.0 của Bảng 4 trên fold đã thử. Phép so này chưa đo được chính mô hình phát hành trong CV bộ ba. Bước có giá trị tiếp theo là chạy mô hình release bốn loại trên cùng một fold v2.0 với một bộ chuyển CV bộ ba tối thiểu. Trước khi huấn luyện, kiểm tra kiến trúc bằng anchor hiện có và kiểm trực tiếp đầu vào đồ thị, nhãn fit, tập âm và ID giữ lại tại hàm loss. Dùng cùng bộ chấm đã khóa, lưu cả hai đầu ra để so với kết quả ở đây. Ghi rõ các thay đổi bắt buộc của bộ chuyển và nguồn similarity, vì một giao thức do dự án dựng lại vẫn chưa xác nhận được fold và scorer của nhóm tác giả. [Bảng 4 công bố](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

Lệnh dựng số liệu dùng Python của workspace với OPENBLAS_NUM_THREADS=1 và MKL_NUM_THREADS=1. Chạy `paper_repro/check_v20_release_loss.py multi` trước, sau đó cùng lệnh với các đối số `scalar`, `scalar_fixed_weights`, `release_type`, `release_association`. Chạy lại `multi` và `release_association` kèm `--validation-selected`. Dùng đối số `summarize` để chấm lại từ các tệp điểm đã lưu. Đã kiểm độc lập AUC bằng đếm thắng/hòa, AUPR bằng đường precision–recall và F1 tại ngưỡng validation cho 20 lượt mỗi kết quả. Hai lần chạy R4 gốc chọn cùng checkpoint và có cùng hash điểm. [Mã thử nghiệm](../paper_repro/check_v20_release_loss.py)

## Bảng 4 v2.0 · Chạy mô hình phát hành trên fold 0 của CV bộ ba

**Thiết kế.** Dùng mô hình bốn loại tại `06f9ba3`, gồm 2.548.037 tham số và hai lớp PyG HGTConv. Trước khi đổi sang bộ chia triplet, fold C1 cho đúng dãy ID âm đã lưu và đúng loss tồn tại đầu tiên 0,749736487865448. Bộ chuyển giữ 1.209 bộ ba fit, 134 bộ ba dương validation và 336 bộ ba dương test của R4, seed 1234. Đọc CSV theo thứ tự gốc sau khi lọc fit cho 1.108 cặp có nhãn scalar. Kiểm ngay trong hàm loss ở mỗi epoch cho đúng 1.108 ID dương, 11.080 ID âm theo thứ tự, toàn bộ ma trận nhãn và bốn trọng số của bản phát hành. Cả bốn đầu vào dựng siêu đồ thị đã khớp từng byte với phép ghép ma trận fit và view tương ứng. Mỗi lần dựng đồ thị HGT đều kiểm các cạnh liên kết hai chiều và giá trị loại trên cạnh. Cặp có nhiều loại vẫn có thể xuất hiện ở hai phần chia qua hai bộ ba khác nhau.

**Phép chấm.** Mỗi bộ ba nhận tích của điểm tồn tại và xác suất loại tương ứng. Chọn checkpoint có AUPR validation cao nhất, đánh giá mỗi 10 epoch, dừng sau 10 lần không tăng, trần 650 epoch. F1 test dùng ngưỡng chọn trên validation. Cùng lưu checkpoint epoch 130 để so trực tiếp với thí nghiệm loss trước. Mỗi bộ âm R4 và TDRC có mười lượt 1:1, dùng lại đúng 336 dương. Tập âm huấn luyện giữ nguyên quy tắc của R4, có loại các ID cặp dùng trong các lượt đánh giá R4. Đây là một điều kiện của đối chứng.

**Nguồn đầu vào.** Khi thay cả bốn ma trận similarity bằng đầu vào R4, chỉ một ma trận thực sự đổi. Ma trận miRNA view 1 đi từ `M_GSM.txt` (GIP toàn tập theo kiểm tra trước) sang GIP dựng từ 1.108 cặp fit. Hai ma trận khác nhau ở 244.088 ô float32, sai khác tuyệt đối tối đa 0,92211. Ba ma trận còn lại khớp từng byte. Đối chứng này đo tác động của nguồn GIP trong chính kiến trúc phát hành trên fold này.

| Mô hình và nguồn view | Epoch chọn | AUPR | AUC | F1 (ngưỡng validation) | AUC với âm TDRC | Tỷ lệ thắng loại trong cùng cặp |
|---|---:|---:|---:|---:|---:|---:|
| R4 đa nhãn | 130 | 0,91536 | 0,92236 | 0,83792 | 0,93080 | 0,63442 |
| Mô hình phát hành, bốn view đi kèm | 100 | 0,91042 | 0,92327 | 0,86356 | 0,93125 | 0,42609 |
| Mô hình phát hành, GIP từ fit | 100 | 0,90513 | 0,91853 | 0,85141 | 0,92737 | 0,42014 |

Hai lượt chạy bản phát hành đều dừng ở epoch 200. Tại epoch cố định 130, AUPR/AUC/F1 lần lượt là 0,89488/0,90783/0,83785 với GIP kèm release và 0,88494/0,90091/0,84559 với GIP từ fit. Dùng GIP từ fit giảm AUC 0,00474 tại epoch chọn và 0,00692 tại epoch 130. Đây là hiệu ghép cặp của một seed trên một fold. [Kết quả với bốn view đi kèm](../paper_repro/evidence/table4-v20/release-triplet-fold0/bundled.json) · [Đối chứng đổi GIP](../paper_repro/evidence/table4-v20/release-triplet-fold0/r4_views.json)

**Kiểm tra ý nghĩa của AUC.** Trên cùng mười lượt âm R4, mô hình phát hành với GIP đi kèm đạt AUC 0,94001 khi chỉ dùng điểm tồn tại, 0,46379 khi chỉ dùng điểm của loại đang xét và 0,92327 khi nhân hai điểm. Với GIP từ fit, ba số tương ứng là 0,93910/0,45472/0,91853. R4 đạt 0,92206/0,65744/0,92236. Khi so các loại trong cùng một cặp thì điểm tồn tại là hằng số. Trên 938 phép so loại đúng với một loại chưa ghi nhận của cùng cặp, lấy trung bình theo bộ ba dương, tỷ lệ thắng của hai lượt chạy mô hình phát hành đều dưới 0,43. Trong 131 bộ ba dương loại genetics, số lần xếp genetics đầu tiên là 0 ở cả hai lượt và 23 với R4. Các nhãn chưa ghi nhận dùng làm đối chứng theo giao thức. [Điểm tách theo đầu ra và ma trận nhầm lẫn](../paper_repro/evidence/table4-v20/release-triplet-fold0/head-comparison.json)

**Quyết định nghiên cứu.** Giữ trạng thái tái hiện một phần. Với bốn view đi kèm, khoảng cách mô tả từ fold 0 tới trung bình công bố là 0,06338 AUPR, 0,04363 AUC và 0,06424 F1. Cả ba trong dung sai 0,1 của dự án trên fold này. Để đánh giá dung sai cho toàn giao thức, bước kế tiếp là dùng cùng bộ chuyển, bốn view kèm bản phát hành, cùng quy tắc validation và phép chấm cho bốn fold v2.0 còn lại. Báo cả trung bình năm fold và kết quả từng fold về khả năng phân loại, đặc biệt là số bộ ba genetics xếp đầu. Tách đối chứng GIP khỏi kết quả chính. Năm fold của dự án chỉ xác định mức tái lập độc lập cho giao thức đã mô tả. Danh sách fold và bộ chấm áp dụng cho Bảng 4 của tác giả vẫn chưa được xác minh.

**Kiểm chứng.** Chạy nguyên hàm huấn luyện của bản phát hành liên tục tới epoch 100, bỏ các phép đo định kỳ, cho cùng cả năm cột điểm trên toàn bộ 7.197 cặp đã lưu của điều kiện dùng view đi kèm. Đã tính lại AUC bằng đếm thắng/hòa, AUPR bằng đường precision–recall có xử lý đồng điểm và F1 tại ngưỡng validation cho cả hai checkpoint × hai điều kiện × hai bộ âm × mười lượt. Các giá trị trung bình khớp trong sai số 1e-12. Chạy `paper_repro/check_v20_release_triplet.py` lần lượt với `bundled`, `r4_views`, `verify`, `native-prefix` bằng Python của workspace, OPENBLAS_NUM_THREADS=1 và MKL_NUM_THREADS=1. [Mã thử nghiệm](../paper_repro/check_v20_release_triplet.py) · [Đối chiếu với hàm huấn luyện gốc](../paper_repro/evidence/table4-v20/release-triplet-fold0/bundled-native-prefix.json)

<a id="release-triplet-v20-cv"></a>

## Bảng 4 v2.0 · Năm fold CV bộ ba với mô hình phát hành

Giữ điều kiện chính đã chọn sau pilot ở fold 0: mô hình bốn loại và bốn ma trận similarity đi kèm bản phát hành `06f9ba3`. Dùng lại điểm fold 0 đã đối chiếu với hàm huấn luyện gốc. Dựng lại bốn fold còn lại bằng seed phân hoạch 1234 và kiểm từng ID train, validation, test, cả các lượt âm, với tệp R4 tương ứng. Seed khởi tạo mô hình là 1234 cộng chỉ số fold theo quy ước R4. Bộ rút âm huấn luyện giữ seed 1234 trên tập ứng viên riêng của mỗi fold. Kiểm cạnh và mã loại trong đồ thị ở mỗi lần dựng, kiểm nhãn và ID dương/âm trong hàm loss ở mỗi epoch.

Đơn vị test là bộ ba (miRNA, bệnh, loại). Sau khi tách bộ ba mới đọc các dòng fit theo thứ tự CSV để tạo nhãn scalar; cùng một cặp có thể mang loại khác ở phần fit. GIP miRNA đi kèm release chứa thông tin toàn tập. Các ID cặp validation và test được loại khỏi tập rút âm huấn luyện theo cách R4 đã dùng. Mỗi fold chọn epoch theo AUPR validation và ngưỡng F1 trên validation. Chỉ tiêu chính dùng tích điểm tồn tại và điểm loại, lấy trung bình đều mười lượt âm R4 1:1 trong từng fold rồi trung bình đều năm fold.

Các mã 1–4 lần lượt mang tên *circulation*, *epigenetics*, *target*, *genetics* trong bản phát hành. Đối chiếu các tên cặp chỉ xuất hiện trong một loại của HMDD cũ cho 194 dòng mã 3 khớp *genetics* và 433 dòng mã 4 khớp *target*. Do đó các số Top-1 bên dưới chỉ xác nhận thứ hạng của **mã CSV**. Con số 0/131 của pilot cũng có cùng nghĩa. [Đối chiếu ngữ nghĩa kênh 3–4](#doi-chieu-kenh-v20)

| Fold | Bộ ba test | Epoch chọn / dừng | AUPR | AUC | F1 với ngưỡng validation | Mã 4 đứng đầu / số dương mã 4 |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 336 | 100 / 200 | 0,91042 | 0,92327 | 0,86356 | 0/131 |
| 1 | 336 | 100 / 200 | 0,90821 | 0,92880 | 0,87735 | 0/134 |
| 2 | 336 | 30 / 130 | 0,90447 | 0,91715 | 0,84161 | 0/137 |
| 3 | 336 | 30 / 130 | 0,90008 | 0,90410 | 0,83238 | 0/140 |
| 4 | 335 | 50 / 150 | 0,92817 | 0,93544 | 0,86362 | 0/139 |

| Trung bình năm fold | AUPR | AUC | F1 |
|---|---:|---:|---:|
| DHGCMDA trong Bảng 4 | 0,97380 | 0,96690 | 0,92780 |
| Mô hình phát hành, CV bộ ba của dự án | 0,91027 | 0,92175 | 0,85570 |
| Số công bố trừ số đo | 0,06353 | 0,04515 | 0,07210 |
| R4 đa nhãn trên cùng ID | 0,92053 | 0,92475 | 0,84823 |
| TDRC trên cùng bộ ba fit và cùng ID test | 0,89759 | 0,86184 | 0,81907 |

**Mức tái lập.** Đã xác minh mỗi bộ ba trong 1.679 dương có đúng một dự đoán test ngoài fold huấn luyện. Cả ba trung bình của mô hình phát hành nằm trong dung sai tuyệt đối 0,1 của dự án. So với TDRC, hiệu AUC là +0,05991 và dương ở cả năm fold. Bảng 4 ghi hiệu +0,06960. Cùng chiều và gần về độ lớn là bằng chứng cho kết luận so sánh trên tập ứng viên thử ở đây. Danh sách fold, mẫu âm và bộ chấm dùng cho bản công bố vẫn chưa được xác nhận. [Bảng 4 công bố](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4) · [Số liệu từng fold và tổng hợp](../paper_repro/evidence/table4-v20/release-triplet-cv/summary.json)

**Vì sao AUC cao vẫn có thể đi kèm kết quả phân loại thấp?** Chỉ dùng điểm tồn tại cho AUC 0,93230. Chỉ dùng điểm của loại đang xét cho 0,41956. Tích của hai điểm cho 0,92175. Khi giữ cố định cặp miRNA–bệnh và so loại dương với từng loại chưa ghi nhận, mô hình phát hành thắng 39,21% và R4 thắng 59,58%. Kết quả dùng 4.635 so sánh, tính nửa điểm khi hòa rồi trung bình đều theo 1.679 bộ ba dương. Mã 4 có tần suất cao nhất nhưng mô hình phát hành chưa từng xếp mã này đầu tiên trên tập test. Trong 681 bộ ba mang mã 4, có 569 lần mô hình chọn mã 2.

| Mã CSV · tên release | Số dương test | Mô hình phát hành xếp đúng Top-1 | R4 xếp đúng Top-1 |
|---|---:|---:|---:|
| 1 · circulation | 443 | 54 | 256 |
| 2 · epigenetics | 199 | 168 | 79 |
| 3 · target | 356 | 76 | 91 |
| 4 · genetics | 681 | 0 | 86 |

**Hai cách kiểm khoảng cách với paper.** Giữ nguyên các checkpoint đã chọn và đổi sang mười lượt âm TDRC, ba chỉ số AUPR/AUC/F1 thành 0,92188/0,92710/0,85764. Trên mười lượt âm R4 ban đầu, nếu cho chọn ngưỡng tốt nhất bằng chính nhãn test ở từng lượt, F1 trung bình tối đa là 0,86356. Vì vậy riêng việc đổi ngưỡng không thể sinh ra F1 0,9278 trên đúng các điểm, mẫu và quy tắc trung bình này. Kết quả chính vẫn dùng F1 0,85570 với ngưỡng validation. Khi cố định tất cả fold ở epoch 130, AUPR/AUC/F1 là 0,89705/0,91115/0,84881.

**Quyết định sau năm fold.** Ghi nhận tái lập độc lập Bảng 4 v2.0 trong dung sai đã đặt và giữ trạng thái tái hiện một phần của toàn paper. Để xác định phần đóng góp của GIP toàn tập, ưu tiên mở rộng đúng đối chứng GIP từ fit ở bốn fold còn lại. Fold 0 đã có cả hai điều kiện. Giữ cùng seed, nhãn, lượt âm và quy tắc validation, báo chênh lệch ghép cặp cùng tỷ lệ thắng loại trong từng cặp. Phép thử này giải quyết trực tiếp giới hạn về nguồn dữ liệu đầu vào và vẫn thuộc giai đoạn tái hiện.

Lệnh chấm lại từ các tệp điểm hiện có là `.\.venv\Scripts\python.exe -B paper_repro/summarize_v20_release_triplet.py`. Lệnh này kiểm ID, lựa chọn epoch, ngưỡng validation, hash từng tệp và cả hai checkpoint trên hai bộ mẫu âm. Nếu cần dựng lại một fold mới, dùng `paper_repro/check_v20_release_triplet.py bundled --fold N` với N từ 1 đến 4; cấu hình CPU giống pilot. [Mã tổng hợp](../paper_repro/summarize_v20_release_triplet.py) · [Mã chạy theo fold](../paper_repro/check_v20_release_triplet.py)

<a id="release-triplet-v20-gip"></a>

## Bảng 4 v2.0 · Đối chứng nguồn GIP trên năm fold

**Câu hỏi.** Mức gần Bảng 4 và khả năng phân biệt loại thay đổi bao nhiêu khi tính ma trận tương tự miRNA (Gaussian interaction profile, GIP) chỉ từ các cặp dương huấn luyện? Đối chứng dùng mô hình bốn loại của bản phát hành trong cả hai điều kiện. Dùng lại hai lượt fold 0 của pilot và năm kết quả GIP đi kèm đã lưu. Bốn lượt huấn luyện mới là fold 1–4 với GIP từ fit.

**Thiết kế ghép cặp.** Trong mỗi fold, đối chiếu hash bộ chia, dãy ID âm huấn luyện, nguồn nhãn, seed khởi tạo và bốn đầu vào thực sự đi vào bước dựng siêu đồ thị. Chỉ đầu vào GIP miRNA đổi. Hai điều kiện chấm trên cùng ID và mười lượt âm 1:1. Kết quả chính dùng checkpoint chọn độc lập cho từng điều kiện theo AUPR validation. F1 dùng ngưỡng validation. Đối chứng ở cùng epoch 130 cho biết chênh lệch khi giữ cố định cả thời gian huấn luyện. Chiều tính chênh lệch là **GIP từ fit trừ GIP đi kèm**.

**Ý nghĩa của việc thay GIP.** GIP đi kèm dựng từ 5.430 cặp dương nhị phân. Có 1.498 cặp trong số đó có ít nhất một mã loại. GIP từ fit chỉ dùng những cặp có bộ ba dương trong phần huấn luyện của fold. Phép thay vì vậy loại đồng thời 3.932 cặp chỉ có bằng chứng nhị phân và các cặp có mã loại chỉ xuất hiện trong validation/test của fold. Một cặp vẫn góp vào GIP từ fit nếu một loại khác của cặp ấy nằm trong phần fit. Hai điều kiện chỉ cho phép đo tác động gộp của việc đổi nguồn này.

| Nguồn GIP · trung bình 5 fold | AUPR | AUC | F1 | Tỷ lệ thắng loại trong cùng cặp¹ |
|---|---:|---:|---:|---:|
| GIP đi kèm | 0,91027 | 0,92175 | 0,85570 | 39,21% |
| GIP từ fit | 0,90645 | 0,91828 | 0,84844 | 39,36% |
| Chênh lệch | −0,00382 | −0,00347 | −0,00726 | +0,15 điểm phần trăm |
| Bảng 4 công bố | 0,97380 | 0,96690 | 0,92780 | — |

¹ So loại dương với từng loại chưa ghi nhận của cùng cặp, hòa tính nửa điểm rồi lấy trung bình trong từng bộ ba rồi gộp đủ 1.679 bộ ba ngoài fold. Ba chỉ số đầu lấy trung bình đều theo fold. Khoảng cách tuyệt đối giữa GIP từ fit và số công bố là 0,06735 AUPR, 0,04862 AUC và 0,07936 F1. [Số liệu theo fold, checkpoint và mã loại](../paper_repro/evidence/table4-v20/release-triplet-cv/gip-comparison.json)

| Fold | Số cặp fit | Epoch chọn (đi kèm / từ fit) | Δ AUPR | Δ AUC | Δ F1 |
|---|---:|---:|---:|---:|---:|
| 0 | 1.108 | 100 / 100 | −0,00529 | −0,00474 | −0,01215 |
| 1 | 1.106 | 100 / 50 | +0,01303 | +0,00454 | −0,01056 |
| 2 | 1.115 | 30 / 90 | −0,01490 | −0,00499 | +0,00583 |
| 3 | 1.108 | 30 / 30 | −0,00818 | −0,00695 | −0,01287 |
| 4 | 1.113 | 50 / 50 | −0,00376 | −0,00521 | −0,00656 |

**Kiểm tra ở cùng epoch và với mẫu âm khác.** Giữ epoch 130 ở cả hai điều kiện, chênh lệch AUPR/AUC/F1 là −0,00562/−0,00466/−0,00322. AUC giảm ở cùng bốn fold như phép chấm chính và tăng ở fold 1. Dùng checkpoint chọn trên validation và mười lượt âm TDRC đã lưu, GIP từ fit đạt 0,91724/0,92342/0,85114. GIP đi kèm đạt 0,92188/0,92710/0,85764. Đây là độ nhạy quan sát được trên một phân hoạch và một seed khởi tạo cho mỗi fold.

**Phân biệt loại.** Ở checkpoint chọn theo validation, tính riêng điểm tồn tại, AUC đổi từ 0,93230 sang 0,93136. Khi tính riêng điểm loại, AUC đổi từ 0,41956 sang 0,40745. Khi xếp hạng trong cùng cặp, số bộ ba được dự đoán đúng Top-1 theo mã 1/2/3/4 là 54/168/76/0 với GIP đi kèm và 60/163/64/0 với GIP từ fit. Cả hai điều kiện bỏ lỡ cả 681 dương mã 4, kể cả khi giữ chung epoch 130. Tên *genetics* là tên của mã 4 trong release. Xem [đối chiếu tên loại với HMDD cũ](#doi-chieu-kenh-v20).

**Quyết định.** Chốt rằng trên phân hoạch đã khóa, đạt dung sai 0,1 của Bảng 4 v2.0 vẫn khả thi khi chỉ dùng cặp huấn luyện để tính GIP miRNA. Kết quả chưa tách riêng tác động của cặp giữ lại để đánh giá khỏi tác động của 3.932 cặp chỉ có nhãn nhị phân. Tình trạng tái hiện toàn paper vẫn là một phần. Ưu tiên tiếp theo là dùng chính điểm đã lưu để kiểm tra mã 4 bằng cách so phân bố và khả năng xếp hạng điểm của riêng mã 4 trên cặp dương mã 4 với cặp có loại khác và chưa ghi nhận mã 4, tách theo fold và tình trạng cặp đã xuất hiện ở fit. Phép kiểm đó giúp phân biệt trường hợp kênh còn tín hiệu giữa các cặp nhưng luôn thua kênh khác khi lấy Top-1 với trường hợp kênh có ít khả năng phân biệt ngay cả trên cùng thang điểm.

Lệnh `paper_repro/compare_v20_triplet_gip.py` chấm lại cả hai nguồn GIP ở cả năm fold từ điểm đã lưu, gồm hai checkpoint và hai bộ mẫu âm. Để chạy lại một điều kiện GIP từ fit, dùng `paper_repro/check_v20_release_triplet.py r4_views --fold N`. [Mã đối chiếu](../paper_repro/compare_v20_triplet_gip.py)

<a id="release-triplet-v20-code4"></a>

## Bảng 4 v2.0 · Điểm mã 4 trên các cặp đã có bằng chứng loại

**Quần thể.** Trong từng fold, lấy các cặp có bộ ba mã 4 ở test làm nhóm dương. Nhóm đối chứng gồm các cặp có ít nhất một bộ ba mã khác ở test và chưa ghi nhận mã 4 ở bất kỳ phần nào của tensor. Chỉ đếm một lần cho mỗi cặp trong một fold. Cả năm fold phủ đúng 681 cặp dương và 817 cặp đối chứng riêng biệt. Các đối chứng đóng góp 840 lượt cặp–fold vì các loại của cùng cặp có thể thuộc hai fold khác nhau. Nhãn toàn tensor chỉ phục vụ việc lập đối chứng hồi cứu. “Đã thấy” nghĩa là cặp có một bộ ba thuộc tập fit của fold đó. Cặp “mới” vẫn có thể đóng góp vào GIP đi kèm release.

**Đại lượng.** Dùng xác suất của kênh 4 trong bốn kênh loại. AUC là tỷ lệ một dương có điểm mã 4 cao hơn một đối chứng của cùng fold, hòa tính nửa điểm. Báo trung bình đều năm AUC và kiểm lại bằng đếm trực tiếp mọi so sánh. Đây là phép đo phân biệt loại trên những cặp đã có nhãn. AUC Bảng 4 dùng điểm tồn tại nhân điểm loại và bộ mẫu âm khác.

| Điểm mã 4 và checkpoint | Tất cả (681 dương / 840 đối chứng¹) | Cặp chưa thấy trong fit (581 / 797) | Cặp đã thấy trong fit (100 / 43) |
|---|---:|---:|---:|
| Mô hình phát hành · GIP đi kèm · validation chọn epoch | 0,53183 | 0,52362 | 0,56029 |
| Mô hình phát hành · GIP từ fit · validation chọn epoch | 0,52130 | 0,51337 | 0,52455 |
| Mô hình phát hành · GIP đi kèm · epoch 130 | 0,58109 | 0,58024 | 0,50558 |
| Mô hình phát hành · GIP từ fit · epoch 130 | 0,55165 | 0,54649 | 0,49238 |
| R4 đa nhãn · validation chọn epoch² | ≈0,57336 | ≈0,57559 | 0,41605 |

¹ Số lượt cặp–fold. Mỗi fold chỉ có 4–12 đối chứng đã thấy trong fit. AUC của nhóm này ở checkpoint chính dao động từ 0,39167 đến 0,71970 với GIP đi kèm và từ 0,35833 đến 0,63235 với GIP từ fit.

² R4 lưu trực tiếp điểm loại trên các bộ ba dương test. Với đối chứng, chia điểm liên hợp mã 4 cho điểm tồn tại của đúng cặp. Hai số float32 kề tích đã lưu cho cận dưới/trên để kiểm sai số làm tròn. Chỉ một so sánh dương–đối chứng có thứ tự chưa xác định do làm tròn trên toàn bộ năm fold. Cận AUC trung bình toàn bộ là [0,57335350; 0,57336230]. Đây là cận số học.

| Fold | AUC kênh 4 · GIP đi kèm / từ fit | Trung vị điểm mã 4 trên dương / đối chứng · GIP đi kèm | Trung vị điểm mã 4 trên dương / đối chứng · GIP từ fit |
|---|---:|---:|---:|
| 0 | 0,54212 / 0,49568 | 0,18400 / 0,18303 | 0,17639 / 0,17724 |
| 1 | 0,53731 / 0,57365 | 0,17047 / 0,16978 | 0,20084 / 0,19948 |
| 2 | 0,55277 / 0,53434 | 0,20655 / 0,20599 | 0,17085 / 0,16440 |
| 3 | 0,46609 / 0,46659 | 0,22804 / 0,22849 | 0,22911 / 0,22953 |
| 4 | 0,56085 / 0,53623 | 0,21665 / 0,21474 | 0,21859 / 0,21565 |

**Kênh nào thắng trên 681 dương?** Ở checkpoint validation, GIP đi kèm cho mã 1/2/3/4 đứng đầu lần lượt 34/569/78/0 lần. GIP từ fit cho 69/535/77/0. Mã 4 có ít nhất hai kênh cao hơn ở cả 681 dương. Với GIP đi kèm, mã 4 xếp cuối 447 lần. Với GIP từ fit là 430 lần. Không có trường hợp mã 4 đồng điểm ở vị trí đầu. Dùng log tỷ số giữa xác suất mã 4 và xác suất lớn nhất của ba mã còn lại để phân biệt dương với đối chứng cho AUC 0,49328 và 0,48066. Cộng cùng một hằng số vào logit mã 4 giữ nguyên thứ tự của tỷ số này.

**Kiểm độ nhạy.** Trên các so sánh chỉ ghép hai cặp cùng bệnh trong mỗi fold, tỷ lệ thắng của kênh 4 ở checkpoint validation là 0,54906 và 0,54484 (2.721 so sánh). Khi yêu cầu cùng miRNA, tỷ lệ là 0,44632 và 0,47546 (652 so sánh). Mỗi so sánh đủ điều kiện có cùng trọng số ở hai phép kiểm này. Khi giữ epoch 130, AUC kênh 4 trên toàn bộ cặp vượt 0,5 ở từng fold với cả hai GIP, nhưng cả hai vẫn ghi nhận 0/681 Top-1. Số dương mã 4 xếp thứ hai tăng từ 0 lên 155 và 126 tương ứng.

**Quyết định nghiên cứu.** Trên phân hoạch đã khóa, kết quả cho thấy cả độ phân biệt yếu giữa các cặp tại checkpoint chọn theo AUPR bộ ba lẫn bất lợi về thứ hạng giữa các kênh. Có tín hiệu rõ hơn ở epoch 130, đặc biệt trên cặp mới. Số 0/681 tự nó chưa xác định nguyên nhân ở hàm loss, trọng số lớp hay cách chọn epoch. Giữ kết luận Bảng 4 v2.0 trong dung sai 0,1 và toàn paper tái hiện một phần. Bước kiểm cơ chế có thể chạy trên fold 0 với đầu vào đã khóa bằng cách đo chênh lệch logit mã 4–2 và gradient của loss loại theo lớp tại khởi tạo và sau cập nhật, dùng tập fit và validation. Đối chiếu các đại lượng này với trọng số lớp và phân phối nhãn thực đi vào loss, trước khi cân nhắc thay đổi mô hình.

Chấm từ điểm đã lưu bằng `.\.venv\Scripts\python.exe -B paper_repro/check_v20_code4_ranking.py`. Tệp kết quả chứa tứ phân vị điểm dương và đối chứng, phân bố hạng và số phép so sánh theo từng fold, checkpoint và nhóm cặp. [Kết quả đầy đủ](../paper_repro/evidence/table4-v20/release-triplet-cv/code4-ranking.json) · [Mã chấm](../paper_repro/check_v20_code4_ranking.py)

<a id="release-triplet-v20-gradient42"></a>

## Bảng 4 v2.0 · Khoảng cách logit của mã 4 với mã 2 từ khởi tạo

**Thiết kế.** Dùng fold 0, seed 1234, với cả GIP đi kèm và GIP tính từ fit. Chạy nguyên mô hình, hàm loss và AdamW của bản phát hành trong cùng bộ chuyển CV bộ ba. Đơn vị thời gian là số bước AdamW đã hoàn thành. Lấy các mốc 0–10, 20, 30, 50 và 100. Mỗi mốc dùng bản sao mô hình ở chế độ đánh giá để đo khoảng cách trên fit và validation. Phép đo trên bản sao bảo toàn trạng thái bộ sinh số ngẫu nhiên. Gradient được lấy trực tiếp trong lượt backward ở chế độ huấn luyện. Mốc 100 dùng để đối chiếu checkpoint với điểm đã lưu. Toàn bộ phân tích cơ chế dùng fit và validation.

**Đại lượng.** Gọi z là bốn logit sau khi chia cho nhiệt độ của mô hình, ngay trước softmax của đầu dự đoán loại. Khi z₄ − z₂ âm, mô hình xếp mã 2 trên mã 4. Tại các mốc trước 100, đo D = −∂L/∂t tại t = 0 cho phép dịch z₄ thêm t và z₂ bớt t trên mọi cặp dương fit. D dương nghĩa là ở các điểm hiện tại, tăng điểm mã 4 và giảm điểm mã 2 theo hướng này sẽ hạ loss ở bậc nhất. Đây là một phép đo theo hướng trên đầu ra. Bước AdamW thực tế cập nhật các tham số dùng chung dưới toàn bộ hàm mục tiêu.

**Nhãn và hàm loss.** Có 1.209 bộ ba fit trên 1.108 cặp. Sau khi đọc từng dòng CSV đúng thứ tự để tạo nhãn scalar, support mã 1/2/3/4 đi vào loss là 274/115/230/489. Trọng số tương ứng là 0,78019/1,82183/0,97687/0,42111. Loss loại nhận bốn xác suất đã qua softmax làm đối số cho hàm cross entropy, dùng label smoothing 0,1, chuẩn hóa theo tổng trọng số của các nhãn đích, rồi nhân hệ số 0,7. Trên cùng logit và cùng 1.108 nhãn, tính thêm ba đạo hàm đối chứng bằng cách đặt trọng số bằng 1, tắt smoothing, hoặc thực hiện cả hai. Các đối chứng này chỉ tính đạo hàm tại một trạng thái đã cho.

| Bước AdamW | Trung bình z₄ − z₂ trên 61 dương validation (GIP đi kèm / GIP từ fit) | Số dương có mã 4 trên mã 2 (đi kèm / từ fit) | Số dương có mã 4 đứng đầu (đi kèm / từ fit) |
|---:|---:|---:|---:|
| 0 | +0,07061 / +0,07472 | 61 / 61 | 57 / 56 |
| 4 | +0,00622 / +0,01581 | 33 / 46 | 33 / 46 |
| 5 | −0,00316 / +0,00595 | 26 / 34 | 25 / 33 |
| 6 | −0,00946 / −0,00039 | 17 / 25 | 16 / 23 |
| 10 | −0,03144 / −0,01764 | 4 / 10 | 3 / 10 |
| 20 | −0,09792 / −0,09501 | 0 / 1 | 0 / 0 |
| 100 | −0,61809 / −0,59519 | 0 / 0 | 0 / 0 |

Ở cả hai nguồn GIP, khởi tạo ưu tiên mã 4 trên các dương mã 4. Khoảng cách trung bình validation lần đầu chuyển sang âm ở bước 5 và 6. Trên 489 cặp fit có nhãn scalar 4, hai mốc tương ứng là bước 5 và 7. Mốc 100 khớp từng giá trị của cả năm cột điểm trên 268 lượt validation dương/âm với checkpoint đã lưu của từng điều kiện. Các mốc 10, 20, 30, 50 và 100 đều khớp AUPR validation đã lưu trong sai số 1e-12.

| Điều kiện khi tính D tại khởi tạo, giữ nguyên forward | GIP đi kèm | GIP từ fit |
|---|---:|---:|
| Trọng số release, smoothing 0,1 (backward thực) | −0,008481 | −0,008521 |
| Trọng số release, smoothing 0 | −0,000512 | −0,000562 |
| Trọng số bằng 1, smoothing 0,1 | +0,053712 | +0,053616 |
| Trọng số bằng 1, smoothing 0 | +0,059698 | +0,059596 |

**Đóng góp theo lớp.** Với GIP đi kèm, D tại khởi tạo có bốn thành phần theo nhãn thật 1/2/3/4 là −0,002173 / −0,039428 / −0,001763 / +0,034882. Tính theo từng mẫu, độ lớn đóng góp trung bình của mã 2 là 0,000343, của mã 4 là 0,000071. Do đó dù có 489 nhãn mã 4 và 115 nhãn mã 2, tổng bốn thành phần vẫn âm. D của loss release âm ở cả 14 mốc gradient được đo trên mỗi nguồn GIP. Đặt trọng số bằng 1 trên đúng các logit đó làm D dương ở toàn bộ 28 phép so. Khi giữ trọng số release và bỏ smoothing, D âm nhẹ ở khởi tạo nhưng dương ở mốc 50. Hiệu ứng của smoothing phụ thuộc trạng thái mô hình và trọng số.

**Kiểm gradient.** So gradient thu trực tiếp ở lượt backward với gradient tính lại trên các logit fit. Kiểm thêm bằng đạo hàm giải tích độ chính xác kép, có tính cả softmax của đầu dự đoán lẫn softmax bên trong cross entropy. Kiểm rằng mọi phần tử gradient khác 0 trên tensor logit gốc đều thuộc các cặp fit. [Dấu vết GIP đi kèm](../paper_repro/evidence/table4-v20/release-triplet-fold0/bundled-code4-gradient.json) · [Dấu vết GIP từ fit](../paper_repro/evidence/table4-v20/release-triplet-fold0/r4_views-code4-gradient.json)

**Đối chứng 10 bước với cập nhật tham số thật.** Trên GIP đi kèm, nhân bản cùng mô hình khởi tạo rồi chạy AdamW cho bốn tổ hợp. Cả bốn dùng cùng loss tồn tại, các hạng loss khác, đồ thị được cập nhật theo quy tắc gốc, nhãn fit và seed. Đối chiếu điểm validation trước bước đầu và trạng thái RNG của PyTorch trước từng forward. Cả bốn bắt đầu từ trung bình z₄ − z₂ là +0,07061 trên 61 dương mã 4. Bảng ghi kết quả sau đúng 10 bước.

| Trọng số lớp | Smoothing | Trung bình z₄ − z₂ trên dương mã 4 | Số dương mã 4 đứng đầu |
|---|---:|---:|---:|
| Của release | 0,1 | −0,03144 | 3/61 |
| Của release | 0 | +0,01190 | 38/61 |
| Bằng 1 | 0,1 | +0,21973 | 61/61 |
| Bằng 1 | 0 | +0,23477 | 61/61 |

Giữ smoothing 0,1 rồi đổi riêng trọng số từ release sang bằng 1 làm chênh lệch logit trung bình ở bước 10 tăng 0,25117. Giữ trọng số release rồi tắt riêng smoothing làm tăng 0,04334. Ở trọng số bằng 1, tắt smoothing làm tăng 0,01504. Các thay đổi có tác động khác nhau tùy tổ hợp trên quỹ đạo mười bước. [Đối chứng cập nhật thật](../paper_repro/evidence/table4-v20/release-triplet-fold0/bundled-code4-first-updates.json)

**Đọc trên cả bốn mã.** Ở bước 10, hai nhánh trọng số bằng 1 đều chọn mã 4 trên toàn bộ 134 bộ ba validation, gồm cả 73 bộ ba mang mã khác. Do đó cả hai đạt recall mã 4 bằng 1 và macro-recall bốn lớp bằng 0,25. Với trọng số release, bỏ smoothing làm số dự đoán mã 4 tăng từ 13 lên 94 trên 134 bộ ba; macro-recall lần lượt là 0,23851 và 0,23722. Độ nhạy với mã 4 tăng đi kèm sự thay đổi lớn về tần suất dự đoán từng lớp.

**Quyết định.** Trên fold 0, seed 1234 và GIP đi kèm, trọng số lớp và smoothing của loss loại góp phần làm mã 4 tụt sau mã 2 trong mười bước đầu. Chỉ dấu trên logit đổi theo cả hai nguồn GIP. Đối chứng cập nhật thật hiện có cho nguồn GIP đi kèm. Phạm vi này chưa xác nhận một nguyên nhân duy nhất cho 0/681 ở năm fold, cũng chưa cho căn cứ chọn loss thay thế. Giữ kết luận tái lập độc lập Bảng 4 v2.0 trong dung sai 0,1 và tái hiện một phần toàn bài. Phép kiểm tiếp theo có giá trị là áp cùng đối chứng ngắn trên bốn fold còn lại, báo diễn biến riêng từng fold với bốn mã, giữ test ngoài phép kiểm cơ chế.

Chạy `paper_repro/trace_v20_code4_gradient.py bundled` và `paper_repro/trace_v20_code4_gradient.py r4_views` trong môi trường CPU đã khóa, sau đó chạy `paper_repro/check_v20_code4_first_updates.py`. Hai lượt thực hiện đối chứng 10 bước cho cùng SHA-256 của ma trận điểm trên 134 bộ ba validation ở cả 44 tổ hợp bước và điều kiện. [Mã ghi gradient](../paper_repro/trace_v20_code4_gradient.py) · [Mã đối chứng cập nhật](../paper_repro/check_v20_code4_first_updates.py)

<a id="release-triplet-v20-early-cv"></a>

## Bảng 4 v2.0 · Đối chứng trọng số lớp và smoothing trên năm fold

**Trọng số lớp có tác động cùng chiều trên cả năm fold trong mười bước đầu.** Với smoothing 0,1, đặt bốn trọng số bằng 1 làm khoảng cách logit trung bình z₄ − z₂ trên bộ ba validation mã 4 tăng từ 0,25117 đến 0,41975 so với loss gốc, tùy fold. Giữ trọng số gốc và bỏ smoothing làm khoảng cách tăng từ 0,04334 đến 0,07257. Dấu dương trong bảng nghĩa là trung bình mã 4 đứng trên mã 2. Muốn dự đoán đúng mã 4, điểm của nó phải đứng đầu cả bốn mã.

| Fold | z₄ − z₂ ban đầu | Bước 10, loss gốc | Bước 10, bỏ smoothing | Bước 10, trọng số bằng 1 | Bước 10, đổi cả hai | Top-1 mã 4 đúng, gốc → trọng số bằng 1 |
|---|---:|---:|---:|---:|---:|---:|
| 0 | +0,07061 | −0,03144 | +0,01190 | +0,21973 | +0,23477 | 3/61 → 61/61 |
| 1 | −0,09214 | −0,19935 | −0,13723 | +0,16303 | +0,18447 | 0/48 → 48/48 |
| 2 | −0,03775 | −0,17472 | −0,10215 | +0,24504 | +0,26597 | 0/48 → 41/48 |
| 3 | +0,02898 | −0,03247 | +0,02095 | +0,26739 | +0,28426 | 0/48 → 48/48 |
| 4 | +0,03425 | −0,00660 | +0,05077 | +0,32060 | +0,33764 | 8/48 → 48/48 |

Ở loss gốc, khoảng cách giảm từ khởi tạo đến bước 10 trên cả năm fold. Fold 0 và 3 chuyển từ dương sang âm ở bước 5, fold 4 ở bước 10. Fold 1 và 2 đã âm từ khởi tạo. Như vậy sự tụt hạng có thành phần do quá trình cập nhật, còn vị trí xuất phát khác nhau theo fold và seed.

| Cấu hình ở bước 10 | Mã 4 đúng / 253 lượt mã 4 | Dự đoán mã 4 / 670 lượt tất cả các mã | Macro-recall bốn lớp, trung bình đều năm fold |
|---|---:|---:|---:|
| Loss gốc | 11/253 | 33/670 | 0,26882 |
| Chỉ bỏ smoothing | 61/253 | 158/670 | 0,25791 |
| Chỉ đặt trọng số bằng 1 | 246/253 | 646/670 | 0,25793 |
| Đổi cả hai | 247/253 | 649/670 | 0,25897 |

Đặt trọng số bằng 1 và giữ smoothing khiến mô hình dự đoán mã 4 cho toàn bộ 134 bộ ba ở từng fold 0, 1, 3 và 4. Ở fold 2, 24/134 dự đoán thuộc mã 1, còn lại thuộc mã 4. Recall của mã 2 và mã 3 đều bằng 0 ở cả năm fold trong điều kiện này.

**Quần thể và kiểm chứng.** Đối chiếu ID cho thấy 670 lượt chỉ phủ 268 bộ ba dương riêng biệt, trong đó có 109 bộ ba mã 4. Fold 1–4 dùng cùng 134 bộ ba validation dương. Fold 0 dùng 134 bộ ba khác. Vì tập fit và seed cùng đổi giữa các fold, không thể tách riêng tác động của hai yếu tố. Trong mỗi fold, bốn cấu hình có cùng điểm đầu, trạng thái RNG của PyTorch trước từng forward, quy tắc cập nhật đồ thị và GIP đi kèm. Trên bốn fold mới, AUPR validation liên hợp của loss gốc ở bước 10 khớp bản chạy dài đã lưu với dung sai tuyệt đối 10⁻¹². Bằng chứng cũ của fold 0 đối chiếu trực tiếp hạng và khoảng cách từng bước. Chỉ dùng fit và validation để so hiệu ứng.

**Phạm vi kết luận.** Chấm lại loss gốc ở checkpoint đã chọn (epoch 100/100/30/30/50) và ở epoch 130 cho cùng kết quả 0/253 lượt Top-1 mã 4 trên validation. Can thiệp vào loss chỉ đo đến bước 10 nên chưa định lượng được tác động của trọng số ở checkpoint muộn hoặc nguyên nhân của 0/681 trên test. Mốc tái lập độc lập Bảng 4 v2.0 vẫn trong dung sai 0,1, và giao thức công bố vẫn chưa xác định đầy đủ. Nếu cần nối hai mốc thời gian, phép kiểm tối thiểu là giữ fold 2, seed 1236, smoothing 0,1 và so hai cách đặt trọng số tại epoch 30 trên đúng validation. Fold 2 có checkpoint gốc sớm nhất (cùng fold 3) và ở bước 10 vẫn dự đoán được hai mã khi dùng trọng số bằng 1. Đây sẽ là đối chứng cơ chế bổ sung trên fold chọn sau khi xem kết quả.

Trong môi trường đã dùng, chạy `paper_repro/check_v20_code4_first_updates.py --fold N` với N từ 0 đến 4 rồi chạy `paper_repro/summarize_v20_code4_first_updates.py`. [Kết quả từng fold, recall từng lớp và mức trùng ID](../paper_repro/evidence/table4-v20/release-triplet-cv/code4-first-updates-summary.json) · [Mã tổng hợp](../paper_repro/summarize_v20_code4_first_updates.py)

## Bảng 4 v2.0 · Trọng số lớp tại epoch 30 của fold 2

Tại epoch 30, trọng số gốc khiến mô hình chọn mã 2 cho cả 134 bộ ba validation dương. Khi đặt cả bốn trọng số bằng 1, mô hình chọn mã 4 cho cả 134. Hai cấu hình đều đạt macro-recall bốn lớp bằng 0,25. Tác động của trọng số lên thứ hạng mã 4 còn hiện diện ở checkpoint đã chọn của nhánh gốc trên fold này.

| Bước AdamW | Trọng số | Trung bình z₄ − z₂ trên 48 bộ ba mã 4 | Mã 4 đúng / 48 | Macro-recall bốn lớp | AUPR bộ ba trên validation |
|---:|---|---:|---:|---:|---:|
| 10 | Gốc | −0,17472 | 0/48 | 0,27174 | 0,87658 |
| 10 | Bằng 1 | +0,24504 | 41/48 | 0,28963 | 0,88662 |
| 20 | Gốc | −0,29708 | 0/48 | 0,25000 | 0,90936 |
| 20 | Bằng 1 | +0,61787 | 48/48 | 0,25000 | 0,92498 |
| 30 | Gốc | −0,42001 | 0/48 | 0,25000 | 0,91272 |
| 30 | Bằng 1 | +0,98171 | 48/48 | 0,25000 | 0,93961 |

Ở epoch 30, đổi trọng số làm chênh lệch logit mã 4 so với mã 2 tăng 1,40172 trên các bộ ba mang mã 4. Cả 86 bộ ba mang mã khác cũng nhận dự đoán mã 4. AUPR bộ ba tăng 0,02689, dù macro-recall giữ nguyên. Hai số đo trả lời hai câu hỏi khác nhau. AUPR dùng tích của điểm tồn tại và điểm của loại đang xét để xếp 134 bộ ba dương cùng 134 bộ ba chưa ghi nhận. Macro-recall dùng loại đứng đầu trên từng bộ ba dương rồi lấy trung bình đều theo bốn lớp, với số mẫu lần lượt 46/17/23/48.

Hai nhánh cùng dùng seed 1236, smoothing 0,1, GIP đi kèm và phân hoạch đã khóa. So lại 11 mốc từ khởi tạo đến bước 10 với lần chạy trước cho cùng điểm validation theo SHA-256, ma trận nhầm lẫn và trạng thái RNG. Hai nhánh có trạng thái RNG của PyTorch giống nhau ở cả 31 mốc. Nhánh gốc ở epoch 30 khớp từng giá trị của ma trận 268 × 5 trên đúng ID validation với bản lưu trước đó. Epoch 30 được giữ cố định cho nhánh trọng số bằng 1. Fold 2 được chọn sau khi xem đối chứng 10 bước, nên số đo chỉ cho phép kết luận về cơ chế trên fold này. Chưa có căn cứ quy toàn bộ 0/681 mã 4 trên test cho trọng số lớp hay chọn một loss thay thế để tái hiện paper.

Lệnh chạy trong môi trường CPU của dự án là `python -B paper_repro/check_v20_code4_first_updates.py --fold 2 --selected-epoch`. [Quỹ đạo từng bước, ma trận nhầm lẫn và đối chiếu checkpoint](../paper_repro/evidence/table4-v20/release-triplet-cv/bundled-fold2-code4-selected-weights.json)

## Bảng 4 v2.0 · Cận F1 với một ngưỡng riêng cho từng mã loại

**Câu hỏi.** Trên các checkpoint của mô hình phát hành với GIP đi kèm, F1 công bố 0,9278 có thể đạt được chỉ bằng thay cách đặt ngưỡng hoặc gộp kết quả của bốn mã loại không? Mục 3.2 mô tả CV bộ ba với số bộ ba chưa ghi nhận bằng số dương trong từng fold và liệt kê AUPR, AUC, F1. Đoạn này chưa xác định cách chọn ngưỡng hay việc lấy trung bình riêng theo loại. Phép kiểm giữ nguyên tích điểm tồn tại và xác suất của loại đang xét, 1.679 bộ ba dương ngoài fold, checkpoint đã chọn theo validation và hai bộ mười lượt âm đã lưu. [Mô tả CV bộ ba trong bản lưu](../faithful_repro/independent_reproduction_audit_20261116/sources/paper_p24.txt)

| Quy tắc chấm, trung bình đều theo lượt và fold | Mẫu âm R4 | Mẫu âm TDRC |
|---|---:|---:|
| F1 gộp TP/FP/FN, một ngưỡng chọn trên validation | 0,85570 | 0,85764 |
| F1 gộp, bốn ngưỡng cùng tối ưu F1 gộp trên validation | 0,85207 | 0,85370 |
| F1 gộp tối đa, một ngưỡng chọn trên từng lượt test | 0,86356 | 0,86513 |
| F1 gộp tối đa, bốn ngưỡng chọn trên từng lượt test | 0,88308 | 0,88640 |
| Trung bình đều F1 bốn loại, ngưỡng từng loại chọn trên validation | 0,83649 | 0,83894 |
| Trung bình đều F1 bốn loại tối đa, ngưỡng từng loại chọn trên lượt test | 0,87467 | 0,87907 |

**Cận trên.** Cho phép chọn cả lượt âm thuận lợi nhất trong 20 lượt của từng fold, đồng thời chọn bốn ngưỡng sau khi biết toàn bộ nhãn test của lượt đó. Trung bình đều năm fold vẫn chỉ đạt tối đa 0,89788 với F1 gộp và 0,89083 với trung bình đều F1 bốn loại. Mỗi mục tiêu được phép chọn lượt riêng. Khoảng cách nhỏ nhất trong hai cách chấm này so với số công bố là 0,02992. Các cận dùng nhãn test để loại trừ một giả thuyết về phép chấm. Kết quả tái lập chính vẫn dùng ngưỡng chọn trên validation.

**Kiểm tính cực đại.** Trong từng mã, liệt kê tất cả số TP và số dự đoán dương khả thi ở các ngưỡng phân biệt, kể cả dự đoán rỗng, giữ nguyên các điểm hòa. Khi gộp bốn mã, với mỗi tổng TP khả thi chỉ cần giữ số dự đoán dương nhỏ nhất rồi cực đại hóa 2TP/(số dương thật + số dự đoán dương). Kiểm lại từng cực đại bằng một đẳng thức số nguyên. Nếu F1 đạt được bằng n/d thì tổng bốn giá trị lớn nhất của biểu thức 2d × TP − n × số dự đoán dương trong từng mã phải bằng n × số dương thật. Thuật toán cũng cho cùng kết quả với vét cạn mọi bộ ngưỡng trên 64 ví dụ nhỏ có điểm hòa. Khi quay lại cách gộp và ngưỡng chung ban đầu, cả AUC, AUPR và F1 khớp số đã lưu ở từng fold và bộ mẫu âm trong dung sai 10⁻¹².

**Hai chỉ số diện tích.** Trên mẫu R4, chuyển từ gộp bộ ba sang tính riêng trong từng mã rồi trung bình đều làm AUC tăng từ 0,92175 lên 0,93326 và AUPR từ 0,91027 lên 0,92021. Trên mẫu TDRC, AUC tăng từ 0,92710 lên 0,93749 và AUPR từ 0,92188 lên 0,93019. Mỗi loại giữ nguyên các mẫu của nó trong lượt 1:1 toàn fold. Tỷ lệ dương trong riêng từng loại có thể khác 1:1.

**Quyết định.** Khép giả thuyết rằng chỉ cần đổi ngưỡng theo mã, chọn một lượt trong các lượt đã lưu hoặc chuyển sang trung bình đều F1 bốn mã là đủ để khớp chính xác Bảng 4. Kết luận có điều kiện trên các điểm, cách tính điểm, fold và mẫu đã kiểm. Mẫu âm khác, checkpoint khác hoặc quy tắc tính điểm khác vẫn có thể cho kết quả khác. Lệnh chấm lại là `python -B paper_repro/check_v20_triplet_type_thresholds.py`. [Kết quả 100 lượt và các cận](../paper_repro/evidence/table4-v20/release-triplet-cv/type-threshold-bounds.json) · [Mã chấm](../paper_repro/check_v20_triplet_type_thresholds.py)

## Bảng 4 v2.0 · Rút mẫu âm từ toàn bộ quần thể ở checkpoint của mô hình phát hành

**Kết quả chính.** Với điểm liên hợp, ngưỡng validation và 1.679 bộ ba dương ngoài fold đã khóa, rút đều mẫu âm 1:1 từ toàn bộ bộ ba chưa ghi nhận cho AUC/AUPR/F1 kỳ vọng là 0,92438/0,91659/0,85589. Chênh lệch F1 giữa số công bố và kỳ vọng là 0,07191. Chọn ngẫu nhiên một lượt âm mới theo đúng quy tắc này rất khó giải thích chênh lệch.

| Quần thể dùng để rút âm, giữ nguyên dương trong mỗi fold | Số bộ ba ứng viên mỗi fold | AUC kỳ vọng | AUPR kỳ vọng | F1 kỳ vọng |
|---|---:|---:|---:|---:|
| Bảng 4 DHGCMDA | — | 0,96690 | 0,97380 | 0,92780 |
| Toàn bộ bộ ba chưa ghi nhận | 756.661 | 0,92438 | 0,91659 | 0,85589 |
| Loại các cặp đã lấy làm âm khi huấn luyện | 712.061–712.421 | 0,92412 | 0,91617 | 0,85569 |
| Cặp chưa ghi nhận loại nào | 752.348 | 0,92704 | 0,92159 | 0,85760 |
| Cặp chưa ghi nhận cả liên kết nhị phân | 736.620 | 0,93208 | 0,92941 | 0,86189 |
| Cặp đã ghi nhận liên kết nhị phân nhưng chưa có loại | 15.728 | 0,69075 | 0,66563 | 0,69543 |
| Cặp đã có loại khác, loại đang xét chưa ghi nhận | 4.313 | 0,45979 | 0,48023 | 0,63524 |
| Cả miRNA và bệnh đều đã xuất hiện trong bộ ba dương huấn luyện | 171.823–183.704 | 0,78891 | 0,78318 | 0,71786 |

Ba nhóm có 736.620, 15.728 và 4.313 bộ ba phân hoạch đúng 756.661 ứng viên. AUC toàn tập khớp trung bình AUC của ba nhóm theo số ứng viên trong từng fold. Cho phép thay tỷ trọng ba nhóm tùy ý riêng theo fold, với quy tắc rút đều bên trong mỗi nhóm, **AUC kỳ vọng trung bình cao nhất là 0,93208**, còn cách số công bố 0,03482. Hàng cuối bảng đo tác động khi chỉ giới hạn đầu mút của mẫu âm. Dương test vẫn chứa toàn bộ các bộ ba của fold. Hàng này cho thấy kết luận đạt dung sai 0,1 phụ thuộc vào quần thể dùng để chấm.

**Tách khả năng toán học khỏi xác suất lấy mẫu.** Ở mỗi fold, rút đều không hoàn lại một bộ ba chưa ghi nhận cho mỗi dương đã khóa. Với ngưỡng validation cố định, chỉ số FP của lượt rút có phân phối siêu bội, còn TP cố định. Tính kỳ vọng của F1 trên các giá trị FP khả thi. Với AUPR, lấy kỳ vọng diện tích hình thang bằng phân phối FP tại từng mức điểm dương. Các số trong bảng lấy trung bình đều năm kỳ vọng theo fold.

Trên toàn bộ 756.661 ứng viên, cả năm fold đều có đủ mẫu dưới ngưỡng để FP có thể bằng 0. Nếu chọn theo điểm nhằm tối đa hóa F1, trung bình có thể lên tới 0,95053. Với **một lượt rút đều trong mỗi fold**, xác suất trung bình năm F1 đạt ít nhất 0,92775 (biên dưới do làm tròn) có **cận trên 9,8 × 10⁻¹⁵**. Để tính cận, cộng cùng một độ lệch vào kỳ vọng của mỗi fold sao cho trung bình năm mức bằng 0,92775. Nếu trung bình quan sát đạt mức này thì ít nhất một fold đạt mức riêng của nó. Cộng năm xác suất đuôi siêu bội cho cận trên mà không cần giả định các fold độc lập. Đây là xác suất lấy lại mẫu với điểm mô hình cố định. Giao thức huấn luyện cũ đã dùng ID các lượt R4 lưu sẵn để loại cặp khỏi tập âm huấn luyện, nên xác suất này không mô tả quy trình vừa chia dữ liệu vừa huấn luyện lại.

**Kiểm chứng.** Dựng lại năm tensor 495 × 383 × 5 từ mô hình phát hành, ở đúng các epoch 100/100/30/30/50 được validation chọn. Cả năm cột khớp từng giá trị với bản lưu trên 7.197/7.168/7.181/7.178/7.157 cặp tương ứng. Kiểm đủ 1.679 dương, mỗi bộ ba đúng một fold test, và khôi phục các chỉ số cùng ngưỡng trên validation. Đối chiếu AUC theo thứ hạng với ROC-AUC, và kiểm công thức kỳ vọng trên các tập nhỏ rút mẫu vét cạn. Mỗi tensor đầy đủ được lưu để các lần đổi scorer sau có thể dùng lại điểm.

**Quyết định.** Khép hướng thử thêm seed rút âm đều trên quần thể toàn trục với các điểm và ngưỡng này. Phép kiểm chưa xác định quần thể, fold hay hàm chấm của tác giả. Câu hỏi tiếp theo có thể trả lời ngay từ năm tensor là khoảng cách với Bảng 4 thay đổi thế nào khi dùng riêng điểm tồn tại của evaluator phát hành thay cho tích điểm tồn tại và xác suất loại, cùng quần thể và ngưỡng chọn lại trên validation theo từng scorer.

Lệnh chấm lại là `python -B paper_repro/score_v20_release_population.py`. Để dựng điểm cho một fold, chạy `python -B paper_repro/capture_v20_release_population.py N` với N từ 0 đến 4. [Kết quả từng fold và từng quần thể](../paper_repro/evidence/table4-v20/release-triplet-cv/population-sampling.json) · [Mã tính kỳ vọng và cận xác suất](../paper_repro/score_v20_release_population.py)

## Bảng 4 v2.0 · Điểm tồn tại và điểm liên hợp trên cùng bộ ba

Trên toàn bộ 756.661 bộ ba chưa ghi nhận, thay tích điểm tồn tại và xác suất loại bằng điểm tồn tại của cặp đưa ba chỉ số kỳ vọng gần Bảng 4 hơn. Giữ nguyên 1.679 dương ngoài fold, năm checkpoint đã chọn bằng AUPR validation của **điểm liên hợp** và luật rút đều 1:1 không hoàn lại. Mỗi cách chấm chọn ngưỡng F1 riêng trên cùng bộ ba validation của từng fold. Với điểm tồn tại, bốn bộ ba có cùng miRNA và bệnh đều nhận chung giá trị ở cột 0. Cách dùng cột này xuất hiện trong phần chấm nhị phân của mã phát hành. Việc áp nó vào bộ chia CV bộ ba ở đây là một giả thuyết về phép chấm. [Mã evaluator phát hành](../faithful_repro/independent_v20_release_20261116/pinned_release/main_experiments_hetero1.py)

| Cách chấm trên toàn bộ ứng viên | AUC | AUPR | F1 |
|---|---:|---:|---:|
| Bảng 4 công bố | 0,96690 | 0,97380 | 0,92780 |
| Điểm liên hợp | 0,92438 | 0,91659 | 0,85589 |
| Điểm tồn tại | 0,93431 | 0,93346 | 0,86187 |
| Điểm tồn tại trừ điểm liên hợp | +0,00993 | +0,01688 | +0,00599 |
| Số công bố trừ kết quả dùng điểm tồn tại | 0,03259 | 0,04034 | 0,06593 |

AUC và AUPR tăng ở cả năm fold. F1 tăng ở bốn fold, giảm 0,00203 ở fold 3. Khi chỉ rút âm trên cặp chưa ghi nhận liên kết nhị phân, điểm tồn tại đạt 0,94138/0,94423/0,86813 theo thứ tự AUC/AUPR/F1. Khi chỉ rút âm có cả miRNA và bệnh từng xuất hiện trong bộ ba dương huấn luyện, kết quả là 0,81680/0,82959/0,73655. Khi chỉ rút loại chưa ghi nhận trên cặp đã có loại khác, AUC của điểm tồn tại là 0,49896, còn F1 giảm 0,01080 so với điểm liên hợp. Khả năng xếp hạng các cặp trên toàn trục và khả năng nhận diện đúng loại trên một cặp là hai đại lượng khác nhau. Dùng riêng cột 0 khiến mọi so sánh loại trong cùng cặp hòa điểm.

**Đối chiếu trên mẫu hữu hạn.** Với điểm tồn tại, mười lượt R4 mỗi fold cho AUC/AUPR/F1 trung bình 0,93230/0,92914/0,86047. Mười lượt TDRC cho 0,93654/0,93726/0,86298. Nếu được chọn một ngưỡng chung tối ưu bằng nhãn test và chọn lượt thuận lợi nhất trong cả 20 lượt của mỗi fold, F1 trung bình tối đa là 0,88237. Trên toàn quần thể, ở các ngưỡng đã khóa bằng validation, chọn âm theo điểm có thể đưa F1 lên 0,92917. Khi rút đều một lượt mỗi fold, cận trên xác suất đạt F1 trung bình ít nhất 0,92775 là 3,6 × 10⁻¹⁵. Đây là hai quần thể và hai điều kiện chọn ngưỡng khác nhau.

**Kiểm chứng và quyết định.** Chấm lại điểm liên hợp thu được tệp tổng hợp giữ nguyên SHA-256. Điểm tồn tại khớp AUC đã lưu trên các lượt R4 ở từng fold. Với cả bảy quần thể, sai khác AUC tính từ thay đổi thứ hạng của từng ứng viên âm khớp hiệu hai AUC trong dung sai 10⁻¹². Như vậy đổi riêng cột điểm giải thích được một phần chênh lệch. Cả hai cách chấm đạt dung sai 0,1 trên toàn trục, nhưng số liệu hiện có vẫn chưa xác định scorer đã sinh ra Bảng 4. Một đối chứng tiếp theo là giữ nguyên checkpoint và điểm tồn tại, đếm mỗi cặp đúng một lần trong từng fold, rồi đo tác động của việc chuyển đơn vị chấm từ bộ ba về cặp.

Lệnh chạy là `python -B paper_repro/score_v20_release_population.py --compare-heads`. [Chênh lệch từng fold, ngưỡng và kết quả trên bảy quần thể](../paper_repro/evidence/table4-v20/release-triplet-cv/population-existence-vs-joint.json)

## Bảng 4 v2.0 · Đếm mỗi cặp một lần trong từng fold bộ ba

**Kết quả.** Giữ cột điểm tồn tại, năm checkpoint và cùng tiêu chuẩn âm. Với âm là cặp chưa ghi nhận liên kết nhị phân, chuyển từ đơn vị bộ ba sang mỗi cặp một lần trong fold làm F1 kỳ vọng giảm từ 0,86813 xuống 0,86704. Khoảng cách với F1 công bố 0,92780 còn 0,06076. Ở điều kiện này, chọn lại ngưỡng trên validation theo cặp giữ nguyên ngưỡng của cả năm fold.

| Đơn vị chấm và quần thể âm | AUC | AUPR | F1 |
|---|---:|---:|---:|
| Bộ ba, mọi bộ ba chưa ghi nhận (mốc trước) | 0,93431 | 0,93346 | 0,86187 |
| Bộ ba, âm trên cặp chưa có mã loại | 0,93680 | 0,93788 | 0,86376 |
| Cặp phân biệt, âm trên cặp chưa có mã loại | 0,93595 | 0,93697 | 0,86339 |
| Bộ ba, âm trên cặp chưa ghi nhận liên kết nhị phân | 0,94138 | 0,94423 | 0,86813 |
| Cặp phân biệt, âm trên cặp chưa ghi nhận liên kết nhị phân | 0,94057 | 0,94339 | 0,86704 |
| Chỉ cặp dương chưa thấy ở fit lẫn validation, cùng quần thể âm hàng trên | 0,93193 | 0,93375 | 0,85393 |
| Bảng 4 công bố | 0,96690 | 0,97380 | 0,92780 |

Các số kỳ vọng dùng một lượt rút đều không hoàn lại với số âm bằng số dương của điều kiện trong fold, rồi trung bình đều năm fold. Các hàng theo cặp chọn ngưỡng trên các ID validation phân biệt và lọc các ID âm validation theo đúng quần thể. Hàng chỉ giữ dương chưa thấy dùng lại ngưỡng và quần thể âm của hàng ngay trên. GIP đi kèm vẫn dùng thông tin toàn tập.

**Hai định nghĩa âm.** Release có 188.087 cặp chưa có mã loại. Trong số này, 3.932 cặp đã có bằng chứng liên kết nhị phân. Loại chúng khỏi quần thể âm còn 184.155 cặp. Dương trong cả hai cách luôn lấy từ các cặp có bộ ba dương test của fold. Chuyển từ mọi bộ ba chưa ghi nhận sang quần thể cặp do đó có thể đồng thời đổi thành phần mẫu âm và số lần mỗi cặp đóng góp. Hai hàng bộ ba có quần thể âm tương ứng trong bảng cho phép đo riêng ảnh hưởng của việc đổi đơn vị.

**Đếm lặp và chọn ngưỡng.** Ở ngưỡng bộ ba đã khóa, với âm trên cặp chưa có mã loại, F1 giảm từ 0,86376 xuống 0,86267 khi gộp các dương trùng cặp. Gộp tiếp bốn mã của từng cặp âm làm F1 kỳ vọng thay đổi dưới 0,000001. Mỗi cặp âm đủ điều kiện có đúng bốn mã chưa ghi nhận và cùng điểm ở cả bốn, nên gộp phía âm giữ nguyên AUC, còn luật lấy mẫu không hoàn lại thay đổi nhẹ. Chọn lại ngưỡng validation theo cặp đưa F1 lên 0,86339. Chỉ fold 3 đổi ngưỡng trong điều kiện này.

**Cặp đi qua ranh giới fold.** Có 1.679 bộ ba dương, 1.642 lượt cặp–fold và 1.498 cặp phân biệt toàn bộ dữ liệu. Trong 1.498 cặp, 131 cặp xuất hiện ở nhiều fold test do các loại của cùng cặp nằm ở các fold khác nhau. Các cặp này đóng góp 275 lượt cặp–fold. Đối chiếu ID xác nhận 1.367 cặp còn lại đều thuộc test ở đúng một fold và vắng trong nhãn dương fit lẫn validation của fold đó. Giữ riêng nhóm này làm F1 giảm thêm 0,01311 trên quần thể âm chưa ghi nhận liên kết nhị phân. Đây là tác động của việc đổi nhóm dương được chấm trên checkpoint có sẵn.

**Quyết định.** Riêng việc đếm một lần cho mỗi cặp không giải thích được F1 Bảng 4 trên các điểm và hai quần thể đã kiểm. Kết quả vẫn là tái lập độc lập trong dung sai 0,1. Đối chiếu tiếp với kết quả C1 cần ghép đúng ID dương và âm có điểm ngoài fit ở cả hai lượt, đồng thời ghi rõ cách che đầu vào trước khi diễn giải chênh lệch giữa các lần huấn luyện.

Chạy `python -B paper_repro/check_v20_triplet_pair_units.py`. [Kết quả và số cặp từng fold](../paper_repro/evidence/table4-v20/release-triplet-cv/pair-unit-comparison.json) · [Mã chấm](../paper_repro/check_v20_triplet_pair_units.py)

## Bảng 4 v2.0 · So C1 và CV bộ ba trên cùng cặp ngoài fit

**Kết quả chính.** Trên 1.217 cặp dương và cùng các cặp âm, C1 gốc cao hơn mô hình huấn luyện theo bộ ba 0,04570 AUC. Trong chính C1, che nhãn test trước khi huấn luyện rồi giữ mặt nạ đến suy luận làm AUC giảm 0,04758. Sau khi che, C1 thấp hơn mô hình bộ ba 0,00188 AUC và cao hơn 0,00098 AUPR. Ưu thế xếp hạng của C1 gốc phụ thuộc đáng kể vào việc đồ thị còn chứa nhãn của các cặp test.

| Mô hình và đầu vào khi chấm | AUC | AUPR | F1 |
|---|---:|---:|---:|
| C1 gốc, nhãn test còn trong đầu vào | 0,97628 | 0,97148 | 0,90556 |
| C1 cùng trọng số gốc, chỉ che nhãn test khi suy luận | 0,92861 | 0,92793 | 0,83101 |
| C1 che nhãn test từ trước huấn luyện đến suy luận | 0,92870 | 0,93293 | 0,85220 |
| CV bộ ba, ma trận liên kết dựng từ nhãn fit | 0,93058 | 0,93195 | 0,83085 |

**ID so sánh.** Ghép 5 fold C1 với 5 fold bộ ba thành 25 nhóm theo hai chỉ số fold. C1 có 1.340 cặp dương test riêng biệt. CV bộ ba có 1.367 cặp dương test ngoài cả nhãn dương fit lẫn validation của fold tương ứng. Giao hai tập có 1.218 cặp. Một cặp còn xuất hiện trong danh sách bộ ba validation âm khi bỏ mã loại, nên loại cặp đó. Mỗi cặp trong 1.217 cặp còn lại được chấm đúng một lần. Âm trong bảng là những cặp test âm của C1, từng xuất hiện trong ít nhất một trong mười lượt âm R4 của fold bộ ba tương ứng và chưa ghi nhận liên kết nhị phân. Đã loại ID validation và âm thực dùng khi fit bộ ba. Sau khi gộp trùng trong mỗi nhóm có 544–625 ứng viên âm, tổng 14.524 lượt cặp–nhóm từ 14.026 cặp âm riêng biệt.

**Nhãn nào đã vào mô hình?** Ghép ID của bốn fold C1 còn lại để khôi phục đúng hash của danh sách dương fit và toàn bộ tập ứng viên âm fit. Đối chiếu thêm với ID âm trong dấu vết loss. Khôi phục đúng hash ma trận liên kết gốc C1 từ CSV và đúng nhãn của từng ID dương test trong ma trận này. Khi che 268 cặp test của từng fold, tập cạnh liên kết dựng lại khớp hash HGT hai chiều đã ghi ở bước huấn luyện đầu. Đối với lượt bộ ba, dựng lại ma trận scalar từ đúng các hàng fit, kiểm số đếm và hash dãy âm đã rút với bản lưu. Mọi dương và âm đang so đều nằm ngoài hai tập ID của loss liên kết. Trong C1 gốc, dương test vẫn hiện diện trong đặc trưng nút, đầu vào dựng siêu đồ thị và cạnh liên kết HGT. Ở nhánh chỉ che khi suy luận, lịch sử huấn luyện với nhãn gốc vẫn còn trong trọng số và cạnh tương đồng. C1 che từ đầu vẫn giữ 158 cặp có nhãn ngoài phạm vi CV của C1. Tất cả điều kiện dùng ma trận tương đồng đóng gói. [Đối chứng che nhãn C1 đã lưu](../paper_repro/check_c1_pair_mask.py) · [Kiểm đồ thị và loss ở lượt bộ ba](../paper_repro/check_v20_release_triplet.py)

**Cách tính.** Cả bốn mô hình dùng cột điểm tồn tại. Trong từng nhóm, giữ toàn bộ 38–60 cặp dương và tính kỳ vọng AUC, AUPR hình thang, F1 khi rút đều không hoàn lại số âm bằng số dương. Gộp 25 kết quả theo số dương của nhóm để mỗi cặp dương có cùng trọng số. Với F1, chọn ngưỡng riêng cho từng mô hình bằng cách tối đa hóa F1 với tổng trọng số hai lớp bằng nhau trên cùng các ID hiệu chỉnh. ID hiệu chỉnh thuộc validation bộ ba và phần giữ lại của C1, tách khỏi ID dùng chấm trong nhóm. Mỗi nhóm chỉ có 15–26 dương và 13–31 âm hiệu chỉnh. AUC và AUPR độc lập với ngưỡng này. Đây là phép đối chiếu trên tập giao với cách gộp riêng, khác phép lấy trung bình năm fold dùng cho Bảng 4.

**Kiểm độ nhạy và giới hạn.** Mở rộng âm tới mọi cặp test âm C1 chưa ghi nhận liên kết, ngoài ID fit và validation của lượt bộ ba, cho 165.721 cặp âm riêng biệt. Trên tập rộng, AUC của C1 gốc, C1 che từ đầu và CV bộ ba lần lượt là 0,97670, 0,92894 và 0,93112. Chênh lệch AUPR giữa C1 che từ đầu và CV bộ ba đổi từ +0,00098 sang −0,00018. F1 của C1 che từ đầu cao hơn lượt bộ ba 0,02134 trên tập âm chính và 0,01968 trên tập rộng. Hai lượt còn khác phân hoạch, số bước huấn luyện và cách chọn checkpoint. Chênh lệch nhỏ về AUC/AUPR chưa chứng minh hai mô hình tương đương. Việc C1 gốc gần số công bố cũng chưa xác định được tác giả đã đưa nhãn nào vào đồ thị.

Lệnh chạy là `python -B paper_repro/compare_v20_c1_triplet_pairs.py`. [Số liệu, ngưỡng và hash ID của 25 nhóm](../paper_repro/evidence/table4-v20/release-triplet-cv/c1-common-pair-comparison.json) · [Mã chấm](../paper_repro/compare_v20_c1_triplet_pairs.py)

## Bảng 4 v2.0 · Phần chênh lệch F1 liên quan đến ngưỡng ở C1 đã che và CV bộ ba

Giữ 1.217 cặp dương, 25 nhóm fold, điểm tồn tại, hai quần thể âm và trọng số gộp của phép so ở trên. Với ngưỡng validation gốc, C1 che từ đầu có recall 0,86196 và tỷ lệ dương giả 0,15859 trên tập âm chính. Mô hình bộ ba đạt 0,83402 và 0,17038. Cả hai khác biệt cùng làm F1 của C1 cao hơn, dù AUC của C1 thấp hơn 0,00188.

| Tập âm chính, trung bình theo số dương của nhóm | C1 che từ đầu | CV bộ ba | C1 trừ CV bộ ba |
|---|---:|---:|---:|
| F1 kỳ vọng với ngưỡng validation đã khóa | 0,85220 | 0,83085 | +0,02134 |
| F1 kỳ vọng khi đặt ngưỡng ở giữa khoảng cho cùng dự đoán validation | 0,85157 | 0,83408 | +0,01749 |
| F1 kỳ vọng tối đa khi biết nhãn test của nhóm | 0,87786 | 0,87484 | +0,00302 |
| Mức hụt từ tối đa đến kết quả ở ngưỡng validation | 0,02567 | 0,04399 | −0,01832 |

**Cách đọc.** Chênh lệch ban đầu +0,02134 bằng chênh lệch hai mức tối đa (+0,00302) cộng với phần hụt lớn hơn của mô hình bộ ba (+0,01832). Đây là phân rã số học trên các điểm cố định. Nó chưa tách được sai số do tập validation nhỏ khỏi khác biệt về phân bố điểm giữa validation và test. Trên tập âm rộng, ba số tương ứng là +0,01968, +0,00286 và +0,01682.

**Cận theo ngưỡng.** Trong mỗi nhóm, xét cùng một ngưỡng cho mọi lượt rút âm 1:1. Với một ngưỡng, số dương thật dự đoán đúng đã cố định. Số dương giả trong lượt rút không hoàn lại có phân phối siêu bội, từ đó tính được kỳ vọng F1. Chỉ cần duyệt các mức điểm của cặp dương test để tìm cực đại. Giữa hai mức dương liên tiếp, tăng ngưỡng mà vẫn giữ nguyên số dương đúng chỉ làm giảm hoặc giữ nguyên số dương giả. Cực đại này dùng nhãn test để đo dư địa do ngưỡng và không được dùng để chọn cấu hình cho paper.

**Độ nhạy của tập hiệu chỉnh.** Với mỗi trong 4.000 lượt, gán cho mỗi ID hiệu chỉnh một trọng số ngẫu nhiên có phân phối mũ trung bình 1. Cả hai mô hình và mọi nhóm chứa cùng ID dùng lại đúng trọng số ấy. Chọn ngưỡng trên validation theo F1 với hai lớp có cùng tổng trọng số, rồi chấm nguyên các ID test cũ. Có 772 ID hiệu chỉnh phân biệt. Trên tập âm chính, các phân vị 2,5% / 50% / 97,5% của chênh lệch C1 trừ CV bộ ba là −0,00772 / +0,01123 / +0,02683. C1 cao hơn trong 89,2% lượt. Trên tập âm rộng, ba phân vị là −0,00791 / +0,01079 / +0,02614. Các phân vị mô tả độ nhạy khi thay trọng số của tập hiệu chỉnh đã quan sát. Chúng không ước lượng độ bất định khi đổi dữ liệu, fold hay lần huấn luyện.

**Quyết định.** Khép câu hỏi về F1 còn lệch sau khi che C1 trên tập giao này. Ngưỡng validation của mô hình bộ ba hụt xa mức tối đa của chính nó hơn. Dấu của chênh lệch F1 cũng đổi trong một phần các lượt thay trọng số. Vì vậy, mức +0,02134 chưa đủ để xếp C1 đã che cao hơn một cách ổn định. Kết luận về ảnh hưởng của nhãn test trong đồ thị C1 gốc vẫn dựa trên so sánh AUC và AUPR độc lập với ngưỡng.

Chạy `python -B paper_repro/check_v20_matched_f1_thresholds.py`. Đã khôi phục kết quả cũ của cả 25 nhóm và đối chiếu phép tìm cực đại cùng phép chọn ngưỡng có trọng số bằng duyệt trực tiếp trên 48 bộ điểm nhỏ có hòa điểm. [Số liệu theo nhóm và kết quả thay trọng số](../paper_repro/evidence/table4-v20/release-triplet-cv/matched-f1-thresholds.json) · [Mã chấm](../paper_repro/check_v20_matched_f1_thresholds.py)

## Bảng 4 v3.2 · Đổi thang điểm từng loại có khôi phục được AUC công bố?

Trên cùng 11.748 bộ ba dương ngoài fold và 50 lượt âm đã lưu, đổi thang điểm theo loại có thể đảo chiều thứ hạng R4–TDRC. Tuy nhiên, ngay cả khi dùng nhãn test để chọn thang điểm tăng theo từng loại thuận lợi nhất cho R4, AUC trung bình vẫn thấp hơn 0,91810 công bố. R4 là bản tái lập thích nghi năm loại. Đối chứng TDRC dùng cùng bộ ba fit và cùng ID chấm.

| Cách tính AUC (các phép chấm của dự án lấy trung bình đều mười lượt rồi năm fold) | DHGCMDA công bố hoặc R4 | TDRC | Chênh lệch |
|---|---:|---:|---:|
| Bảng 4 công bố (hàng DHGCMDA và TDRC) | 0,91810 | 0,89620 | +0,02190 |
| Điểm gốc của từng mô hình | 0,88167 | 0,88813 | −0,00646 |
| Cả hai hiệu chỉnh riêng trên validation của từng fold | 0,89692 | 0,89492 | +0,00200 |
| Cực đại hồi cứu của R4, giữ nguyên thứ tự và các điểm hòa trong từng loại, TDRC giữ điểm gốc | 0,90761 | 0,88813 | +0,01948 |
| Như trên, cho phép gộp thêm điểm thành hòa trong từng loại | 0,90877 | 0,88813 | +0,02064 |

**Phép kiểm bằng validation.** Trong mỗi fold, với mỗi mô hình, fit năm hàm hồi quy đẳng điệu trên chính phần validation 1:1 của fold, mỗi loại một hàm. Điểm nằm ngoài khoảng validation nhận giá trị của đầu mút gần nhất. Khi hai điểm sau hiệu chỉnh bằng nhau, dùng điểm trước hiệu chỉnh để xếp thứ tự. Do đó từng loại giữ nguyên toàn bộ thứ hạng nội bộ. Quy tắc dùng chung cho mười lượt test trong fold. R4 thấp hơn TDRC ở cả năm fold trước hiệu chỉnh và cao hơn ở bốn fold sau hiệu chỉnh. Hiệu mới theo thứ tự fold là −0,00219 / +0,00104 / +0,00204 / +0,00107 / +0,00803. Đây là đối chứng hồi cứu về độ nhạy của phép chấm. Nó chưa xác định tác giả có hiệu chỉnh thang điểm hay không.

**Cách xác định cực đại.** Mỗi loại tạo một danh sách các mức điểm theo thứ tự giảm dần. Các mẫu đồng điểm gốc trong một loại luôn đi cùng nhau. Chọn một thang điểm tăng cho mỗi loại tương đương với chọn cách đan xen năm danh sách. Với từng cặp loại, dùng quy hoạch động để tìm số so sánh dương–âm thắng lớn nhất qua mọi cách đan xen hai danh sách đó. Tổng mười cực đại cộng với phần thắng nội bộ là cận trên. Sau đó dựng một thứ tự cụ thể cho cả năm danh sách bằng cách gộp các khối liền kề cho đến khi tỷ lệ dương của các khối trong mỗi loại giảm dần, rồi xếp các khối của năm loại theo tỷ lệ đó. Điểm hòa tính nửa lần thắng. Đã đối chiếu bằng số nguyên rằng thứ tự dựng được đạt đúng cận trên ở cả 50 lượt. Khi cho phép tạo thêm điểm hòa, dùng phép duyệt các cách chia đoạn liên tiếp để kiểm phần nội bộ. Cả hai cực đại còn khớp với vét cạn trên 48 ví dụ nhỏ có hòa điểm.

**Phạm vi loại trừ.** Hai cực đại cho phép mỗi lượt test dùng một phép biến đổi riêng, kể cả khi mười lượt có cùng checkpoint. Nếu còn được chọn lượt thuận lợi nhất trong mười lượt ở từng fold, AUC trung bình tối đa là 0,91121 khi giữ thứ tự nghiêm ngặt và 0,91235 khi được tạo thêm hòa. Cả hai vẫn dưới số công bố. Nếu mục tiêu chỉ là hiệu với TDRC gốc, chọn lượt thuận lợi nhất riêng cho hiệu đó có thể đưa hiệu tối đa lên +0,02193 và +0,02309 tương ứng. Vì thế riêng dấu hoặc độ lớn của hiệu giữa hai mô hình chưa xác nhận tái hiện được hai hàng của bảng. Kết quả giữ cố định checkpoint, tập ID và điểm đầu vào; các cách đổi thứ hạng bên trong một loại nằm ngoài cận này.

Chạy `python -B paper_repro/check_v32_type_scale_auc.py`. Đã khôi phục AUC gốc theo từng fold cho cả hai mô hình. [Kết quả và hai cực đại theo từng lượt](../paper_repro/evidence/table4-v32/type-scale-auc-bound.json) · [Mã chấm](../paper_repro/check_v32_type_scale_auc.py)

## Bảng 4 v3.2 · Đổi nhãn huấn luyện làm đổi thứ hạng ở đâu trên fold 0?

Với cùng trọng số tính từ toàn bộ nhãn fit, giữ dòng cuối CSV thay cho đa nhãn làm AUC tăng 0,01711. Trong đó, 0,01702 đến từ các phép so dương–âm khác loại (99,47% mức tăng ròng). Thứ hạng ngay trong từng loại cũng thay đổi. Phần tăng và phần giảm ở đó gần bù nhau.

**Thiết kế.** Chấm lại sáu bộ điểm đã lưu ở epoch 30, trên cùng 2.350 bộ ba dương của fold 0 và đúng mười lượt rút 2.350 bộ ba chưa ghi nhận của pilot. Mỗi phép so dương với âm nhận 1 điểm nếu thắng, 0,5 nếu hòa và 0 nếu thua. Hai cột đóng góp dùng cùng mẫu số là toàn bộ so sánh dương–âm trong lượt. Tổng hai cột bằng hiệu AUC với R4 đa nhãn trước khi làm tròn. Cột cuối cho phép dùng nhãn test để chọn riêng ở mỗi lượt năm phép đổi thang điểm không giảm, mỗi loại một phép và được tạo thêm điểm hòa. Cột này chỉ đo mức cao nhất từ các thứ hạng đã lưu.

| Nhãn dùng khi fit | Nguồn trọng số | AUC | Δ do so cùng loại | Δ do so khác loại | Cận trên AUC, trung bình 10 lượt |
|---|---|---:|---:|---:|---:|
| R4 đa nhãn | Toàn bộ nhãn fit | 0,87581 | 0 | 0 | 0,90424 |
| Mã lớn nhất | Toàn bộ nhãn fit | 0,88579 | +0,00010 | +0,00989 | 0,90494 |
| Mã nhỏ nhất | Toàn bộ nhãn fit | 0,87450 | +0,00020 | −0,00151 | 0,90533 |
| Dòng cuối CSV cục bộ | Toàn bộ nhãn fit | 0,89292 | +0,00009 | +0,01702 | 0,90488 |
| Mã lớn nhất | Nhãn scalar còn giữ | 0,87506 | +0,00021 | −0,00096 | 0,90545 |
| Dòng cuối CSV cục bộ | Nhãn scalar còn giữ | 0,87437 | +0,00021 | −0,00165 | 0,90541 |
| TDRC, cùng tập fit với R4 | Theo mã TDRC | 0,89070 | +0,00039 | +0,01450 | 0,90744 |

**Kiểm thứ hạng trong từng loại.** So với đa nhãn, nhánh dòng cuối CSV giữ trọng số cũ làm 194.532/10.935.098 phép so cùng loại đổi kết quả thắng, hòa hoặc thua. Số đếm gộp mười lượt, trong đó ID có thể lặp giữa các lượt. AUC khi chỉ xét genetics tăng từ 0,90969 lên 0,91354, target tăng từ 0,89903 lên 0,89998. Epigenetics giảm từ 0,89083 xuống 0,88951, circulation từ 0,84437 xuống 0,84407 và tissue từ 0,85723 xuống 0,85683. Như vậy AUC tổng tăng trong khi khả năng xếp hạng ở ba trong năm loại giảm nhẹ.

**Đối chứng.** TDRC dùng đúng 8.458 dương fit của R4. Điểm tính lại khớp từng phần tử với kho TDRC cùng fit trên toàn bộ ID validation, dương test và mười lượt âm R4 đã lưu. Sau đó mới lấy điểm của mô hình này trên mười lượt âm gốc TDRC mà pilot dùng. AUC là 0,89070. TDRC B7 từng đạt 0,89544 trên cùng ID với tập fit lớn hơn, bao gồm phần R4 dành cho validation. Cả sáu AUC của R4 khớp phép chấm chính xác đã lưu với sai số dưới 1e−12.

**Quyết định.** Nhánh dòng cuối CSV cao hơn TDRC cùng fit 0,00222 trên fold này. Đổi riêng nguồn trọng số sang nhãn còn giữ đưa AUC xuống 0,87437. Ngay cả cận thuận lợi nhất trong cả 60 tổ hợp nhánh R4 và lượt âm cũng chỉ đạt 0,90881. Mốc 0,91810 là trung bình công bố, nên kết quả trên fold 0 chưa loại trừ mốc đó ở trung bình năm fold của các nhánh scalar. Giữ kết luận tái hiện một phần và khép phép dò thứ tự CSV trên pilot. Việc mở rộng sang năm fold cần một lý do độc lập để chọn quy tắc nhãn và nguồn trọng số của v3.2. Mức gần số báo cáo trên chính fold này chưa cung cấp lý do đó.

Chạy `python -B paper_repro/check_v32_scalar_rank_changes.py` bằng Python của workspace với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` và `OMP_NUM_THREADS=1` để dựng đúng điểm đối chứng TDRC. [Số liệu từng lượt và bảng chuyển thắng/hòa/thua cho từng loại](../paper_repro/evidence/table4-v32/scalar-rank-changes-fold0.json) · [Mã chấm](../paper_repro/check_v32_scalar_rank_changes.py)

## Bảng 4 v3.2 · Chọn một thứ tự nhãn từ hồ sơ HMDD trước khi xem điểm

**Kết quả truy nguồn.** Trong hai bản HMDD lưu tại fork (`alldata.txt` và `alldata_bak210505.txt`), thứ tự xuất hiện của bản ghi cho cùng một quy tắc khi chiếu lên đúng 11.748 bộ ba của SPLD rồi giữ nhãn cuối ở mỗi cặp. Từ ưu tiên thấp tới cao là **circulation → epigenetics → genetics → target → tissue**. Trong 120 hoán vị, đây là thứ tự duy nhất khôi phục nhãn của cả 8.735 cặp. Hai bản lưu có thể cùng nguồn. Phép kiểm dùng từ điển trục SPLD và loại một bộ ba dư trên các trục đó, nên chỉ xác lập quy tắc trên tập đã căn ID.

| Hiện vật | Bằng chứng về thứ tự và trọng số |
|---|---|
| CSV và loss phát hành v2.0 tại `06f9ba3` | Bốn khối mã đi theo thứ tự 1 → 2 → 3 → 4. Trong 24 hoán vị, chỉ thứ tự này cho đúng nhãn của mọi cặp, cũng là thứ tự duy nhất cho đúng bốn số đếm 367/157/293/681. Tạo loss gốc cho trọng số 0,78019/1,82183/0,97687/0,42111. Chạy tiện ích `wieghts.py` cùng commit trên cùng CSV cho số đếm thô 443/199/356/681 và một bộ trọng số khác. Loss thực thi dùng hằng số tương ứng nhãn đã gộp trên toàn CSV. |
| Tệp HMDD v2.0 có tên loại | Chạy lại phép ghép độc lập cho 194 dòng mã 3 chỉ khớp tệp genetics và 433 dòng mã 4 chỉ khớp tệp target. Cách đọc này phù hợp với thứ tự bốn loại đầu khôi phục được từ HMDD v3.2. Tên ghi trong mã release gán ngược hai loại đó. |
| Hai CSV v3.2 cùng xuất hiện ở commit fork `eaa2500` | Tệp `triplets.csv` đi theo genetics → epigenetics → circulation → target → tissue. Tệp đầu vào pipeline đi theo target → circulation → epigenetics → genetics → tissue, trùng thứ tự kênh trong loader SPLD đọc năm ma trận. Sau khi căn tên, hai CSV chứa cùng mọi bộ ba. Cho loader phát hành giữ dòng cuối dẫn tới 603 cặp khác nhãn giữa hai tệp. So với nhãn rút từ bản ghi HMDD, hai tệp lần lượt lệch 70 và 533 cặp. |
| Hai bản ghi HMDD v3.2 | Ghép tên miRNA, bệnh và ánh xạ category từ năm tệp có tên loại. Khi cùng bộ ba lặp do nhiều bản ghi, giữ lần đầu hay lần cuối trước khi gộp cặp đều cho cùng mọi nhãn cuối. Trên mỗi trong năm phần fit R4, lọc riêng bản ghi thuộc fit rồi chạy loader cho đúng từng nhãn của quy tắc khôi phục. |

**Kiểm các cách diễn giải.** Nếu chỉ biết thứ tự bốn mã v2.0 và giữ cố định cách đọc tên mã, có năm vị trí để chèn tissue. Việc chọn vị trí làm 1.507 cặp có thể thay đổi nhãn. Cho phép thêm hai cách đọc mã 3/4 thì con số là 1.724. Với tissue ở cuối, chỉ riêng cách đọc mã 3/4 làm đổi 217 cặp toàn tập và 148/6.731 cặp fit ở fold 0. Thứ tự bản ghi HMDD cung cấp lý do độc lập với AUC để kiểm một lựa chọn cụ thể cho 148 cặp đó. Hiện vật này chưa cho biết tác giả DHGCMDA đã chọn nguồn hay thứ tự nào.

**Thiết kế đối chứng.** Dùng quy tắc vừa xác định cho một lượt R4 fold 0, seed 1234, epoch 30. Đối chứng là nhánh pilot `last_recount`, cũng đặt tissue cuối nhưng theo tên mã release. Cả hai tính trọng số bằng cùng công thức từ nhãn scalar còn giữ trong fit. Chọn cùng cách tính để tách tác động của thứ tự và thay đổi số đếm kéo theo. Hằng số toàn tập của release v2.0 chỉ cung cấp bằng chứng cho cách gộp tại phiên bản đó. Chỉ tiêu chính là hiệu AUC chính xác trên cùng mười lượt âm TDRC của pilot. Chấm thêm trên phần âm đã loại các cặp âm fit và trong cùng cặp miRNA–bệnh. Các phép chấm này giữ cố định epoch và ID.

Chạy `python -B paper_repro/check_v32_label_order_lineage.py` và `python -B paper_repro/check_historical_case_labels.py`. [Đối chiếu nguồn, 120 thứ tự và số đếm từng fold](../paper_repro/evidence/table4-v32/scalar-label-order-lineage.json) · [Mã truy thứ tự](../paper_repro/check_v32_label_order_lineage.py)

**Kết quả fold 0.** Đã khớp hash dự đoán đầu tiên với nhánh đối chứng và khớp số nhãn đi vào loss với bản ghi fit. Theo thứ tự circulation / epigenetics / target / genetics / tissue của mã release, số đếm đổi từ 1.053/139/2.108/630/2.801 sang 1.053/139/2.256/482/2.801. Chấm lại hai nhánh từ các tệp điểm theo ID cho đúng AUC trung bình trong sai số 1e−12.

| Chỉ số trên cùng fold và ID | Theo tên mã release | Theo thứ tự bản ghi HMDD | Hiệu HMDD trừ đối chứng |
|---|---:|---:|---:|
| AUC chính xác, 10 lượt âm 1:1 | 0,87506 | 0,87448 | −0,00058 |
| AUC sau khi loại khỏi test các cặp âm từng dùng khi fit | 0,84695 | 0,84650 | −0,00044 |
| Tỷ lệ thắng của loại dương trước loại chưa ghi nhận trong cùng cặp | 0,60159 | 0,58666 | −0,01493 |
| Tỷ lệ thắng trong cùng cặp, riêng target | 0,61144 | 0,62160 | +0,01016 |
| Tỷ lệ thắng trong cùng cặp, riêng tissue | 0,60743 | 0,54968 | −0,05775 |

Hiệu AUC nằm trong khoảng −0,000685 đến −0,000524 trên cả mười lượt âm. Các lượt dùng lại cùng mô hình và tập dương, nên khoảng trên chỉ mô tả độ nhạy với mẫu âm của fold này. Đổi 148 nhãn làm cách xếp hạng trong cùng cặp dịch chuyển khác chiều giữa target và tissue, dù AUC gộp thay đổi ít. Kết quả xác lập một quy tắc dữ liệu có thể dùng cho lượt tái lập độc lập. Nó chưa xác minh cách đặt trọng số, hàm loss năm loại hoặc kết quả năm fold của tác giả.

Chạy `python -B paper_repro/check_v32_historical_scalar_pilot.py` bằng môi trường của pilot R4. [Điểm, chỉ số và hiệu từng lượt](../paper_repro/evidence/table4-v32/historical-scalar-fold0.json) · [Điểm lưu theo ID](../paper_repro/evidence/table4-v32/historical-scalar-fold0-scores.npz) · [Mã huấn luyện và chấm](../paper_repro/check_v32_historical_scalar_pilot.py)

## Bảng 4 v3.2 · Ảnh hưởng của hàm loss khi đã cố định nhãn từ HMDD

Trên fold 0 của R4, thay riêng hạng tử loss loại bằng hàm phát hành đã chuyển sang năm loại làm AUC giảm từ 0,87448 xuống 0,83845. Dùng cả hàm loss liên kết của bản chuyển cho AUC 0,84700. Cả hai mức giảm chủ yếu đi theo điểm dự đoán loại khi ghép chéo hai đầu ra.

**Thiết kế.** Cùng kiến trúc R4, seed 1234, epoch 30 và cùng thứ tự giữ nhãn từ bản ghi HMDD. Cả ba nhánh dùng đúng 6.731 nhãn scalar trên các cặp fit, lần lượt 1.053/139/2.256/482/2.801 theo các kênh circulation/epigenetics/target/genetics/tissue. Giữ trọng số từ số đếm fit của R4 ở cả ba nhánh. Đầu ra đầu tiên của hai lượt mới khớp hash với đối chứng. Hai nhánh mới dùng đúng các ID dương fit tại cả 30 bước; ở nhánh gọi toàn bộ loss liên kết, ID âm và thứ tự của chúng cũng khớp ở mọi bước. Thước đo chính là AUC chính xác từ tích điểm tồn tại và điểm loại, trên cùng 2.350 bộ ba dương và mười lượt âm gốc TDRC.

| Cấu hình tại epoch 30 | AUC | AUC sau khi loại cặp âm fit khỏi test | Tỷ lệ thắng khi so các loại trong cùng cặp |
|---|---:|---:|---:|
| R4, loss scalar theo thứ tự HMDD | 0,87448 | 0,84650 | 0,58666 |
| Chỉ thay loss loại, hệ số loại 1 như R4 | 0,83845 | 0,80552 | 0,33935 |
| Gọi toàn bộ loss liên kết, hệ số loại 0,7 và tồn tại 0,3 | 0,84700 | 0,81475 | 0,35120 |

**Hàm nào thực sự được gọi?** Thân hàm tính loss loại của bản chuyển khớp mã phát hành `06f9ba3` sau khi bổ sung đúng một dòng ánh xạ nhãn 5. Đầu vào là năm xác suất sau softmax của mô hình. Hàm gọi weighted cross entropy, làm trơn nhãn 0,1 và chia cho tổng trọng số của các nhãn đích. Đối chứng R4 lấy log xác suất tại nhãn scalar, nhân trọng số rồi chia cho số cặp. Đã kiểm giá trị và gradient bằng biểu thức tường minh ở bước đầu. Trên cùng dự đoán và cùng trọng số, hai loss là 0,54466 (R4) và 1,92227 (bản chuyển). Gradient theo logit sau điều chỉnh nhiệt độ của bản chuyển có độ lớn bằng 0,54993 lần đối chứng và cosine 0,98991. Các đại lượng này chỉ mô tả trạng thái khởi tạo. [Hàm loss trong mã phát hành](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/main_experiments_hetero1.py)

**Kiểm trên điểm lưu theo ID.** Khi giữ điểm tồn tại của R4 và thay điểm loại từ nhánh chỉ đổi loss loại, AUC còn 0,83998. Ghép theo chiều ngược lại cho 0,87316. Với nhánh dùng toàn bộ loss liên kết, hai phép ghép cho 0,84787 và 0,87362. So với AUC gốc 0,87448, cả mười lượt đều giảm khi dùng cả hai đầu ra của từng nhánh mới. Biên độ hiệu là −0,03970 đến −0,03171 khi chỉ thay loss loại và −0,03056 đến −0,02401 khi dùng toàn bộ loss liên kết. Các lượt dùng chung tập dương và mô hình, nên biên độ chỉ mô tả thay đổi do mẫu âm.

**Phạm vi kết luận.** Ở cùng epoch, thay loss theo mã phát hành đưa AUC của R4 trên fold này xa hơn mốc 0,91810 ở Bảng 4. Thí nghiệm dùng trọng số từ nhãn fit và kiến trúc R4 năm loại. Mốc công bố là trung bình qua fold; mức giảm trên đây chưa xác định kết quả của kiến trúc phát hành hoặc của một quy tắc chọn epoch riêng trên validation.

Chạy `python -B paper_repro/check_v32_historical_release_loss.py` bằng môi trường của pilot R4. [Kết quả và phép ghép điểm theo từng lượt](../paper_repro/evidence/table4-v32/historical-release-loss-fold0.json) · [Điểm lưu theo ID](../paper_repro/evidence/table4-v32/historical-release-loss-fold0-scores.npz) · [Mã kiểm và huấn luyện](../paper_repro/check_v32_historical_release_loss.py)

## Bảng 4 v3.2 · Chọn checkpoint riêng cho từng hàm loss bằng validation

Phép thử dùng quy tắc đã có trong cấu hình R4 seed 1234. Cứ 10 epoch, tính diện tích dưới đường precision–recall bằng quy tắc hình thang trên cùng 940 bộ ba dương và 940 bộ ba chưa ghi nhận của validation. Giữ epoch đầu tiên đạt giá trị cao nhất đã thấy. Dừng khi qua 10 lần đánh giá liên tiếp không tăng, hoặc đến epoch 650. Ba nhánh dùng cùng fold 0, nhãn fit theo thứ tự HMDD và trọng số từ 6.731 cặp fit. Epoch được chọn riêng cho từng nhánh, trước khi chấm test của nhánh đó.

| Hàm loss trên kiến trúc R4 | Epoch chọn / dừng | AUPR validation tại epoch chọn | AUC test ở epoch 30 | AUC test ở epoch chọn |
|---|---:|---:|---:|---:|
| R4 scalar | 30 / 130 | 0,88939 | 0,87448 | 0,87448 |
| Thay riêng loss loại | 20 / 120 | 0,84008 | 0,83845 | 0,82628 |
| Thay toàn bộ loss liên kết | 20 / 120 | 0,84619 | 0,84700 | 0,82997 |

**Ảnh hưởng của thời điểm dừng.** Ở epoch 20, R4 scalar đạt AUC test 0,84795. Từ epoch 20 đến 30, riêng đối chứng này tăng 0,02653. Khi so cả ba ở epoch 20, phần hụt của hai nhánh loss phát hành so với R4 là 0,02168 và 0,01798; cả hai đều thấp hơn ở từng lượt âm. Khi cho mỗi nhánh chọn epoch theo validation, phần hụt thành 0,04821 và 0,04451. Mức chênh lớn hơn bao gồm cả việc R4 được huấn luyện thêm 10 epoch. Việc cho hai nhánh loss phát hành tự chọn checkpoint không khôi phục AUC trong phép thử này.

**Kiểm đầu ra tại cùng epoch 20.** Giữ điểm tồn tại của R4 rồi ghép với điểm loại của hai nhánh loss phát hành cho AUC 0,82619 và 0,83014. Ghép theo chiều ngược lại cho 0,84793 và 0,84764, gần AUC 0,84795 của R4. Phần giảm ở cùng epoch đi theo điểm loại, nhất quán với phép ghép tại epoch 30. Việc ghép hai đầu ra mô tả thứ hạng sau huấn luyện.

**Tập chấm.** Tập validation và test không trùng bộ ba dương. Có 115 cặp miRNA–bệnh mang các loại dương khác nhau ở hai tập, phù hợp đơn vị chia là bộ ba. Mười lượt âm TDRC trên test trùng với validation ở 41 bộ ba âm phân biệt, từ 1 đến 9 ID mỗi lượt. Sau khi loại chính các ID trùng và chấm lại ở checkpoint đã chọn, AUC ba nhánh theo thứ tự trong bảng là 0,87447 / 0,82631 / 0,83000. Mười lượt dùng chung mô hình và 2.350 bộ ba dương test. Kết quả chỉ áp dụng cho fold 0 của bản thích nghi R4.

**Kiểm chứng.** Tại epoch 30, điểm tồn tại và cả năm kênh điểm loại của ba nhánh đều khớp từng phần tử với kho cũ trên 24.564 cặp. Tính lại AUPR tại từng lần validation cho đúng epoch mà trainer chọn, và khôi phục đúng toàn bộ tensor dự đoán khi trainer nạp lại trọng số và đồ thị. AUC test tính từ điểm lưu theo ID cũng khớp với phép đếm thắng/hòa trên từng lượt. Chạy `python -B paper_repro/check_v32_historical_release_loss.py --validation-selected`. [Đường validation, đối chứng cùng epoch và AUC từng lượt](../paper_repro/evidence/table4-v32/historical-release-loss-fold0-selected.json) · [Điểm theo ID](../paper_repro/evidence/table4-v32/historical-release-loss-fold0-selected-scores.npz) · [Mã kiểm checkpoint](../paper_repro/check_v32_validation_checkpoint.py)

## Bảng 4 v3.2 · Kiến trúc phát hành trên fold bộ ba 0

**Thiết kế.** Chạy hàm huấn luyện của bản chuyển năm loại từ mã phát hành `06f9ba3`, với cấu hình mô hình K* và seed 1234. Thay đầu vào CV cặp bằng fold bộ ba 0 của R4. Giữ đủ 8.458 bộ ba fit, lọc trước khi gộp nhãn theo thứ tự HMDD, thu được 6.731 cặp dương đưa vào loss. Mọi nhánh so sánh dùng cùng mẫu âm fit và cùng trọng số lớp. Hai view GIP tính từ ma trận nhị phân của các cặp fit ở phía miRNA và bệnh; hai view còn lại là ma trận chức năng miRNA và ngữ nghĩa bệnh của lượt R4. Vectơ nhãn cho đặc trưng và cạnh của mô hình phát hành chứa mã loại scalar. R4 dùng quy tắc tạo đồ thị và đặc trưng riêng. Do đó phép thử so hai hệ thống huấn luyện trên dữ liệu đã ghép cặp; riêng hiệu ứng của kiến trúc, quy tắc dựng đồ thị và bộ tối ưu vẫn đi cùng nhau.

**Chấm điểm.** Mỗi bộ ba nhận tích của điểm tồn tại và xác suất của loại tương ứng. Đánh giá sau mỗi 10 epoch rồi chọn epoch có AUPR validation cao nhất trên 940 dương và 940 âm, dừng sau 10 lần liên tiếp không tăng, trần 650 epoch. Lưu riêng epoch 30 để so ở cùng số bước. Ngưỡng F1 lấy trên validation của từng mô hình ở checkpoint đang chấm. Mười lượt âm TDRC dùng cùng 2.350 bộ ba dương test ở cả ba mô hình. Mười lượt âm R4 được chấm thêm để kiểm ảnh hưởng của tập âm.

| Mô hình và loss | Epoch chọn | AUC test | AUPR test | F1 tại ngưỡng validation |
|---|---:|---:|---:|---:|
| Bản chuyển kiến trúc phát hành năm loại, loss liên kết phát hành | 10 | 0,83047 | 0,83130 | 0,74408 |
| R4, cùng loss liên kết phát hành | 20 | 0,82997 | 0,82841 | 0,75887 |
| R4, loss scalar | 30 | 0,87448 | 0,87205 | 0,79792 |

**So sánh ghép cặp.** Ở các checkpoint do validation chọn, hiệu AUC giữa bản chuyển và R4 cùng loss liên kết là +0,00050. Hiệu trên từng lượt âm đi từ −0,00230 đến +0,00295, dương ở 7/10 lượt. Khi giữ cả hai ở epoch 30, AUC là 0,83174 và 0,84700, hiệu −0,01526. Mười lượt dùng chung tập dương và lần huấn luyện. Việc đổi sang kiến trúc và quy trình huấn luyện phát hành chưa cho thấy AUC cao hơn ổn định trên fold này.

**Tập âm và dự đoán loại.** Đổi từ mười lượt âm TDRC sang mười lượt âm R4 cho AUC/AUPR/F1 của bản chuyển tại epoch 10 lần lượt 0,83085/0,83125/0,74389. Khi bỏ 41 bộ ba âm phân biệt trùng với validation khỏi các lượt TDRC, AUC là 0,83048. Tuy vậy, AUC giảm xuống 0,80566 khi bỏ khỏi test TDRC các cặp miRNA–bệnh từng dùng làm âm fit. Khi so loại dương với các loại chưa ghi nhận của cùng cặp, tỷ lệ thắng trung bình theo bộ ba dương là 0,44230. Trong 2.218 cặp dương test phân biệt, mô hình xếp epigenetics đầu ở 1.633 cặp, circulation ở 584 và tissue ở 1. Đến epoch 30, epigenetics đứng đầu trên cả 2.218 cặp.

**Đối chiếu Bảng 4.** Mốc công bố v3.2 là AUC 0,91810, AUPR 0,92710 và F1 0,86740. Trên mười lượt âm TDRC, fold 0 hụt lần lượt 0,08763, 0,09580 và 0,12332. Riêng F1 vượt dung sai tuyệt đối 0,1 đã dùng trong dự án. Đây là kết quả một fold với ngưỡng chọn trên validation. Để kết luận theo trung bình năm fold cần giữ nguyên cấu hình, cách chọn checkpoint và ngưỡng, rồi chạy bốn fold còn lại. Hồ sơ hiện có chưa xác minh fold và scorer của lần công bố.

**Kiểm chứng.** Mô hình có 2.347.461 tham số và hai lớp PyG HGTConv. Kiểm đủ bốn đầu vào dựng siêu đồ thị, các cạnh liên kết hai chiều mỗi lần cập nhật đồ thị, cùng 6.731 ID dương, 67.310 ID âm và trọng số năm loại ở mỗi bước tính loss. Validation chọn epoch 10 với AUPR 0,85482 và dừng ở epoch 110. Đếm thắng/hòa trực tiếp trên điểm lưu theo ID cho lại AUC ở từng lượt. Chạy bằng Python của workspace, đặt `OPENBLAS_NUM_THREADS=1` và `MKL_NUM_THREADS=1`, lần lượt gọi `paper_repro/check_v32_native_triplet.py` với chế độ mặc định, `--verify-prefix` và `--compare`. [Kết quả huấn luyện và các mốc validation](../paper_repro/evidence/table4-v32/native-triplet-fold0.json) · [Điểm theo ID](../paper_repro/evidence/table4-v32/native-triplet-fold0.npz) · [So sánh ghép cặp theo lượt](../paper_repro/evidence/table4-v32/native-triplet-fold0-comparison.json)

Chạy lại liên tục 10 epoch rồi gọi hàm test cuối của trainer, bỏ các lần đánh giá giữa chừng. Trên 41.201 cặp, cả sáu cột đầu ra khớp từng phần tử với checkpoint do validation chọn. [Kết quả kiểm epoch 10](../paper_repro/evidence/table4-v32/native-triplet-fold0-prefix.json)

## Bảng 4 v3.2 · Đối chiếu kiến trúc phát hành trên năm fold bộ ba

Giữ nguyên kết quả fold 0 và dùng cùng giao thức cho bốn fold tiếp theo. Seed 1234 xác định phân hoạch và lấy mẫu âm fit; mỗi mô hình khởi tạo bằng 1234 cộng chỉ số fold, như ở đối chứng năm fold v2.0 và R4. Trong từng fold, lọc bộ ba fit trước khi gộp nhãn theo thứ tự HMDD. Tính lại GIP và trọng số năm loại từ phần fit. Giữ hai lớp PyG HGTConv, các ma trận chức năng miRNA và ngữ nghĩa bệnh, AdamW, cùng quy tắc chọn checkpoint và ngưỡng F1 từ validation của pilot.

Chỉ tiêu đối chiếu chính tiếp nối pilot là trung bình mười lượt âm TDRC 1:1 trong từng fold, rồi lấy trung bình đều năm fold. Chấm lại cùng checkpoint trên mười lượt âm R4 để kiểm độ nhạy theo tập âm. Với từng chỉ số, áp dụng dung sai tuyệt đối 0,1 vào trung bình năm fold trước khi làm tròn. Chỉ số F1 dùng một ngưỡng validation cho cả mười lượt trong fold. Mức F1 tối đa khi cho chọn lại ngưỡng bằng nhãn test ở từng lượt được tính riêng để đo phần chênh có thể giải thích bằng ngưỡng.

| Fold | Bộ ba dương test | Epoch chọn / dừng | AUC | AUPR | F1 tại ngưỡng validation |
|---|---:|---:|---:|---:|---:|
| 0 | 2.350 | 10 / 110 | 0,83047 | 0,83130 | 0,74408 |
| 1 | 2.350 | 20 / 120 | 0,85511 | 0,84205 | 0,77670 |
| 2 | 2.350 | 10 / 110 | 0,85042 | 0,83436 | 0,77903 |
| 3 | 2.349 | 10 / 110 | 0,85117 | 0,84686 | 0,77545 |
| 4 | 2.349 | 10 / 110 | 0,84321 | 0,83411 | 0,76638 |
| **Trung bình, mẫu âm TDRC** | **11.748 tổng cộng** | | **0,84608** | **0,83774** | **0,76833** |
| Trung bình, mẫu âm R4 | cùng dương | cùng checkpoint | 0,84611 | 0,83922 | 0,76798 |
| Bảng 4 công bố | | | 0,91810 | 0,92710 | 0,86740 |

**Kết luận theo tiêu chí đã khóa.** Trên mẫu âm TDRC, sai lệch tuyệt đối lần lượt là 0,07202 / 0,08936 / 0,09907. Cả ba đạt dung sai 0,1. F1 chỉ vượt biên dưới 0,76740 khoảng 0,00093; trên mẫu âm R4, khoảng này còn 0,00058. Ở epoch 30 cố định, cả ba chỉ số trên mẫu âm TDRC thấp hơn checkpoint validation, lần lượt đạt 0,82991 / 0,80174 / 0,76098. Do đó cần ghi rõ quy tắc chọn epoch khi báo cáo kết quả đạt dung sai.

**Giới hạn của việc đổi ngưỡng.** Với cùng checkpoint đã chọn, cùng điểm và ID của từng lượt, cho phép chọn ngưỡng thuận lợi nhất bằng nhãn test đưa F1 trung bình trên mẫu âm TDRC từ 0,76833 lên tối đa 0,77553. Số công bố 0,86740 vẫn cao hơn cực đại này 0,09187. Cận chỉ áp dụng cho cách chấm bằng một ngưỡng trên tích xác suất tồn tại và xác suất loại ở mỗi lượt. Nó cho thấy riêng cách chọn ngưỡng chưa giải thích được khoảng cách đến F1 công bố trên các điểm này.

**Độ nhạy của phép xếp hạng.** Khi loại các cặp âm từng dùng trong fit khỏi các lượt âm TDRC, AUC trung bình giảm từ 0,84608 xuống 0,81872. Trong cùng một cặp miRNA–bệnh, tỷ lệ thắng trung bình năm fold của loại dương trước loại chưa ghi nhận là 0,36927, hòa tính nửa điểm. Trên cùng mẫu âm R4, đối chứng TDRC dùng cùng tập fit đạt AUC 0,88813, cao hơn bản chuyển 0,04202; Bảng 4 công bố xếp DHGCMDA cao hơn TDRC 0,02190. Do đó đã tái lập độc lập hàng DHGCMDA trong dung sai, còn thứ hạng hai mô hình và giao thức của lần công bố chưa được tái hiện.

**Kiểm chứng.** Ghép ID test của năm fold cho đúng tập 11.748 bộ ba dương, mỗi bộ ba đúng một lần. Với cả checkpoint đã chọn và epoch 30, chấm lại từ điểm lưu theo ID. Đếm thắng/hòa để kiểm AUC, tính diện tích dưới đường precision–recall có gộp các điểm hòa để kiểm AUPR và đếm TP/FP tại đúng ngưỡng validation để kiểm F1. Kết quả trên cả hai bộ âm khớp từng fold với số lưu khi huấn luyện trong sai số 1e−12. Trong cùng môi trường của pilot, gọi `paper_repro/check_v32_native_triplet.py --fold N` với N từ 1 đến 4, rồi chạy `python -B paper_repro/summarize_v32_native_triplet.py`. [Bảng tổng hợp, sai lệch và cận F1](../paper_repro/evidence/table4-v32/native-triplet-cv.json) · [Mã chấm từ điểm lưu](../paper_repro/summarize_v32_native_triplet.py)

## Bảng 4 v3.2 · Phần hụt AUC so với TDRC nằm ở những so sánh nào?

Trên năm checkpoint đã chọn của bản chuyển kiến trúc phát hành, TDRC có AUC cao hơn ở từng fold trên cả hai bộ mẫu âm. Hàng DHGCMDA công bố cao hơn TDRC 0,02190. Phép kiểm dưới đây định vị được phần hụt trong lần tái lập độc lập. Fold, điểm và cách chấm của lần công bố vẫn thiếu để giải thích trực tiếp thứ hạng trong bài báo.

| Chỉ số, lấy trung bình đều theo lượt rồi theo fold | Mẫu âm TDRC | Mẫu âm R4 |
|---|---:|---:|
| AUC bản chuyển, tích điểm tồn tại và điểm loại | 0,84608 | 0,84611 |
| AUC TDRC, cùng bộ ba fit và ID test | 0,88753 | 0,88813 |
| Hiệu AUC bản chuyển trừ TDRC | −0,04145 | −0,04202 |
| Đóng góp từ so dương và âm cùng loại | −0,00333 | −0,00357 |
| Đóng góp từ so dương và âm khác loại | −0,03813 | −0,03845 |
| Tỷ lệ phần hụt ròng từ so khác loại | 91,97% | 91,50% |

**Cách đọc.** Mỗi phép so giữa một bộ ba dương và một bộ ba chưa ghi nhận cho 1 điểm nếu dương thắng, 0,5 nếu hòa. Chia các phép so thành 25 ô theo loại của dương và âm, cộng chênh lệch số điểm của hai mô hình trong mỗi ô rồi chia cho tổng số phép so của lượt. Tổng 25 ô khôi phục hiệu AUC. Trên mẫu âm TDRC, khoảng 80,20% phép so là khác loại; nhóm này chiếm 91,97% phần hụt ròng. Ô dương tissue so với âm epigenetics đóng góp −0,01047 AUC, tiếp theo là dương target so với âm epigenetics (−0,00715) và dương tissue so với âm genetics (−0,00608). Cùng ba ô này cũng đứng đầu về phần hụt trên mẫu âm R4.

**Vai trò của đầu dự đoán loại.** Trên mẫu âm TDRC, chỉ dùng điểm tồn tại cho AUC 0,85270, chỉ dùng điểm loại cho 0,39196, còn tích hai điểm cho 0,84608. Ghép điểm loại làm giảm 0,00662 AUC so với chỉ dùng điểm tồn tại. Ngay cả điểm tồn tại vẫn thấp hơn TDRC 0,03483. Tỷ lệ 91,97% mô tả nơi hai mô hình xếp hạng khác nhau; nó không đo tỷ lệ sai khác do riêng đầu dự đoán loại gây ra.

**Có thể khôi phục thứ hạng chỉ bằng đổi thang điểm theo loại?** Dùng lại phép hồi quy đẳng điệu từng loại đã kiểm trên R4. Với mỗi mô hình, fit năm hàm trên validation của chính fold rồi dùng chung cho mười lượt test. Loại khỏi mỗi lượt test những bộ ba âm cũng từng dùng để hiệu chỉnh; toàn bộ dương test vẫn được giữ. Trên mẫu âm TDRC đã lọc, AUC bản chuyển tăng từ 0,84607 lên 0,87943, còn TDRC tăng từ 0,88752 lên 0,89440. Bản chuyển vẫn thấp hơn trong 5/5 fold. Trên mẫu âm R4 đã lọc, hai số sau hiệu chỉnh là 0,87939 và 0,89491.

Nếu được dùng nhãn test để chọn thang điểm thuận lợi riêng cho bản chuyển ở từng lượt, AUC trung bình cao nhất trên mẫu âm TDRC là 0,89047 khi giữ nguyên thứ tự và điểm hòa trong từng loại, hoặc 0,89177 khi cho tạo thêm hòa. Các cận này dùng trọn vẹn lượt test như phép chấm gốc. Đổi thang điểm đủ để vượt nhẹ TDRC giữ điểm gốc (0,88753) trong phép tính hồi cứu thuận lợi nhất. Ngay cả cận 0,89177 vẫn cách AUC công bố 0,91810 khoảng 0,02633 và chỉ cao hơn TDRC gốc 0,00425. Hai cận tương ứng trên mẫu âm R4 là 0,89035 và 0,89168. Kết quả giữ cố định các checkpoint, điểm và các ID đang so.

**Kiểm chứng và quyết định.** Đếm trực tiếp các cặp điểm trong ô dương tissue và âm epigenetics cho tỷ lệ thắng có tính hòa 0,79062 ở bản chuyển và 0,94364 ở TDRC trên mẫu âm TDRC. Tỷ lệ này có mẫu số là riêng số phép so trong ô, còn đóng góp −0,01047 dùng mẫu số là toàn bộ phép so. Các điểm DHGCMDA lấy từ checkpoint đã lưu. Tính lại TDRC từ đúng tập fit của mỗi fold để có điểm trên cả hai bộ âm; từng phần tử tại validation, dương test và mười lượt âm R4 khớp kho điểm cùng fit. Tổng các ô khớp AUC tính độc lập cho từng mô hình và lượt. Giữ kết luận tái lập hàng DHGCMDA trong dung sai khoa học đã khóa; khép giả thuyết rằng chỉ cần đổi thang điểm của năm loại trên các checkpoint này để đạt số AUC công bố. Chạy `python -B paper_repro/check_v32_native_tdrc_order.py` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. [Ma trận 25 ô, kết quả từng fold và các cận theo lượt](../paper_repro/evidence/table4-v32/native-triplet-tdrc-order.json) · [Mã đối chiếu](../paper_repro/check_v32_native_tdrc_order.py)

## Bảng 4 v3.2 · Bốn ma trận đầu vào ở fold 0

Trên cùng 2.350 bộ ba dương test và mười lượt lấy mẫu âm của TDRC, bộ bốn ma trận K* cho AUC thấp hơn đầu vào đối chứng 0,01569 tại epoch 10 và 0,00857 tại epoch 30. Việc dùng cùng một ma trận ngữ nghĩa cho cả hai đầu vào phía bệnh giải thích phần lớn mức giảm trên fold này. Cả hai lần đo đều giữ thứ tự AUC giữa các cấu hình khi chuyển sang mười lượt âm R4.

| Đầu vào cho cùng mô hình năm loại | AUC, epoch 10 | AUPR, epoch 10 | F1, epoch 10 | AUC, epoch 30 | AUPR, epoch 30 | F1, epoch 30 |
|---|---:|---:|---:|---:|---:|---:|
| Đối chứng, GIP miRNA và bệnh dựng từ fit | 0,83047 | 0,83130 | 0,74408 | 0,83174 | 0,80308 | 0,75051 |
| Chỉ đổi sang GIP miRNA toàn tập | 0,83282 | 0,83324 | 0,74057 | 0,83266 | 0,80331 | 0,75596 |
| Chỉ thay GIP bệnh bằng ngữ nghĩa bệnh | 0,81235 | 0,82129 | 0,74242 | 0,82245 | 0,79817 | 0,74909 |
| Cả hai thay đổi, bốn tệp đầu vào K* | 0,81477 | 0,82317 | 0,74448 | 0,82317 | 0,79789 | 0,75342 |
| Bốn tệp trong fork tại eaa2500 | 0,79035 | 0,80540 | 0,72679 | 0,79496 | 0,76991 | 0,71828 |

**Thiết kế.** Epoch 10 là checkpoint mà validation đã chọn cho fold 0 của đối chứng. Epoch 30 là mốc so sánh cố định đã dùng trước đó. Đọc lại điểm đối chứng và chạy các cấu hình còn lại đến epoch 30. Mọi hàng dùng cùng mã mô hình phát hành đã chuyển sang năm loại, seed 1234, nhãn scalar theo HMDD, trọng số lớp, 6.731 cặp dương fit, 67.310 cặp âm fit và cùng ID đánh giá. Từng hàng chọn ngưỡng F1 trên validation tại chính epoch được chấm. Đếm lại trực tiếp các phép so dương–âm có tính hòa từ các tệp điểm khôi phục AUC ở cả hai bộ âm cho mọi hàng. Mười lượt dùng lại các dương của cùng một fold.

**Truy nguồn.** Manifest của lần chạy K* khớp bốn tệp trong thư mục standard. GIP miRNA tái tính khớp từ toàn bộ 8.735 cặp dương. Trong số dương test, 1.544 bộ ba nằm ở cặp chưa từng xuất hiện trong fit. GIP toàn tập đưa thông tin liên kết ngoài fit vào huấn luyện, nên mức tăng AUC riêng của thay đổi này (+0,00236 và +0,00092) chỉ đo độ nhạy. Hai tệp bệnh của K* trùng nhau. Thay riêng GIP bệnh bằng ma trận ngữ nghĩa thứ hai làm AUC giảm 0,01811 và 0,00929. Tương tác giữa hai thay đổi trên thang AUC là +0,00006 và −0,00021.

**Đối chiếu bổ sung với fork cũ.** Đọc bốn tệp trực tiếp từ Git sau khi phát hiện hai phiên bản đầu vào khác nhau. Hai tệp miRNA ở eaa2500 đều chứa ma trận chức năng, hai tệp bệnh đều chứa ma trận ngữ nghĩa. So với K*, chênh lệch tuyệt đối lớn nhất ở ma trận miRNA thứ nhất là 0,90976, ba ma trận còn lại lệch tối đa 5,97 × 10⁻⁸ sau chuyển float32. Hàng cuối đo tác động của cả gói tệp lịch sử. Phép so giữ cố định giao thức huấn luyện của fold bộ ba và chỉ thay ma trận, nên kết quả chỉ áp dụng cho các đầu vào này trên giao thức đã mô tả.

**Quyết định.** TDRC đạt AUC 0,89070 trên cùng fold và bộ âm. Cả hai gói đầu vào lịch sử đều làm khoảng cách lớn hơn ở hai epoch này. Giữ kết quả năm fold của đối chứng làm số liệu chính. Nguồn ma trận, fold và scorer của chính tác giả v3.2 vẫn chưa xác minh được. Hướng đối chứng kế tiếp là đo tác động của việc thu gọn nhiều loại bằng chứng trên cùng cặp thành một nhãn. Cho TDRC lần lượt nhận tensor fit đủ loại và tensor fit chỉ giữ loại giống bản chuyển DHGCMDA. Kiểm tra trước rằng hai tensor cho cùng ma trận cặp dương và đầu vào tương đồng, giữ đủ năm loại và giữ nguyên nhãn đánh giá. Hiệu AUC của TDRC khi mất các loại phụ sẽ giúp đánh giá mức độ công bằng của phép so trước khi cân nhắc chạy thêm mạng.

Để chạy các nhánh dùng `python -B paper_repro/check_v32_native_triplet.py --view-condition <tên>` với `full_mirna`, `semantic_disease`, `both` hoặc `historical_fork`. Để kiểm từ điểm lưu dùng `python -B paper_repro/check_v32_view_pilot.py`. [Kết quả và hiệu AUC theo fold 0](../paper_repro/evidence/table4-v32/native-view-fold0-comparison.json)

## Bảng 4 v3.2 · TDRC khi mỗi cặp fit chỉ giữ cùng một loại như bản chuyển DHGCMDA

**Câu hỏi.** TDRC đã được huấn luyện bằng tất cả bộ ba dương trong tập fit. Bản chuyển năm loại của DHGCMDA gộp các loại trên cùng cặp thành một nhãn theo thứ tự ưu tiên từ hồ sơ HMDD. Đối chứng này thay riêng tensor nhãn của TDRC. Với từng fold, giải mã tensor mục tiêu đã dùng để huấn luyện DHGCMDA theo tên loại. Kiểm tra mỗi cặp fit giữ đúng một nhãn thuộc tập nhãn cũ, cả năm loại đều còn support, mặt nạ cặp dương và ma trận chức năng miRNA tính từ mặt nạ đó giống hệt. Hai lượt TDRC dùng cùng ma trận ngữ nghĩa bệnh, khởi tạo và tham số.

| Mô hình và nhãn dương trong fit | AUC | AUPR | F1 ở ngưỡng chọn trên validation |
|---|---:|---:|---:|
| TDRC, đủ loại | 0,88753 | 0,89905 | 0,81942 |
| TDRC, một loại theo HMDD | 0,86728 | 0,87806 | 0,80557 |
| Bản chuyển DHGCMDA, cùng một loại theo HMDD | 0,84608 | 0,83774 | 0,76833 |

Bảng dùng bộ âm TDRC, lấy trung bình mười lượt trong fold rồi trung bình đều năm fold. Tổng cộng 11.748 bộ ba dương ngoài fit được chấm đúng một lần theo fold. Mỗi fold thu gọn 8.458–8.459 bộ ba fit thành 6.731–6.760 cặp dương. TDRC thu gọn hội tụ sau 137–139 vòng. Điểm của TDRC đủ loại khớp kho điểm đã lưu trên validation, dương test và âm R4. AUC từng lượt ở cả hai bộ âm khớp phép kiểm đã lưu. Đọc lại điểm từ năm checkpoint đã chọn của DHGCMDA khôi phục cả ba chỉ số.

**Kết quả đối chứng.** Chênh AUC giữa TDRC và bản chuyển giảm từ 0,04145 xuống 0,02120 khi hai mô hình nhận cùng nhãn dương. Mức giảm chiếm 48,85% khoảng cách ban đầu trong phép so này. Trên bộ âm R4, chênh giảm từ 0,04202 xuống 0,02163 (48,54%). TDRC một nhãn vẫn cao hơn về AUC, AUPR và F1 trong từng fold trên cả hai bộ âm. Đây là tác động quan sát khi bớt nhãn trong TDRC. Muốn suy ra tác động của việc bổ sung nhãn cho DHGCMDA cần một thí nghiệm khác.

**Thứ hạng đổi chiều theo lịch sử cặp.** Trong 11.748 bộ ba dương test có 4.214 bộ ba mà cặp miRNA–bệnh từng xuất hiện trong fit với một loại khác và 7.534 bộ ba thuộc cặp chưa gặp. Giữ nguyên toàn bộ âm của mỗi lượt và chỉ chia dương thành hai nhóm.

| Nhóm dương test so với cùng bộ âm TDRC | TDRC đủ loại | TDRC một loại | Bản chuyển DHGCMDA |
|---|---:|---:|---:|
| Cặp đã xuất hiện trong fit | 0,96592 | 0,90908 | 0,94287 |
| Cặp chưa xuất hiện trong fit | 0,84365 | 0,84389 | 0,79194 |

Sau khi khớp nhãn, DHGCMDA cao hơn ở nhóm cặp đã gặp và thấp hơn ở nhóm cặp chưa gặp trong cả năm fold trên cả hai bộ âm. Với bộ âm TDRC, nhân hiệu AUC từng nhóm với tỷ lệ dương tương ứng trong từng fold rồi lấy trung bình cho −0,01216 từ cặp đã gặp và +0,03336 từ cặp chưa gặp, tổng đúng bằng +0,02120 cho TDRC một nhãn trừ DHGCMDA. Phân nhóm ở đây xét cặp miRNA–bệnh. Các nút miRNA hoặc bệnh riêng lẻ vẫn có thể đã xuất hiện trong fit.

Khi lọc cả **dương và âm** để chỉ giữ các cặp chưa xuất hiện trong fit, AUC trên mẫu âm TDRC là 0,85109 cho TDRC một nhãn và 0,80722 cho DHGCMDA. Hiệu +0,04387 tồn tại ở cả năm fold. Trên mẫu âm R4, hiệu là +0,04412. Vì thế thành phần âm thuộc cặp đã gặp cũng chưa giải thích hết kết quả ở nhóm này.

**Quyết định.** Giữ số năm fold của DHGCMDA cho Bảng 4. Khi báo cáo thứ hạng so với TDRC, trình bày cả điều kiện đủ nhãn và điều kiện một nhãn. Để truy phần chênh còn lại trên cặp chưa gặp, phép đối chiếu kế tiếp có thể giữ loại của dương và âm giống nhau, sau đó đối chiếu các phép so khác loại trên cùng quần thể. Kiểm tra này dùng lại điểm và giữ nguyên mô hình. Giao thức của lần công bố vẫn chưa xác định.

Chạy `python -B paper_repro/check_v32_tdrc_scalar_fit.py` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` và `OMP_NUM_THREADS=1`. [Kết quả từng fold và từng lượt âm](../paper_repro/evidence/table4-v32/tdrc-scalar-fit-comparison.json)

## Bảng 4 v3.2 · Xếp hạng trên cặp chưa gặp khi cố định loại bằng chứng

So TDRC một nhãn với checkpoint DHGCMDA đã khóa trên năm fold. Ở mỗi fold, chỉ giữ các bộ ba dương và âm mà cặp miRNA–bệnh chưa có bất kỳ loại liên kết dương nào trong tập fit. Còn tổng cộng 7.534 bộ ba dương ngoài fold. Điểm DHGCMDA đọc từ checkpoint lưu. Kho TDRC một nhãn trước đó chỉ lưu hash của tensor dự đoán và chỉ số từng lượt. Đã tính lại tensor cho từng fold và xác minh SHA-256 khớp cả năm.

| Hai bộ ba đem so, dùng bộ âm TDRC | Tỷ lệ phép so | AUC TDRC một nhãn | AUC DHGCMDA | Đóng góp vào hiệu AUC chung |
|---|---:|---:|---:|---:|
| Dương và âm cùng loại | 19,91% | 0,83074 | 0,81435 | +0,00326 |
| Dương và âm khác loại | 80,09% | 0,85615 | 0,80547 | +0,04060 |
| Tất cả | 100% | 0,85109 | 0,80722 | +0,04387 |

AUC trong mỗi hàng là xác suất dương xếp trên âm thuộc nhóm đó, với nửa điểm khi hòa. Cột cuối lấy hiệu điểm thắng của nhóm chia cho tổng số phép so của lượt, rồi lấy trung bình mười lượt và năm fold. Tổng 25 ô theo loại khôi phục AUC từng mô hình của tất cả các lượt gốc, sai số dưới 10⁻¹². Ở lượt đầu từng fold và bộ âm, đếm độc lập toàn bộ phép so dương–âm cùng loại cũng khớp cả năm ô đường chéo.

**Cùng loại.** Hiệu AUC có điều kiện +0,01639 nghiêng về TDRC ở cả năm fold. Khi cho mỗi loại trọng số bằng nhau, hai AUC là 0,83951 và 0,82663. Có khác biệt giữa các loại. TDRC cao hơn 0,04615 ở tissue, trong khi DHGCMDA cao hơn 0,01742 ở circulation. Các số theo loại dùng mẫu số riêng của từng ô.

**Khác loại.** Các phép so này đóng góp 92,56% phần chênh ròng trên bộ âm TDRC và 92,39% trên bộ âm R4. Ô dương tissue so với âm epigenetics đóng góp nhiều nhất, +0,01245 AUC trên bộ âm TDRC. Sau khi loại thêm khỏi bộ âm TDRC mọi cặp DHGCMDA đã dùng làm mẫu âm huấn luyện, chênh chung là +0,04786 và tỷ lệ từ khác loại là 92,99%. Diễn giải theo điểm dự đoán cũng có giới hạn. Nếu chỉ dùng đầu tồn tại của DHGCMDA, AUC trên bộ âm TDRC là 0,81438, so với 0,80722 khi nhân với điểm loại. Tỷ lệ 92,56% định vị các phép so đóng góp vào khoảng cách giữa hai mô hình.

**Kiểm tác động của thang điểm theo loại.** Với mỗi mô hình và mỗi fold, fit năm hàm hồi quy đẳng điệu trên các cặp validation chưa có liên kết dương trong fit. Khi hai giá trị sau hiệu chỉnh bằng nhau, dùng điểm ban đầu để giữ thứ tự trong từng loại. Loại mọi cặp đã dùng để hiệu chỉnh khỏi cả dương và âm test, còn 7.192 bộ ba dương. Cùng các ID này, trên bộ âm TDRC, AUC DHGCMDA tăng từ 0,80341 lên 0,85047 và TDRC từ 0,84861 lên 0,86247. Chênh giảm từ 0,04520 xuống 0,01200. Trên bộ âm R4, chênh còn 0,01207. TDRC vẫn cao hơn sau hiệu chỉnh ở cả năm fold trên cả hai bộ âm. Đây là phép kiểm độ nhạy của xếp hạng trên quần thể đã lọc. Giữ kết quả năm fold theo cách chấm ban đầu cho hàng Bảng 4.

**Quyết định.** Đã trả lời được hai câu hỏi riêng. Lợi thế TDRC trên cặp chưa gặp còn tồn tại khi chỉ so cùng loại. Việc đặt điểm các loại lên thang chung bằng validation thu hẹp đáng kể phần chênh tổng thể. Các kết quả này chưa xác định được tác giả đã dùng cách gộp điểm nào. Nếu tiếp tục truy phần cùng loại, ưu tiên kiểm xem chênh ở tissue còn tồn tại khi giữ cố định cả bệnh của dương và âm, đồng thời công bố số dương và số bệnh có đủ đối chứng. Phép kiểm đó phân biệt xếp hạng miRNA trong một bệnh với khác biệt điểm giữa các bệnh.

Tái tính bằng `python -B paper_repro/check_v32_unseen_type_auc.py` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. [Kết quả từng fold, từng lượt và 25 ô theo loại](../paper_repro/evidence/table4-v32/unseen-scalar-type-auc.json)

## Bảng 4 v3.2 · Xếp miRNA trong cùng bệnh, riêng loại tissue

Trên 2.678 bộ ba dương tissue ngoài fold thuộc 209 bệnh, chênh AUC TDRC một nhãn trừ bản chuyển DHGCMDA là +0,04615 nếu cho phép so mọi bệnh. Khi giữ cùng bệnh của dương và âm, chênh còn +0,01151 với trọng số theo số phép so và −0,00136 với trọng số bằng nhau cho từng bệnh đủ đối chứng. Phép thử dùng nguyên điểm, ID và quy tắc lọc cặp chưa có liên kết dương trong fit của lượt trước.

| Cách chấm trên bộ âm TDRC | TDRC một nhãn | DHGCMDA | Hiệu AUC |
|---|---:|---:|---:|
| Mọi phép so tissue dương với tissue chưa ghi nhận | 0,83067 | 0,78452 | +0,04615 |
| Dương và âm khác bệnh | 0,83108 | 0,78481 | +0,04626 |
| Cùng bệnh, mỗi phép so có cùng trọng số | 0,70711 | 0,69560 | +0,01151 |
| Cùng bệnh, mỗi bệnh đủ đối chứng có cùng trọng số | 0,70588 | 0,70724 | −0,00136 |

Mỗi lượt, đếm đủ các phép so có tính hòa giữa hai nhóm miRNA. Để tính AUC cho một bệnh cần ít nhất một miRNA dương và một miRNA đối chứng cho loại tissue. Sau đó lấy trung bình đều mười lượt trong fold và đều năm fold. Các phép so cùng bệnh chỉ chiếm 0,332% số phép so của thiết kế lấy mẫu TDRC. Đóng góp của chúng vào chênh AUC chung là +0,00004, của các phép so khác bệnh là +0,04611. Phân rã này mô tả mẫu số của chỉ số và chưa xác định nguyên nhân tạo ra thứ hạng giữa các bệnh.

**Độ phủ và độ nhạy.** Một lượt TDRC trung bình có đối chứng cùng bệnh cho 407,2/535,6 dương tissue (76,0%) và 117,2/147,6 bệnh có dương. Với R4, tỷ lệ dương có đối chứng là 74,4%. Chênh AUC cùng bệnh theo số phép so dương ở 4/5 fold trên bộ âm TDRC và 3/5 trên R4. Trên R4, chênh trung bình là +0,00836 theo số phép so, −0,00283 khi cho mỗi bệnh cùng trọng số. Sau khi loại thêm khỏi bộ âm TDRC các cặp đã dùng làm âm huấn luyện, hai hiệu là +0,00532 và −0,00170.

Gộp mười lượt âm trong từng fold, khử trùng bộ ba âm rồi chấm lại. Cả hai bộ âm đều có đối chứng cho đủ 2.678 dương thuộc 209 bệnh qua năm fold. Bảng sau ghi chênh AUC trong cùng bệnh trên tập gộp. Khoảng 95% lấy từ 5.000 lần bootstrap theo ID bệnh, seed 1234, dùng cùng trọng số lấy mẫu cho bệnh đó ở cả hai mô hình và mọi fold. Khoảng này đo độ nhạy với thành phần bệnh khi giữ cố định fold, dự đoán và tập đối chứng.

| Bộ âm gộp | Theo số phép so, hiệu [khoảng 95%] | Đều theo bệnh trong fold, hiệu [khoảng 95%] |
|---|---:|---:|
| TDRC | +0,01231 [+0,00145; +0,02294] | +0,00188 [−0,01278; +0,01584] |
| R4 | +0,00795 [−0,00186; +0,01700] | −0,00319 [−0,01791; +0,01055] |

**Quyết định.** Có một lợi thế nhỏ cho TDRC theo số phép so trong cùng bệnh trên bộ âm TDRC. Khi cho từng bệnh trọng số bằng nhau, độ lớn và chiều của chênh lệch phụ thuộc cách lấy mẫu. Vì vậy AUC gộp tissue của Bảng 4 chưa đủ căn cứ để kết luận TDRC xếp miRNA tốt hơn cho một bệnh điển hình. Khép phép kiểm tissue tại đây. Các kết quả theo bệnh bổ sung cách diễn giải Bảng 4; việc xác nhận giao thức công bố vẫn cần bằng chứng trực tiếp về fold, điểm và cách chấm của tác giả.

AUC gộp từng lượt khớp phép tính ROC độc lập, và hiệu AUC của ô tissue–tissue khớp kết quả đã lưu ở từng fold cho cả ba bộ âm. Tensor TDRC tính lại khớp SHA-256 đã khóa. Chạy `python -B paper_repro/check_v32_tissue_by_disease.py` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. [Kết quả từng fold, lượt và bệnh](../paper_repro/evidence/table4-v32/unseen-tissue-by-disease.json)

## Bảng 4 v3.2 · Lịch cập nhật cạnh HGT trong phản hồi tác giả và trong mã phát hành

**Truy hiện vật, 12/12/2026.** Đã đọc trực tiếp phản hồi bảy trang ngày 09/03/2026 từ trang phản biện. Trong trả lời phản biện 1 mục 4 và phản biện 3 mục 2, tác giả mô tả tái tạo cạnh sau mỗi năm epoch và ngưỡng tương đồng 0,5. Trả lời phản biện 2 mục 4 nhắc Bảng 4 và 5 của bản nộp trong ngữ cảnh các ca bệnh. Khi truy kết quả CV-triplet nên dùng tên thí nghiệm và chú thích bảng của đúng phiên bản để tránh nhầm số bảng. Phản hồi cung cấp thông tin phương pháp; lần này đọc được nội dung qua trình đọc web nhưng chưa kiểm lại hash của tệp PDF bằng byte trên máy. [Trang phản biện](https://link.springer.com/article/10.1186/s12859-026-06436-w/peer-review) · [Phản hồi của tác giả](https://static-content.springer.com/openpeerreview/art%3A10.1186%2Fs12859-026-06436-w/12859_2026_6436_AuthorComment_V1.pdf)

Bản XML xuất bản, SHA-256 `fa62d5bf8d2f8566083ee42f43554c204ab6f4dbd1c9530a571839df9acc75a9`, mục Sec12 mô tả cập nhật riêng cạnh tương đồng trong đồ thị dị thể, giữ cạnh liên kết và còn dựng lại siêu đồ thị KNN từ ma trận tái dựng. Bảng Tab4 có bảy hàng dữ liệu mô hình. Gói PMC13169815.1 liệt kê chín đối tượng gồm năm hình và bốn bản biểu diễn bài báo; XML không có phần tử supplementary-material. Kho GitHub bài báo dẫn tới có một commit gốc, 33 tệp ở cây phát hành. API công khai tại thời điểm kiểm chỉ trả một hoạt động tạo nhánh main, không có fork được GitHub ghi nhận, bản phát hành, pull request hoặc artifact Actions. Trong các nguồn này chưa tìm thấy bộ ba dương/âm và điểm gắn ID của một fold công bố. [XML PMC](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.xml) · [Hoạt động trên kho tác giả](https://github.com/CDMBlab/DHGCMDA/activity)

**Kiểm trên đường chạy thật.** Trainer của release dựng đồ thị ban đầu rồi xét sai số MSE của ma trận tái dựng, ngưỡng 0,01, để quyết định thời điểm dựng lại cạnh HGT. Khi dựng, mã lọc cạnh tương đồng bằng ngưỡng 0,5. Đây là hai ngưỡng cho hai thao tác khác nhau. Tới checkpoint do validation chọn, năm fold lần lượt ghi nhận các lần dựng lại tại {2, 7}, {2, 6, 10, 14, 18}, {2, 7}, {2, 7} và {2, 8}. Bốn siêu đồ thị KNN được tạo khi khởi tạo và truyền lại qua các epoch trên đường chạy này. [Trainer đã khóa phiên bản](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/main_experiments_hetero1.py)

**Đối chứng một fold.** Chỉ thay điều kiện dựng lại cạnh HGT trong bản chuyển chạy ở thư mục tạm. Chọn epoch 5, 10, 15, 20, 25, 30; thao tác nằm sau lượt forward của epoch theo vị trí trong mã phát hành. Hai mốc chấm 10 và 30 đã dùng cho các đối chứng trước. Giữ nguyên siêu đồ thị KNN đầu vào, do mục đích là đo riêng tác động của lịch HGT. Hai lượt dùng cùng seed 1234, nhãn HMDD, 6.731 cặp dương fit, 67.310 cặp âm fit, ID validation và test. Ngưỡng F1 lấy trên validation cho từng lượt và epoch.

| Epoch, lịch HGT | AUC | AUPR | F1 trên ngưỡng validation |
|---|---:|---:|---:|
| 10, release theo MSE | 0,83047 | 0,83130 | 0,74408 |
| 10, sau mỗi 5 epoch | 0,83414 | 0,83217 | 0,74402 |
| 30, release theo MSE | 0,83174 | 0,80308 | 0,75051 |
| 30, sau mỗi 5 epoch | 0,83890 | 0,80890 | 0,76605 |

Bảng dùng mười lượt âm TDRC. Ở epoch 10, hiệu AUC là +0,00368 và hiệu F1 là −0,00005. Ở epoch 30, hiệu AUC là +0,00716 và hiệu F1 là +0,01555. Trên bộ âm R4, hiệu AUC ở hai mốc lần lượt là +0,00351 và +0,00720. Chấm lại từ điểm theo ID khớp AUC, AUPR và F1 từng cấu hình ở cả hai mốc trên hai bộ âm trong sai số 10⁻¹². Hash bốn đầu vào KNN, ma trận mục tiêu, tập âm fit, split và số tham số khớp đối chứng.

**Quyết định.** Lịch cập nhật ghi trong bài có ảnh hưởng đo được trên fold 0, phụ thuộc epoch và chỉ số. Giữ kết quả chính năm fold của release. Pilot cho bằng chứng về một thao tác cụ thể trong mục Sec12. Để đánh giá khả năng lặp lại, đối chứng hợp lý kế tiếp là giữ nguyên hai mốc và chạy cùng phép thay lịch trên bốn fold còn lại. Việc tái dựng KNN là một câu hỏi độc lập, còn thiếu quy tắc phân phối hai ma trận tái dựng cho bốn view của triển khai. Để nhận một hiện vật là fold của lần công bố, vẫn cần nguồn có phiên bản, danh sách bộ ba dương/âm và điểm tương ứng, cùng quy tắc tính AUPR và ngưỡng F1 để chấm lại.

Chạy `python -B paper_repro/check_v32_native_triplet.py --fixed-hgt` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. [Kết quả và dấu vết cập nhật](../paper_repro/evidence/table4-v32/native-hgt-five-fold0.json) · [Điểm dự đoán của hai mốc](../paper_repro/evidence/table4-v32/native-hgt-five-fold0.npz)

## Bảng 4 v3.2 · Kiểm lịch HGT mỗi năm epoch trên bốn fold còn lại

Câu hỏi là liệu chênh lệch ở fold 0 có lặp lại khi chỉ đổi lịch dựng lại cạnh tương đồng HGT. Trước khi chạy fold 1–4, đã cố định hai thời điểm đánh giá (epoch 10 và 30), giữ nguyên bốn siêu đồ thị KNN và tách riêng trung bình bốn fold này khỏi kết quả gồm cả pilot. Lịch gốc dùng ngưỡng MSE của ma trận tái dựng. Lịch đối chứng dựng lại cạnh tại cuối lượt forward của các epoch 5, 10, 15, 20, 25 và 30. Cả hai điều kiện dùng ngưỡng cạnh 0,5.

Trong từng fold, đối chiếu seed, bộ ba và nhãn fit, ID âm fit, bốn đầu vào KNN, mã mô hình, cấu hình và số tham số. Cả hai điều kiện được chấm trên cùng các ID ngoài fold. Mỗi epoch, mỗi điều kiện lấy ngưỡng F1 từ validation của chính nó. Tính AUC, AUPR và F1 từ các tệp điểm, lấy trung bình mười lượt âm trong mỗi fold rồi trung bình đều các fold. Hai bộ mẫu âm dùng cùng các dương test. Mười lượt trong một fold không phải mười lần huấn luyện độc lập.

| Trung bình trên bộ âm TDRC | Epoch | AUC | AUPR | F1 |
|---|---:|---:|---:|---:|
| Năm fold, lịch phát hành | 10 | 0,84415 | 0,83796 | 0,76605 |
| Năm fold, lịch mỗi 5 epoch | 10 | 0,84764 | 0,83801 | 0,76843 |
| Năm fold, lịch phát hành | 30 | 0,82991 | 0,80174 | 0,76098 |
| Năm fold, lịch mỗi 5 epoch | 30 | 0,83619 | 0,80780 | 0,77001 |

Trên riêng bốn fold bổ sung, lịch định kỳ tăng AUC trung bình 0,00344 ở epoch 10 và 0,00606 ở epoch 30 trên bộ âm TDRC. Ở epoch 10, AUPR trung bình giảm nhẹ 0,00015 trên bốn fold này. Ở epoch 30, cả AUC, AUPR và F1 đều tăng trong từng fold trên cả hai bộ âm. Gộp đủ năm fold, tại epoch 30 hiệu AUC/AUPR/F1 là +0,00628 / +0,00605 / +0,00903 trên bộ âm TDRC và +0,00637 / +0,00620 / +0,00943 trên R4. Chênh lệch dương tại epoch 30 so hai lịch ở cùng thời điểm. AUC và AUPR tuyệt đối của lịch định kỳ tại epoch 30 vẫn thấp hơn tại epoch 10.

**Kiểm chứng.** Các fold phủ đủ 11.748 bộ ba dương test phân biệt. Riêng fold 1 đã lưu epoch 20 do validation chọn, nên chạy lại 30 epoch lịch gốc để lấy đối chứng epoch 10. Điểm epoch 30 khớp từng phần tử với kho gốc; lịch dựng cạnh và AUPR validation tại cả ba mốc cũng khớp. Chấm lại hai lịch bằng cùng ID và ngưỡng validation khôi phục toàn bộ chỉ số của hai mốc trên cả hai bộ âm trong sai số 10⁻¹².

**Quyết định.** Có đủ bằng chứng để ghi nhận lịch cập nhật cạnh HGT là một khác biệt giao thức có ảnh hưởng nhất quán đến AUC trong năm fold này. Với lịch định kỳ ở epoch 10, ba chỉ số trung bình trên bộ âm TDRC nằm trong dung sai tuyệt đối 0,1 của Bảng 4 (AUC 0,9181, AUPR 0,9271, F1 0,8674). F1 cách số công bố khoảng 0,09897. Đây là đối chứng ở epoch cố định và trên một phân hoạch độc lập. Hàng chính dùng checkpoint chọn theo validation vẫn được giữ riêng. Cần làm rõ cách cập nhật bốn siêu đồ thị KNN từ hai ma trận tái dựng trước khi diễn giải đầy đủ mục cập nhật đồ thị trong paper.

Chạy từng fold bằng `python -B paper_repro/check_v32_native_triplet.py --fixed-hgt --fold N`; đối chứng bổ sung dùng `--release-snapshots --fold 1`. Chấm lại bằng `python -B paper_repro/check_v32_hgt_cadence.py`, với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. [Bảng kết quả từng fold và trung bình riêng bốn fold bổ sung](../paper_repro/evidence/table4-v32/native-hgt-five-cv.json)

## Bảng 4 v3.2 · Hai ma trận tái dựng được dùng cho bốn siêu đồ thị KNN như thế nào?

**Thông tin xác định được.** Các phương trình 1–4 mô tả bốn siêu đồ thị ban đầu và dùng cosine giữa các hàng đặc trưng ghép từ tương đồng và liên kết. Phương trình 19–21 nhận embedding đã hợp nhất, cho một ma trận tái dựng phía miRNA và một phía bệnh. Mục cập nhật đồ thị yêu cầu dựng lại KNN từ các ma trận mới. Phần này chưa chỉ rõ có ghép lại ma trận liên kết ở bước cập nhật hay cách phân phối kết quả cho hai view cùng phía. Ngưỡng 0,5 ở phương trình 30–31 áp dụng cho cạnh tương đồng trong đồ thị HGT. [Phương pháp trong bản xuất bản](https://link.springer.com/article/10.1186/s12859-026-06436-w)

**Bằng chứng từ triển khai.** Trong mã phát hành, bốn ma trận lan truyền KNN được dựng trước vòng huấn luyện bằng khoảng cách Euclid. Khi K=13, hàm chọn đủ 13 thành viên kể cả tâm. Decoder huấn luyện cho hai ma trận từ embedding hợp nhất và tính loss so với view chức năng miRNA và view ngữ nghĩa bệnh. Ở chế độ đánh giá decoder trả ma trận đơn vị. Vì vậy đối chứng phải lấy ma trận tái dựng từ forward huấn luyện thật. Bản R4 độc lập đã có một lựa chọn cụ thể: chuẩn hóa min–max, ghép với liên kết, dùng cosine, rồi gán chung đồ thị mới cho hai view cùng phía. Đây là tiền lệ của bản tái lập độc lập. [Mã phát hành](https://github.com/CDMBlab/DHGCMDA/tree/06f9ba3eed92e334d9a2b8003fc06d83596e5614) · [Mã R4](../faithful_repro/code/faithful_r4.py)

**Đối chứng tại trạng thái cố định.** Dùng fold 0 seed 1234, với lịch HGT mỗi năm epoch đã kiểm. Lấy hai ma trận tái dựng từ forward huấn luyện epoch 10, dùng trọng số sau bước tối ưu epoch 10 và cùng đồ thị HGT cho tất cả phép đánh giá. So ba cách tính láng giềng: lấy trực tiếp 13 giá trị cao nhất ngoài đường chéo của ma trận tái dựng, lấy cosine giữa các hàng của ma trận đó, và lấy cosine sau khi ghép mỗi hàng với hàng nhãn scalar phía fit (chuyển vị cho bệnh). Giữ giá trị tái dựng của decoder trong cả ba cách. Mỗi cách thêm tâm thành thành viên thứ 14. Khi hòa tại biên, chọn ID nhỏ hơn. Thử dùng chung đồ thị mới cho hai view hoặc chỉ thay view thứ hai tương ứng với mục tiêu loss tái dựng. Phép thử chỉ đọc điểm validation. Mọi so sánh giữa các cách dựng mới dùng cùng số láng giềng; so với đồ thị release ban đầu còn khác quy ước đếm tâm.

| Hai cách tính được so | Láng giềng chung trung bình trên 13, miRNA | Láng giềng chung trung bình trên 13, bệnh |
|---|---:|---:|
| Điểm tương đồng trực tiếp và cosine giữa các hàng | 5,98 | 6,27 |
| Điểm tương đồng trực tiếp và cosine sau ghép liên kết | 1,89 | 2,19 |
| Cosine giữa các hàng và cosine sau ghép liên kết | 1,44 | 1,82 |

Với cặp cách đọc ở hàng thứ hai, không một tâm nào trong 411 miRNA và 271 bệnh giữ nguyên đủ 13 láng giềng. Không có hòa ở biên chọn láng giềng cho bất kỳ cách nào trên hai ma trận tại thời điểm này.

| KNN đem đánh giá tại cùng trạng thái | AUC nếu thay cả hai view mỗi phía | AUC nếu chỉ thay view thứ hai | AUPR nếu thay cả hai | AUPR nếu chỉ thay view thứ hai |
|---|---:|---:|---:|---:|
| Giữ đồ thị ban đầu (đối chứng chung) | 0,84424 | 0,84424 | 0,85680 | 0,85680 |
| Dùng điểm tương đồng trực tiếp | 0,85802 | 0,85145 | 0,86136 | 0,85961 |
| Cosine giữa các hàng tái dựng | 0,86634 | 0,85448 | 0,86862 | 0,86175 |
| Cosine sau ghép liên kết fit | 0,84603 | 0,85153 | 0,85714 | 0,86072 |

**Kiểm chứng và quyết định.** Có 940 bộ ba dương và 940 bộ ba chưa ghi nhận trên validation. Dựng lại bốn ma trận lan truyền gốc bằng mã KNN release cho kết quả khớp từng phần tử. Chạy forward đối chứng trước và sau sáu phép thay đồ thị cho cùng điểm liên hợp như bản lưu. Khi tiếp tục quỹ đạo huấn luyện gốc, cả sáu đầu điểm ở epoch 10 và 30 khớp từng phần tử với hiện vật lịch HGT cố định. Tác động quan sát được là tác động tức thời của thay đồ thị ở một bộ trọng số và một fold. Các giá trị validation chưa xác định giao thức của tác giả hoặc hiệu quả khi huấn luyện xuyên suốt.

Cách diễn giải có căn cứ để thử tiếp là bám theo phép ghép ở phương trình 1–2 và cosine ở phần dựng KNN, rồi dùng chung một đồ thị mới mỗi phía. Ghi rõ giả định dùng đặc trưng liên kết scalar của bản chuyển và một ma trận tái dựng cho hai view. Nên đối chiếu với lịch HGT đã khóa trên fold 0 ở epoch 10 và 30 khi thực sự cập nhật trong huấn luyện, đồng thời xác nhận epoch mà KNN mới lần đầu đi vào forward. Ưu tiên này dựa trên mô tả toán học và tiền lệ R4. Chỉ số tại một checkpoint chưa đủ để chọn cách dựng cho Bảng 4 chính.

Tái tính bằng `python -B paper_repro/check_v32_knn_interpretations.py` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. [Ma trận đối chiếu láng giềng, hash và số đo validation](../paper_repro/evidence/table4-v32/native-knn-interpretations-fold0.json)

## Bảng 4 v3.2 · Dựng lại KNN trong huấn luyện trên fold 0

**Câu hỏi.** Khi đồ thị HGT đã được cập nhật mỗi năm epoch, việc dựng lại cả siêu đồ thị KNN theo cách đọc đã chọn ở lượt trước làm thay đổi kết quả thế nào? So cùng fold 0, seed 1234, cùng các ID fit, validation, test và cùng bốn đồ thị khởi tạo. Ở nhánh thử nghiệm, mỗi năm epoch lấy hai ma trận tái dựng từ lượt forward huấn luyện. Ghép từng hàng tái dựng với hàng liên kết scalar trong fit (chuyển vị cho bệnh), lấy cosine giữa các hàng, chọn 13 nút khác tâm rồi thêm tâm. Khi hòa chọn ID nhỏ hơn. Mỗi phía dùng chung đồ thị mới cho hai view. Giữ thang điểm của decoder. Quy tắc này đã được chọn trước khi chấm test, dựa trên phương trình ghép đặc trưng và tiền lệ của R4.

**Đơn vị so sánh.** Cả hai nhánh giữ lịch HGT 5 epoch và cùng quy tắc tính loss. Các cạnh HGT kể từ lúc hai quỹ đạo tách nhau có thể khác do mỗi nhánh có embedding và ma trận tái dựng riêng. Việc thay KNN bao gồm đổi metric dựng đồ thị, đổi quy ước đếm tâm (từ 13 thành viên kể cả tâm sang 13 láng giềng cộng tâm) và chia sẻ đồ thị giữa hai view. Phép so đo tác động tổng hợp của quy tắc cập nhật đã chọn. Hai mốc 10 và 30 đều đánh giá sau bước optimizer, dùng HGT và KNN vừa dựng tại mốc đó. Điểm gộp là tích của điểm tồn tại và điểm loại. Ngưỡng F1 được chọn trên validation riêng cho từng điều kiện.

| Epoch, bộ âm TDRC | KNN trong huấn luyện và đánh giá | AUC | AUPR | F1 |
|---|---|---:|---:|---:|
| 10 | Giữ KNN khởi tạo | 0,83414 | 0,83217 | 0,74402 |
| 10 | Dựng lại KNN mỗi 5 epoch | 0,83922 | 0,83519 | 0,74988 |
| 30 | Giữ KNN khởi tạo | 0,83890 | 0,80890 | 0,76605 |
| 30 | Dựng lại KNN mỗi 5 epoch | 0,84536 | 0,80928 | 0,77636 |

Đã xác nhận lượt forward huấn luyện 1–5 dùng đúng bốn đồ thị khởi tạo. Đồ thị dựng sau forward epoch 5 đi vào huấn luyện từ epoch 6 đến 10. Tương tự, các lần dựng ở epoch 10, 15, 20 và 25 lần đầu vào forward huấn luyện ở 11, 16, 21 và 26. Đồ thị ở epoch 30 chỉ dùng để đánh giá trong lần chạy kết thúc tại mốc đó. Ở cả sáu lần dựng đều không có tâm nào hòa điểm tại biên chọn láng giềng. Hai nhánh chấm chung 2.350 bộ ba dương test và mười lượt âm cho mỗi bộ lấy mẫu. Trên bộ âm R4, hiệu AUC/AUPR/F1 lần lượt là +0,00461 / +0,00263 / +0,00514 ở epoch 10 và +0,00762 / +0,00193 / +0,01214 ở epoch 30.

**Huấn luyện và suy luận.** Chấm lại trọng số của nhánh có cập nhật, giữ cùng đồ thị HGT và trạng thái ngẫu nhiên, chỉ trả bốn đối số KNN về đồ thị khởi tạo khi suy luận. Trên bộ âm TDRC, AUC khi đó là 0,83788 ở epoch 10 và 0,83420 ở epoch 30. Việc dùng KNN mới thay cho KNN khởi tạo lúc suy luận làm tăng AUC tương ứng 0,00134 và 0,01116. Ở epoch 30, khi cùng chấm bằng KNN khởi tạo, nhánh đã cập nhật trong huấn luyện thấp hơn đối chứng 0,00470. Hai hiệu −0,00470 và +0,01116 cộng thành +0,00646 của phép so tổng. Dấu của hai hiệu tương ứng cũng giữ trên bộ âm R4. Phần còn lại khi dùng chung KNN khởi tạo bao gồm cả thay đổi trọng số và HGT dọc theo quỹ đạo huấn luyện.

**Kiểm chứng và quyết định.** Hai lượt chạy cho cùng ID, cùng từng phần tử của sáu đầu điểm ở epoch 10 và 30 và cùng dấu vết sáu lần cập nhật. Chấm lại điểm trên hai bộ âm khớp các chỉ số gốc trong sai số 10⁻¹². Kết quả ủng hộ việc thử chính quy tắc đã khóa trên bốn fold còn lại, giữ hai mốc và phép đổi KNN khi suy luận. Điểm của một fold chưa đủ để thay số năm fold của Bảng 4 hoặc xác nhận quy tắc tác giả đã dùng. Mức tăng AUPR tại epoch 30 chỉ là 0,00038 trên bộ âm TDRC.

Chạy `python -B paper_repro/check_v32_knn_training.py` với `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `OMP_NUM_THREADS=1`. Chấm lại từ tệp điểm bằng `--score-only`. [Kết quả đối chứng](../paper_repro/evidence/table4-v32/native-knn-five-fold0-comparison.json) · [Dấu vết dựng và sử dụng KNN](../paper_repro/evidence/table4-v32/native-knn-five-fold0.json)

## Bảng 4 v3.2 · Đối chứng cập nhật KNN trên năm fold

Cố định quy tắc đã thử ở fold 0 rồi chạy các fold 1–4, seed huấn luyện lần lượt 1235–1238. Hai nhánh đều dùng lịch dựng cạnh HGT mỗi 5 epoch. Nhánh đối chứng giữ bốn siêu đồ thị KNN khởi tạo. Nhánh thử nghiệm dùng hai ma trận tái dựng ở từng mốc, ghép thêm nhãn scalar trong fit, chọn 13 láng giềng bằng cosine rồi thêm tâm. Hai view cùng phía dùng chung đồ thị mới. Cách ghép, số láng giềng và cách phân phối cho các view là những giả định của bản tái lập độc lập.

Mỗi nhánh dùng cùng split, seed, nhãn, bốn đầu vào KNN ban đầu và tập âm huấn luyện trong từng fold. Chấm hai mốc cố định 10 và 30 trên hai bộ âm đã khóa. Từng điều kiện dùng ngưỡng F1 do validation của chính điều kiện đó chọn. Để tách tác động lúc suy luận, chấm cùng trọng số và HGT của nhánh đã cập nhật KNN thêm một lần với bốn đồ thị KNN khởi tạo. Hiệu AUC giữa hai lượt chấm này đo riêng tác động tức thời của việc đổi KNN cho checkpoint đó. Phần chênh còn lại khi cả hai nhánh cùng suy luận bằng đồ thị khởi tạo bao gồm mọi thay đổi của trọng số và HGT trong quá trình học.

Trên năm fold, 11.748 bộ ba dương xuất hiện đúng một lần trong test. Chấm lại từ tệp dự đoán đã đối chiếu SHA-256 cho kết quả khớp số lưu của cả hai nhánh ở cả hai mốc. Bảng dưới lấy trung bình 10 lượt lấy mẫu âm TDRC trong mỗi fold, sau đó lấy trung bình năm fold với trọng số bằng nhau.

| Epoch | KNN trong huấn luyện | KNN lúc suy luận | AUC | AUPR | F1 (ngưỡng validation) |
|---:|---|---|---:|---:|---:|
| 10 | Khởi tạo | Khởi tạo | 0,84764 | 0,83801 | 0,76843 |
| 10 | Cập nhật | Khởi tạo | 0,84849 | 0,84103 | 0,76456 |
| 10 | Cập nhật | Cập nhật | 0,85150 | 0,84132 | 0,77586 |
| 30 | Khởi tạo | Khởi tạo | 0,83619 | 0,80780 | 0,77001 |
| 30 | Cập nhật | Khởi tạo | 0,82988 | 0,80614 | 0,76151 |
| 30 | Cập nhật | Cập nhật | 0,84059 | 0,80689 | 0,77920 |

**Kiểm tra trên bốn fold sau pilot.** Ở epoch 30, giữ nguyên checkpoint rồi đổi KNN khi suy luận làm AUC tăng trên cả bốn fold, lần lượt +0,00979, +0,01162, +0,01015 và +0,01083. Khi cả hai nhánh đều suy luận bằng KNN khởi tạo, nhánh đã huấn luyện với cập nhật KNN có AUC thấp hơn trên cả bốn fold, trung bình −0,00672. Tính chung thay đổi ở cả huấn luyện và suy luận, AUC tăng +0,00388, F1 tăng +0,00891, AUPR giảm −0,00123. Bộ âm R4 cho cùng chiều của cả ba chênh lệch trung bình. Hai bộ âm dùng cùng bộ ba dương và checkpoint. Ở epoch 10, đổi KNN khi suy luận làm AUC tăng trên 3/4 fold mới ở cả hai bộ âm, riêng fold 2 giảm.

**Liên hệ Bảng 4 và quyết định.** Tại epoch 10 trên bộ âm TDRC, nhánh cập nhật còn thấp hơn bài báo 0,06660 AUC, 0,08578 AUPR và 0,09154 F1. Cả ba chênh lệch đều trong dung sai tuyệt đối 0,1 đã chấp nhận. Tại epoch 30, chênh AUPR là 0,12021. Đây là hai mốc chẩn đoán cố định. Kết quả chính chọn checkpoint bằng validation và trạng thái tái hiện một phần vẫn được ghi ở mục đối chiếu kiến trúc phát hành trên năm fold. Đối chứng mới cho thấy tác động của đồ thị khi suy luận lặp lại rõ ở epoch 30. Phép so hiện tại gộp việc chuyển từ bốn KNN khởi tạo sang hai KNN dùng chung với việc làm mới láng giềng theo từng ma trận tái dựng. Để phân biệt, phép thử kế tiếp trên fold 0 là giữ nguyên KNN dựng ở epoch 5 cho đến hết epoch 30, vẫn cập nhật HGT mỗi năm epoch. So với nhánh làm mới định kỳ ở hai mốc 10 và 30, cùng seed và scorer. Chênh lệch giữa hai nhánh sẽ đo tác động tổng hợp của các lần làm mới sau epoch 5 trong điều kiện này.

Chạy từng fold bằng `python -B paper_repro/check_v32_knn_training.py --fold N` (N từ 0 đến 4). Dùng `--summary` để chấm lại và kiểm độ phủ trực tiếp từ các tệp dự đoán. [Bảng tổng hợp và chênh lệch theo từng fold](../paper_repro/evidence/table4-v32/native-knn-five-cv.json)

## Bảng 4 v3.2 · Giữ KNN dựng ở epoch 5 hay làm mới định kỳ?

Hai nhánh có cùng lịch cập nhật HGT và cùng cách dựng KNN tại epoch 5. Từ epoch 10, nhánh đối chứng giữ nguyên các ma trận lan truyền KNN của epoch 5, nhánh còn lại tính lại láng giềng mỗi năm epoch. Mỗi fold dùng cùng seed, ID huấn luyện và chấm điểm, nhãn, cấu hình, phiên bản mã mô hình và bốn đồ thị khởi tạo giữa hai nhánh. Hai mốc so sánh cố định là 10 và 30. Chọn ngưỡng F1 trên validation riêng từng nhánh tại từng mốc. Từng chỉ số lấy trung bình mười lượt âm trong fold, sau đó lấy trung bình đều giữa các fold.

Ở epoch 10, các lượt forward huấn luyện của cả hai nhánh vừa dùng xong cùng KNN epoch 5. Kiểm cả ma trận tái dựng dùng cho lần cập nhật này và sáu kênh dự đoán khi suy luận bằng cùng KNN khởi tạo. Vì lần cập nhật thứ hai chỉ vừa xảy ra, chênh lệch điểm ở mốc này đo tác động tức thời khi dùng KNN epoch 10 thay cho KNN epoch 5. Đến epoch 30, các lần thay KNN cũng đã đi vào huấn luyện, nên phép so bao gồm thay đổi trong quỹ đạo học và HGT. Hai bộ âm TDRC và R4 dùng chung checkpoint và dương test.

Cả năm fold cho cùng hash ma trận KNN đầu tiên ở hai phía, cùng ma trận tái dựng đưa vào bước cập nhật epoch 10 và cùng sáu kênh dự đoán khi dùng KNN khởi tạo để suy luận tại epoch 10. Trong nhánh giữ cố định, hash ma trận lan truyền bằng hash ở epoch 5 suốt năm mốc tiếp theo. Nhánh định kỳ có hash khác epoch 5 ở cả hai phía tại từng mốc. Ghép ID test cho đúng 11.748 bộ ba dương, mỗi bộ ba một lần. Chấm lại tệp dự đoán kiểm được cả ba chỉ số trong sai số 10⁻¹².

| Epoch | Lịch KNN | AUC | AUPR | F1 tại ngưỡng validation |
|---:|---|---:|---:|---:|
| 10 | Giữ lần dựng ở epoch 5 | 0,84930 | 0,84021 | 0,77184 |
| 10 | Dựng lại mỗi 5 epoch | 0,85150 | 0,84132 | 0,77586 |
| 30 | Giữ lần dựng ở epoch 5 | 0,83642 | 0,80611 | 0,76974 |
| 30 | Dựng lại mỗi 5 epoch | 0,84059 | 0,80689 | 0,77920 |

Bảng dùng bộ âm TDRC. Ở epoch 10, thay KNN epoch 5 bằng KNN epoch 10 làm cả ba chỉ số tăng trên 4/5 fold với cả hai bộ âm. Fold 2 cho kết quả ngược chiều. Ở epoch 30, AUC và F1 tăng trên 5/5 fold ở cả hai bộ âm, AUPR tăng trên 2/5. Chênh AUC trung bình năm fold trên bộ âm TDRC là +0,00416, hiệu F1 là +0,00945. Riêng bốn fold chạy sau pilot, chênh AUC/AUPR/F1 ở mốc 30 là +0,00342 / −0,00006 / +0,00822 trên âm TDRC và +0,00311 / −0,00106 / +0,00788 trên âm R4. Hai tập âm đều chỉ cho AUPR tăng ở 1/4 fold này. Mức tăng AUPR ở pilot vì vậy không lặp lại nhất quán.

**Quyết định.** Các lần làm mới KNN sau epoch 5 góp phần vào mức tăng AUC và F1 ở mốc 30 trong bản tái lập. Kết quả mới tách được tác động đó khỏi việc đơn thuần chuyển sang đồ thị đầu tiên dùng chung giữa hai view. Mức tăng còn nhỏ so với khoảng cách đến số công bố. Ngay ở epoch 10, AUC trung bình của nhánh định kỳ là 0,85150, so với 0,86728 cho TDRC dùng cùng nhãn scalar và 0,91810 của hàng DHGCMDA trong Bảng 4. Giữ kết luận tái hiện một phần. Khép lại đối chứng tần suất KNN ở hai mốc này. Câu hỏi tiếp theo là liệu phần chênh AUC khi so nhánh cập nhật định kỳ với TDRC một nhãn còn tập trung ở các cặp miRNA–bệnh chưa gặp trong fit, như đã thấy với bản chuyển theo mã phát hành hay không. Có thể phân rã trên cùng dương và âm đã lưu ở cả hai mốc, giữ cùng trọng số nhóm trong fold.

Tái tính bằng `python -B paper_repro/check_v32_knn_training.py --hold-first --fold N` với N từ 0 đến 4 và ba biến số luồng như mục trước. Dùng `--hold-first --summary` để chấm và kiểm lại đủ năm fold. [Kết quả hai lịch KNN, toàn bộ và bốn fold sau pilot](../paper_repro/evidence/table4-v32/native-knn-hold-first-cv.json) · [TDRC dùng cùng nhãn scalar](../paper_repro/evidence/table4-v32/tdrc-scalar-fit-comparison.json)

## Bảng 4 v3.2 · Phần chênh AUC với TDRC sau khi cập nhật KNN nằm ở đâu?

So bản chuyển DHGCMDA cập nhật HGT và KNN mỗi 5 epoch với TDRC nhận cùng nhãn scalar trong fit. Đọc các điểm lưu của DHGCMDA và kết quả TDRC từng lượt âm từ phép đối chứng trên cùng ID. Trên mỗi fold, gọi một cặp miRNA–bệnh là đã gặp khi cặp có ít nhất một liên kết dương trong fit ở bất kỳ loại nào. Trong 11.748 bộ ba dương test, 4.214 thuộc cặp đã gặp và 7.534 thuộc cặp chưa gặp. Cách chia này xét lịch sử của cặp; từng miRNA hoặc bệnh vẫn có thể có mặt trong tập huấn luyện.

**Phân rã theo lịch sử cặp.** Trong từng lượt âm, giữ tất cả âm rồi chia dương thành hai nhóm. Nhân chênh AUC giữa hai mô hình ở mỗi nhóm với tỷ lệ dương của nhóm trong chính fold đó. Hai đóng góp cộng lại bằng chênh AUC chung trước khi lấy trung bình mười lượt rồi trung bình đều năm fold. Bảng dùng chiều TDRC một nhãn trừ DHGCMDA cập nhật KNN. Cột cuối là phép kiểm riêng khi lọc cả dương lẫn âm theo cặp chưa gặp.

| Bộ âm | Epoch | Đóng góp từ cặp dương đã gặp | Đóng góp từ cặp dương chưa gặp | Chênh AUC chung | Chênh khi cả dương và âm đều chưa gặp |
|---|---:|---:|---:|---:|---:|
| TDRC | 10 | −0,01331 | +0,02908 | +0,01577 | +0,03693 |
| TDRC | 30 | −0,01088 | +0,03757 | +0,02669 | +0,04804 |
| R4 | 10 | −0,01325 | +0,02978 | +0,01653 | +0,03773 |
| R4 | 30 | −0,01072 | +0,03804 | +0,02732 | +0,04851 |

Ở cả hai mốc và cả hai bộ âm, trên từng fold, DHGCMDA dẫn ở nhóm dương đã gặp và TDRC dẫn ở nhóm dương chưa gặp. Ví dụ ở epoch 10 trên bộ âm TDRC, AUC ở nhóm đã gặp là 0,94613 cho DHGCMDA và 0,90908 cho TDRC, còn ở nhóm chưa gặp là 0,79860 và 0,84389. Đối chiếu với nhánh giữ KNN epoch 5 cũng cho thấy việc cập nhật định kỳ tác động vào nhóm đang hụt điểm. Ở epoch 30, trong +0,00416 AUC mà DHGCMDA thu được trên bộ âm TDRC, +0,00385 đến từ nhóm dương chưa gặp. Chênh còn lại với TDRC trên nhóm này vẫn dương trong cả năm fold.

**Phân rã theo loại bằng chứng khi cả dương và âm đều chưa gặp.** Chia từng phép so điểm thành cùng loại hoặc khác loại và giữ trọng số theo số phép so trong từng lượt. Trên bộ âm TDRC, khoảng 80,09% phép so là khác loại. Ở epoch 10, phần khác loại đóng góp +0,03432 trong chênh +0,03693 (92,92%); phần cùng loại đóng góp +0,00261. Ở epoch 30, phần khác loại đóng góp +0,04990 và phần cùng loại −0,00187, cho chênh ròng +0,04804 trước khi làm tròn. Trên bộ âm R4, hai phần ở epoch 30 lần lượt là +0,05036 và −0,00184. Đóng góp được cân theo tần suất loại, nên dấu âm của tổng cùng loại ở epoch 30 chỉ cho biết lợi thế bình quân của DHGCMDA trên những phép so đó. Hai bộ âm dùng lại cùng dương test và checkpoint.

**Kiểm chứng và quyết định.** Đối chiếu hash kho điểm, nhãn fit, danh sách cặp, split, nguồn của bảng TDRC và độ phủ của test. Tái lập AUC từng checkpoint trong sai số 10⁻¹². Tổng các đóng góp khớp AUC ở từng lượt âm trong cùng sai số. Vị trí của chênh lệch gợi ý một phép kiểm trực tiếp trên điểm đã lưu: trên cùng ID cặp chưa gặp, so thứ hạng khi dùng đầu tồn tại riêng với thứ hạng khi nhân thêm xác suất loại. Giữ riêng phần cùng loại và khác loại, kiểm cả hai mốc trước khi quy phần hụt cho cách phối hợp hai đầu điểm. Giao thức chấm của lần công bố vẫn chưa xác định.

Tái tính bằng `python -B paper_repro/check_v32_knn_pair_history.py`. [Đóng góp và AUC từng nhóm theo fold](../paper_repro/evidence/table4-v32/native-knn-pair-history.json)

## Bảng 4 v3.2 · Đầu xác suất loại thay đổi thứ hạng trên cặp chưa gặp như thế nào?

Giữ nguyên năm checkpoint của nhánh cập nhật KNN định kỳ ở mỗi mốc 10 và 30, cùng 7.534 bộ ba dương và các lượt âm của phép phân rã trước. Cả cặp dương lẫn cặp âm đều chưa có liên kết dương trong fit. Với từng bộ ba, lấy điểm tồn tại của cặp rồi nhân với xác suất ứng với đúng tên loại. Đếm chuyển hạng của từng phép so dương–âm từ thua/hòa/thắng sang thua/hòa/thắng, tính nửa điểm khi hòa. Cột đóng góp cùng loại và khác loại đều chia cho tổng số phép so trong lượt. Lấy trung bình mười lượt trong fold rồi trung bình đều năm fold.

| Bộ âm | Epoch | AUC tồn tại | AUC tích hai đầu | Đóng góp cùng loại vào thay đổi | Đóng góp khác loại vào thay đổi | TDRC trừ AUC tồn tại |
|---|---:|---:|---:|---:|---:|---:|
| TDRC | 10 | 0,81779 | 0,81416 | −0,000006 | −0,003624 | +0,03330 |
| TDRC | 30 | 0,83977 | 0,80305 | +0,000134 | −0,036846 | +0,01132 |
| R4 | 10 | 0,81748 | 0,81382 | −0,000009 | −0,003650 | +0,03407 |
| R4 | 30 | 0,83985 | 0,80304 | +0,000113 | −0,036926 | +0,01170 |

Trên bộ âm TDRC, từ epoch 10 sang 30, điểm tồn tại xếp hạng tốt hơn còn tích hai đầu xếp hạng kém hơn. Ở epoch 30, phép nhân làm 4,58% phép so chuyển hạng bất lợi và 0,91% chuyển hạng có lợi. AUC giảm trên cả 5 fold ở cả hai bộ âm. Ở epoch 10, AUC giảm ở 4/5 fold. Nếu giữ nguyên checkpoint epoch 30 và chỉ dùng điểm tồn tại, chênh với TDRC giảm từ 0,04804 xuống 0,01132 trên bộ âm TDRC, tương đương 76,43% chênh ròng. Ở epoch 10, tỷ lệ chỉ là 9,83%. TDRC một nhãn vẫn dẫn đầu tồn tại ở từng fold, ở cả hai mốc và cả hai bộ âm. Điểm tồn tại gán cùng một giá trị cho mọi loại của một cặp, nên chỉ có vai trò đối chứng cho cách chấm bộ ba.

**Đối chứng thang điểm từng loại.** Tại mỗi fold và epoch, lấy trung bình vector năm xác suất trên các cặp validation chưa có liên kết dương trong fit. Mỗi cặp chỉ được tính một lần; tính cả năm kênh cho từng cặp, không dùng nhãn để ước lượng hệ số. Loại các cặp validation này khỏi cả dương và âm test, còn 7.192 bộ ba dương. Trên cùng tập con, chấm ba cách: đầu tồn tại, đầu tồn tại nhân hằng số của loại tương ứng, và tích hai đầu theo từng cặp.

| Bộ âm | Epoch | AUC tồn tại | AUC nhân hằng số theo loại | AUC nhân xác suất theo cặp |
|---|---:|---:|---:|---:|
| TDRC | 10 | 0,81432 | 0,81049 | 0,81070 |
| TDRC | 30 | 0,83675 | 0,79872 | 0,79979 |
| R4 | 10 | 0,81409 | 0,81027 | 0,81044 |
| R4 | 30 | 0,83691 | 0,79885 | 0,79978 |

Ở epoch 30 trên bộ âm TDRC, riêng chênh lệch giữa các hằng số theo loại đã tạo mức giảm 0,03803 AUC. Thay các hằng số bằng xác suất riêng của từng cặp lấy lại trung bình 0,00106. Bộ âm R4 cho mức giảm 0,03805 và lấy lại 0,00092. Đây là so sánh mức thay đổi AUC ròng; hai cách chấm vẫn có thể đổi thứ tự những phép so riêng lẻ khác nhau. Kênh epigenetics có xác suất trung bình validation cao nhất ở cả năm fold tại epoch 30 (0,284–0,314). Giá trị này mô tả đầu ra của mô hình, chưa xác định được nguyên nhân tạo ra thang điểm đó.

**Kiểm và quyết định.** Đã đối chiếu ID, thứ tự kênh theo tên loại, hash điểm và split. AUC tính từ bảng chuyển hạng khớp ROC AUC ở từng lượt và phần đóng góp cộng đúng trong sai số 10⁻¹². AUC tích hai đầu và chênh so với TDRC khớp kết quả lần trước ở từng fold. Giữ nguyên scorer dùng cho Bảng 4 và kết luận tái hiện một phần. Để truy nguồn chênh thang điểm, bước tiếp theo là kiểm tra cách gán trọng số và làm trơn nhãn theo tên loại trong loss đang thực thi. Dùng lại các đối chứng loss đã lưu khi chúng có cùng dữ liệu và cách gộp nhãn; ghi riêng mọi khác biệt về kiến trúc hoặc checkpoint trước khi diễn giải.

Tái tính bằng `python -B paper_repro/check_v32_knn_head_ranks.py`. [AUC, tỷ lệ chuyển hạng và năm hệ số từng fold](../paper_repro/evidence/table4-v32/native-knn-unseen-head-ranks.json)

## Bảng 4 v3.2 · Vì sao kênh epigenetics nhận xác suất cao khi dùng loss của bản phát hành?

**Đối chiếu mục tiêu.** Phương trình 33–34 trang 13 dùng nhãn từng loại nhận giá trị 0 hoặc 1, log xác suất dự đoán và trọng số theo số mẫu hiệu dụng. Phương trình này không có hệ số làm trơn nhãn. Bản chuyển mã phát hành dùng 5 xác suất sau softmax làm đầu vào cho cross entropy có trọng số, đặt ε=0,1 và lấy trung bình theo tổng trọng số của các nhãn đích. Vì cross entropy tính log-softmax trên đầu vào một lần nữa, riêng việc đặt ε=0 chỉ khớp một chi tiết của phương trình 33. Phương trình cũng chưa xác định cách bộ dữ liệu đã được gộp thành một nhãn mỗi cặp trong lần công bố. [Bản xuất bản, trang 12–13](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf)

**Kiểm tuyến nhãn và trọng số.** Thứ tự kênh trong loss là circulation, epigenetics, target, genetics, tissue. Nhãn scalar 2 của epigenetics đi vào chỉ số 1 khi đánh số từ 0. Đối chiếu năm số đếm với ma trận nhãn thực sự dùng trong fit ở từng fold. Trong loss loại, tổng hệ số nhân log-softmax của lớp k tỷ lệ với wₖ[(1−ε)nₖ + εN/5], với N là số cặp dương fit. Kiểm giá trị loss và gradient theo năm logit bằng chính hàm của bản chuyển, trên cùng vector dự đoán không đều cho mọi cặp, ở cả hai mức ε. Tổng hệ số đã chuẩn hóa của epigenetics ở năm fold là 0,30906–0,31266 khi ε=0,1 và xấp xỉ 0,19879 khi ε=0. Đây là tỷ trọng trong mục tiêu huấn luyện. Xác suất mà mạng thực sự cho ra được đo riêng trên validation. Phép tính tiếp nối [kiểm gradient ở giao thức khác](../paper_repro/evidence/type-graph/v32-constant-loss-fold1.json).

**Đối chứng R4 đã lưu.** Ở fold 0, cùng 1.489 cặp validation chưa có liên kết dương trong fit, xác suất epigenetics trung bình tại epoch 30 là 0,19622 với loss scalar R4, 0,28014 khi thay hạng tử loại bằng loss phát hành, và 0,26254 khi thay toàn bộ loss liên kết. Ba nhánh R4 có cùng seed, trọng số lớp và nhãn fit. Chúng thay cả cách tính cross entropy hoặc các hạng tử khác nên chưa tách riêng tác động của ε. [Đối chứng loss R4](../paper_repro/evidence/table4-v32/historical-release-loss-fold0.json)

**Đối chứng trên kiến trúc đang tái lập.** Chỉ thay hằng số ε=0,1 thành 0 trong hàm khởi tạo loss, giữ cách đưa xác suất vào cross entropy và hệ số loss loại 0,7. Chạy fold 0 trước, sau đó giữ nguyên thiết kế cho fold 1–4. Cả hai nhánh trong một fold có cùng seed, nhãn và âm fit, bốn view ban đầu, lịch dựng KNN/HGT mỗi năm epoch và hai mốc cố định 10/30. Các đồ thị được dựng lại về sau có thể khác do mô hình đã học theo hai quỹ đạo. Chấm epigenetics trên mỗi cặp validation chưa có liên kết dương trong fit đúng một lần. AUC dùng tích điểm tồn tại và xác suất đúng loại trên cùng ID; F1 dùng ngưỡng chọn trên validation của từng nhánh.

| Epoch | Làm trơn ε | Xác suất epigenetics trên validation | AUC toàn bộ | AUPR toàn bộ | F1 toàn bộ | AUC khi cả cặp dương và âm chưa gặp |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0,1 | 0,21680 | 0,85150 | 0,84132 | 0,77586 | 0,81416 |
| 10 | 0 | 0,19390 | 0,85715 | 0,85622 | 0,77895 | 0,82016 |
| 30 | 0,1 | 0,30070 | 0,84059 | 0,80689 | 0,77920 | 0,80305 |
| 30 | 0 | 0,19600 | 0,87481 | 0,87409 | 0,80191 | 0,84149 |

Bảng dùng mười lượt âm TDRC trong mỗi fold, trung bình đều giữa năm fold. Ở cả hai mốc, bỏ làm trơn làm xác suất epigenetics trung bình giảm trên từng fold. AUC toàn bộ, AUPR, F1 và AUC trên cặp chưa gặp đều tăng trên 5/5 fold ở cả hai bộ âm. Riêng bốn fold sau pilot, tại epoch 30 xác suất giảm từ 0,30326 xuống 0,19725; AUC toàn bộ trên bộ âm TDRC tăng từ 0,83939 lên 0,87445. Độ phủ của năm tập test là 11.748 bộ ba dương, mỗi bộ ba đúng một lần.

**Thứ hạng phụ thuộc đối chứng.** Ở epoch 30 trên toàn bộ test, nhánh ε=0 vượt TDRC một nhãn trên từng fold, trung bình 0,87481 so với 0,86728 trên âm TDRC và 0,87497 so với 0,86773 trên âm R4. Ở epoch 10, TDRC một nhãn vẫn dẫn trên cả năm fold. Khi chỉ giữ cặp dương và âm chưa có liên kết dương trong fit, tại epoch 30 TDRC một nhãn vẫn dẫn trung bình 0,85109 so với 0,84149 trên âm TDRC. TDRC dùng đủ nhãn đạt 0,88753 trên toàn bộ test, cũng cao hơn 0,87481. Ba chỉ số ở epoch 30 của nhánh ε=0 còn thấp hơn Bảng 4 lần lượt 0,04329 / 0,05301 / 0,06549. Hai epoch được định trước cho đối chứng cơ chế. Các số này chưa xác định checkpoint hay cách tác giả tạo nhãn.

**Quyết định.** Có bằng chứng bằng can thiệp trực tiếp rằng làm trơn trong loss có trọng số góp phần nâng điểm epigenetics và làm đổi thứ hạng trên thiết lập này. Mức tăng AUC đo toàn bộ tác động của thay loss trong quá trình học; phép đo chưa tách được phần tác động đi riêng qua kênh epigenetics. Giữ kết luận tái hiện một phần và giữ kết quả chính đã chọn theo validation. Để kiểm chi tiết còn khác phương trình 33, phép đối chứng kế tiếp là giữ ε=0 và thay riêng cách lấy log xác suất: so log-softmax trên vector xác suất với log trực tiếp của xác suất mô hình. Giữ nguyên mẫu số chuẩn hóa, trọng số lớp, nhãn scalar và lịch đồ thị. Kiểm giá trị và gradient ở cùng đầu vào trước khi chạy pilot. Cách này kiểm một khác biệt đã chỉ ra từ bản xuất bản mà không chọn cấu hình theo AUC test.

Chạy `python -B paper_repro/check_v32_knn_smoothing.py --train-fold N` cho fold N từ 0 đến 4. Bỏ tham số để chấm lại từ điểm lưu, với ba biến số luồng như thí nghiệm KNN trước. [Kết quả đối chứng và xác suất từng kênh](../paper_repro/evidence/table4-v32/native-knn-smoothing-audit.json)

## Bảng 4 v3.2 · Đọc log xác suất theo phương trình 33 trên cùng nhãn scalar

So hai cách tính hạng tử loss loại, đều đã tắt làm trơn nhãn. Với p là vector xác suất sau softmax có điều chỉnh nhiệt độ, y là một nhãn giữ lại của cặp và w là trọng số lớp, nhánh đối chứng lấy log-softmax(p) tại y; nhánh thử lấy log(pᵧ). Cả hai nhân với wᵧ rồi chia tổng loss cho tổng wᵧ của các cặp dương fit. Phương trình 33 trang 13 viết log trực tiếp của xác suất. Ở đây vẫn giữ cách gộp một nhãn, chuẩn hóa loss và hệ số 0,7 của bản chuyển để cô lập đúng một thay đổi. [Phương trình 33–34 trong bản xuất bản](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf)

**Kiểm trước huấn luyện.** Với mỗi fold, lấy dự đoán đã lưu ở epoch 10 của nhánh đối chứng cho các bộ ba dương validation. Dùng cùng xác suất, trọng số và nhãn cho hai hàm; tính lại ở độ chính xác kép và so gradient theo logit trước softmax của đầu loại. Với log trực tiếp, gradient theo từng mẫu là wᵧ(p−onehot(y))/Σwᵧ. Với log-softmax của p, gradient đi thêm qua một softmax. Giá trị và từng phần tử gradient khớp công thức giải tích trong sai số 10⁻¹². Đây là phép đo tại điểm tham chiếu của từng fold, chưa đo chuẩn gradient của toàn bộ mô hình hoặc mức thay đổi tham số ở từng bước AdamW.

**Thiết kế.** Thay duy nhất biểu thức tính loss loại trong bản sao tạm của trainer. Hai nhánh dùng cùng seed, tập nhãn, trọng số, mẫu âm huấn luyện, thứ tự các kênh và bốn đồ thị khởi tạo; cùng lịch dựng KNN/HGT mỗi 5 epoch. Các đồ thị dựng lại có thể khác sau khi quỹ đạo học tách nhau. Chấm ở hai mốc 10 và 30 đã khóa, dùng ngưỡng F1 chọn riêng trên validation, mười lượt âm mỗi fold và trọng số đều giữa các fold. Nhánh log trực tiếp kiểm xác suất tại nhãn đích dương hữu hạn trước khi lấy log.

Trên năm fold, chuẩn gradient của nhánh log trực tiếp bằng 4,835–5,102 lần đối chứng trên các dự đoán tham chiếu. Cosine giữa hai gradient nằm trong khoảng 0,9969–0,9993 sau làm tròn. Trên fold 0, giá trị loss là 1,60890 cho đối chứng và 1,60794 cho log trực tiếp dù chuẩn gradient chênh 5,060 lần.

| Epoch | Cách tính loss loại (ε=0) | AUC | AUPR | F1 tại ngưỡng validation | AUC khi cả cặp dương và âm chưa gặp trong fit dương |
|---:|---|---:|---:|---:|---:|
| 10 | log-softmax(p) | 0,85715 | 0,85622 | 0,77895 | 0,82016 |
| 10 | log(p) | 0,85608 | 0,85623 | 0,77675 | 0,81873 |
| 30 | log-softmax(p) | 0,87481 | 0,87409 | 0,80191 | 0,84149 |
| 30 | log(p) | 0,87115 | 0,87081 | 0,79832 | 0,83754 |

Bảng dùng bộ âm TDRC. AUC ở epoch 30 giảm ở bốn fold, tăng ở fold 2; trung bình giảm 0,00367. Khi chỉ giữ bốn fold sau pilot, hiệu AUC/AUPR/F1 ở mốc 30 lần lượt là −0,00349 / −0,00106 / −0,00326. Trên bộ âm R4, hiệu trung bình năm fold là −0,00398 / −0,00398 / −0,00390. Hai bộ âm dùng cùng dương và cùng checkpoint. Hai phép tính log đều dùng nhãn scalar. Nhánh log trực tiếp vẫn cao hơn TDRC một nhãn khi xét AUC trung bình toàn bộ ở epoch 30 (0,87115 so với 0,86728) và thấp hơn TDRC đủ nhãn (0,88753). Khoảng cách đến Bảng 4 của nhánh log trực tiếp ở mốc này là 0,04695 AUC, 0,05629 AUPR và 0,06908 F1.

**Kiểm chứng và quyết định.** Chấm lại hai nhánh từ cùng ID bằng đếm thắng/hòa cho AUC và ngưỡng validation cho F1. Các chỉ số khớp số lưu trong sai số 10⁻¹². Mỗi bộ ba trong 11.748 bộ ba dương xuất hiện đúng một lần qua năm tập test. Phép thay log trực tiếp đưa hạng tử loại gần biểu thức công bố hơn nhưng chưa thu hẹp khoảng cách số đo tại hai mốc đã khóa. Giữ kết luận tái hiện một phần. Trong ba lần chấm validation ở epoch 10, 20 và 30, AUPR cao nhất của đối chứng nằm ở mốc cuối trên cả năm fold; nhánh log trực tiếp đạt cao nhất ở mốc cuối trên bốn fold, riêng fold 3 ở epoch 20. Do đó chưa thể đánh giá thứ hạng hai loss sau khi áp dụng trọn quy tắc chọn checkpoint. Ưu tiên tiếp theo là chạy hai nhánh với cùng quy tắc validation của thí nghiệm chính (chấm mỗi 10 epoch, patience 10 lần, trần 650), khóa checkpoint theo AUPR validation từng fold rồi chấm test. Phải giữ hai nhánh cùng điều kiện và kiểm quỹ đạo 30 epoch đầu với điểm lưu trước khi diễn giải.

Dùng `python -B paper_repro/check_v32_knn_direct_log.py --train-fold N` để kiểm gradient và chạy một fold (N từ 0 đến 4); bỏ tham số để chấm lại cả năm. [Kết quả toàn bộ, bốn fold sau pilot và mốc validation](../paper_repro/evidence/table4-v32/native-knn-direct-log-cv.json)

## Bảng 4 v3.2 · So sánh hai loss không làm trơn tại checkpoint do validation chọn

**Câu hỏi.** Khi hai nhánh có thể đạt đỉnh ở các thời điểm khác nhau, thứ hạng quan sát tại epoch 30 có còn giữ được? Giữ nguyên hai điều kiện đã khóa, một nhánh dùng log-softmax(p), một nhánh dùng log(p) với p là xác suất sau softmax và ε=0. Dùng cùng năm fold, các seed 1234–1238, cách gộp nhãn scalar, trọng số lớp, lịch dựng lại KNN/HGT, bộ tối ưu và scorer của đối chứng ở mục trước.

**Chọn epoch.** Mỗi 10 epoch, tính AUPR hình thang trên tập validation. Giữ lần đầu đạt AUPR cao nhất, dừng khi 100 epoch liên tiếp không vượt đỉnh hoặc khi đến epoch 650. Chọn riêng trong từng fold và từng nhánh. Chỉ số dùng để chọn epoch chỉ lấy từ các dòng validation. Ngưỡng F1 cũng lấy từ validation tại epoch được chọn. Khi chấm test, giữ nguyên điểm sáu kênh đã lưu tại epoch đó; nhân điểm tồn tại với xác suất đúng loại. Trung bình đều mười lượt âm trong từng fold rồi trung bình đều năm fold.

Các tệp của lượt 30 epoch chỉ lưu điểm dự đoán. Để tiếp tục đúng quỹ đạo, khởi tạo lại từng nhánh bằng seed đã khóa và đối chiếu cả sáu kênh trên toàn bộ danh sách cặp ở epoch 10 và 30. Kiểm cả lượt suy luận với KNN cập nhật và với KNN ban đầu. Các lần kiểm dùng so sánh bằng nhau từng phần tử; đường AUPR validation ở epoch 10, 20, 30 và hash mã mô hình cũng được đối chiếu.

**Khôi phục lượt chạy.** Sau khi ba lượt đã ghi kết quả, thử tăng số tiến trình huấn luyện đồng thời từ ba lên năm làm Windows ghi nhận cạn bộ nhớ. Các tiến trình đang chạy bị ngắt. Đã giữ các tệp hoàn chỉnh, khởi động lại những lượt còn thiếu với tối đa ba tiến trình và cùng cấu hình. Các lượt khởi động lại vẫn phải vượt qua kiểm tra điểm tại epoch 10 và 30.

| Fold | Epoch chọn / dừng, log-softmax(p) | Epoch chọn / dừng, log(p) | AUC log-softmax(p) | AUC log(p) |
|---:|---:|---:|---:|---:|
| 0 | 50 / 150 | 30 / 130 | 0,87390 | 0,87189 |
| 1 | 40 / 140 | 40 / 140 | 0,88093 | 0,87337 |
| 2 | 50 / 150 | 30 / 130 | 0,87640 | 0,87726 |
| 3 | 30 / 130 | 20 / 120 | 0,87242 | 0,87233 |
| 4 | 30 / 130 | 30 / 130 | 0,86992 | 0,86382 |

| Bộ âm, trung bình năm fold | Cách tính loss loại | AUC | AUPR | F1 | AUC khi cả cặp dương và âm chưa từng có liên kết dương trong fit |
|---|---|---:|---:|---:|---:|
| TDRC | log-softmax(p) | 0,87471 | 0,87415 | 0,80092 | 0,84150 |
| TDRC | log(p) | 0,87174 | 0,87130 | 0,79819 | 0,83841 |
| R4 | log-softmax(p) | 0,87465 | 0,87568 | 0,79991 | 0,84128 |
| R4 | log(p) | 0,87167 | 0,87277 | 0,79745 | 0,83815 |

Bảng theo fold dùng mẫu âm TDRC. Cả mười lượt đều dừng theo patience. Kiểm lại từ đường validation rằng checkpoint được chọn là lần đầu đạt AUPR cao nhất và lượt chạy dừng ngay khi đủ điều kiện. Điểm lưu của epoch được chọn tái tạo ngưỡng validation và ba chỉ số test trong sai số 10⁻¹². Ghép đủ 11.748 ID bộ ba dương test, mỗi ID xuất hiện ở một fold.

**Kết quả.** Chọn riêng checkpoint thu hẹp hiệu AUC trung bình của log(p) trừ log-softmax(p) trên âm TDRC từ −0,00367 tại epoch 30 xuống −0,00298; fold 2 là fold duy nhất log(p) có AUC cao hơn trên cả hai bộ âm. Các chênh AUPR và F1 sau chọn checkpoint lần lượt là −0,00285 và −0,00273 trên âm TDRC. Đây là chênh mô tả trên một phân hoạch. Hai nhánh đều vượt AUC của TDRC một nhãn trên toàn bộ test (0,86728) nhưng thấp hơn TDRC một nhãn về AUPR, F1 và AUC của nhóm cặp chưa gặp. Cả hai còn thấp hơn AUC 0,88753 của TDRC đủ nhãn. So với Bảng 4 (0,91810 / 0,92710 / 0,86740), sai lệch tuyệt đối của nhánh log(p) là 0,04636 / 0,05580 / 0,06921. Dung sai 0,1 đạt trên cả ba chỉ số bằng giao thức độc lập này.

**Quyết định.** Khép lại câu hỏi liệu giới hạn 30 epoch có làm đảo thứ hạng trung bình hai loss trong thí nghiệm này. Giữ kết luận tái hiện một phần. Hướng có căn cứ hơn để tiếp tục là kiểm cách phương trình 33 xử lý các cặp có nhiều loại bằng chứng. Bản chuyển hiện gộp mỗi cặp fit về một nhãn; phương trình viết tổng theo các chỉ báo từng loại. Trước một lượt huấn luyện mới, trên cùng đầu ra và ID fit, so loss và gradient khi giữ toàn bộ nhãn dương với khi chỉ giữ nhãn scalar, báo riêng cặp một loại và nhiều loại. Giữ nguyên các trọng số lớp và mẫu số để phân biệt tác động của nhãn bị bỏ với tác động đổi thang của loss.

Để chấm lại mười lượt dùng `python -B paper_repro/check_v32_knn_selection.py`. Để tạo kết quả một lượt còn thiếu, thêm `--arm control` hoặc `--arm direct` và `--fold N` (0–4). [Điểm validation, epoch chọn/dừng, AUC và thứ hạng từng fold](../paper_repro/evidence/table4-v32/native-knn-validation-selected-cv.json)

## Bảng 4 v3.2 · Gradient của các nhãn dương bị bỏ khi gộp cặp

Dùng nhánh log trực tiếp của xác suất loại, không làm trơn và checkpoint do validation chọn trong lượt trước. Trên mỗi cặp dương fit, so hai cách lập hạng tử loại của phương trình 33. Một cách giữ nhãn scalar theo thứ tự HMDD đã khóa; cách còn lại lấy tổng trên tất cả loại dương thuộc fit của chính cặp đó. Cả hai cách dùng chung dự đoán, trọng số năm lớp và mẫu số D bằng tổng trọng số của nhãn scalar. Chỉ phục hồi nhãn từ danh sách bộ ba train của fold. Kiểm mọi bộ ba dương validation và test đều vắng mặt trong tensor nhãn dùng cho loss.

Các kho điểm trước đây lưu sáu kênh ở danh sách cặp cần cho validation/test. Để đo trên **toàn bộ** cặp dương fit, tái chạy quỹ đạo scalar đến đúng epoch validation đã chọn, giữ nguyên tham số và dữ liệu của nhánh đó. Tại lượt đánh giá đúng epoch, lấy thêm sáu kênh ở tất cả cặp dương fit từ cùng một tensor dự đoán. So bằng nhau từng phần tử trên toàn bộ danh sách cặp đã lưu; sau khi ghi tệp, so lại những cặp fit có mặt ở cả hai kho. Hai loss trong phép đo được tính ở cùng trạng thái suy luận.

Gọi p là softmax trên năm loại, y là vector chỉ báo và w là trọng số lớp. Đạo hàm của loss loại đối với logit sau khi chia nhiệt độ, trước softmax, là [p × tổng(wy) − wy]/D cho từng cặp. Kiểm biểu thức này với autograd ở độ chính xác kép, đồng thời đối chiếu loss scalar với weighted cross entropy trên logit. Với loại bị bỏ, đạo hàm scalar dương, nên bước giảm gradient theo tọa độ đó tạo áp lực hạ logit. Đếm số tọa độ chuyển sang đạo hàm âm khi phục hồi nhãn. Dấu và cosine giúp phân biệt đổi hướng với chỉ tăng độ lớn của gradient. Phép đo giữ riêng hạng tử loại, chưa bao gồm tác động của mạng dùng chung tham số, AdamW hoặc việc cập nhật đồ thị.

| Fold | Epoch | Cặp fit nhiều loại | Nhãn bị bỏ | Số nhãn bị bỏ có gradient đổi dấu | Cosine gradient trên cặp nhiều loại | Tỷ số chuẩn, đủ nhãn / scalar |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 30 | 1.297 | 1.727 | 1.493 | 0,2224 | 3,013 |
| 1 | 40 | 1.288 | 1.708 | 1.484 | 0,1798 | 3,370 |
| 2 | 30 | 1.307 | 1.698 | 1.475 | 0,2411 | 2,928 |
| 3 | 20 | 1.324 | 1.702 | 1.494 | 0,2052 | 3,185 |
| 4 | 30 | 1.356 | 1.714 | 1.524 | 0,2153 | 3,061 |

Loss và gradient trùng từng phần tử trên cặp một loại. Với nhóm nhiều loại, cosine trong bảng dùng toàn bộ logit của nhóm ghép thành một vector. Nếu tính riêng từng cặp, có 465–487 cặp mỗi fold có cosine âm. Trên các nhãn bị bỏ, 86,45–88,91% đổi từ gradient dương sang âm khi được phục hồi. Cả năm fold đều mất nhãn ở bốn loại circulation, epigenetics, target và genetics; thứ tự ưu tiên scalar giữ được mọi nhãn tissue trong fit. Tập fit của các fold có chồng lấp nên không cộng số nhãn giữa các fold như các quan sát độc lập.

**Pilot sau khi kiểm gradient.** Trên fold 0, seed 1234, giữ nguyên nhãn scalar cho mọi đặc trưng và đồ thị ban đầu, đủ năm trọng số từ đối chứng, hệ số loss và mẫu số D. Chỉ hạng tử loại của loss nhận toàn bộ 8.458 bộ ba dương fit trên 6.731 cặp. Giữ nguyên hai mốc chấm 10 và 30, cách tính điểm bộ ba, các tập âm và cách chọn ngưỡng F1 từ validation. Nhãn validation/test không được đưa vào hạng tử loại. Các lần dựng lại đồ thị về sau phụ thuộc quỹ đạo học của từng nhánh.

| Epoch | Nhãn cho loss loại | AUC | AUPR | F1 | AUC khi cả cặp dương và âm chưa gặp trong fit dương |
|---:|---|---:|---:|---:|---:|
| 10 | Scalar | 0,84148 | 0,84624 | 0,74866 | 0,80288 |
| 10 | Đủ loại fit | 0,82243 | 0,80272 | 0,74029 | 0,78185 |
| 30 | Scalar | 0,87189 | 0,86188 | 0,79651 | 0,84446 |
| 30 | Đủ loại fit | 0,83744 | 0,78703 | 0,78706 | 0,81003 |

Bảng dùng trung bình mười lượt âm TDRC. Ở epoch 30, hiệu AUC/AUPR/F1 khi phục hồi nhãn là −0,03445 / −0,07485 / −0,00945. Bộ âm R4 cho cùng chiều ở cả hai mốc; AUC ở epoch 30 giảm từ 0,87168 xuống 0,83697. Ba chỉ số mỗi nhánh đều được chấm lại từ điểm lưu trong sai số 10⁻¹². Số đo test chỉ thuộc một fold và hai mốc cố định.

**Quyết định.** Việc gộp cặp thực sự bỏ các tín hiệu gradient khác hướng. Trong pilot, chỉ thêm lại nhãn với nguyên trọng số và mẫu số của scalar làm kết quả xa Bảng 4 hơn. Hai quan sát này có thể cùng đúng. Đặc biệt ở fold 0, tổng hệ số nhân log xác suất tăng 1,54035 lần. Tỷ trọng của epigenetics trong tổng hệ số tăng từ 19,88% lên 27,67%. Chưa thể quy mức giảm test riêng cho thông tin nhãn hoặc khái quát sang các fold khác. Giữ kết luận tái hiện một phần. Trước khi lặp huấn luyện đủ năm fold, ưu tiên một đối chứng fold 0 giữ nguyên toàn bộ nhãn và các trọng số, chỉ đổi mẫu số sang tổng trọng số của mọi nhãn dương fit. Phép so với pilot hiện tại tách thay đổi độ lớn chung của loss loại so với các hạng tử còn lại. Tái tính trọng số từ support đủ loại theo phương trình 34 là câu hỏi riêng.

Để lấy lại điểm trên cặp fit, chạy `python -B paper_repro/check_v32_fit_label_gradient.py --capture-fold N` với N từ 0 đến 4. Dùng `--train-pilot` để chạy fold 0 đủ nhãn và bỏ tham số để kiểm lại cả gradient lẫn pilot. [Số liệu theo loại, fold và hai bộ âm](../paper_repro/evidence/table4-v32/native-direct-fit-label-gradient.json)

## Bảng 4 v3.2 · Chuẩn hóa loss theo tổng trọng số của toàn bộ nhãn dương fit

**Câu hỏi.** Trong pilot fold 0, phục hồi toàn bộ nhãn dương nhưng giữ mẫu số scalar đã làm AUC ở epoch 30 giảm 0,03445. Để đo riêng ảnh hưởng của mẫu số, giữ nguyên tử số là tổng −wₖ log(pₖ) trên 8.458 bộ ba dương fit của 6.731 cặp, và giữ nguyên năm trọng số lớp lấy từ cách gộp scalar. Đối chứng dùng tổng trọng số của một nhãn giữ lại trên mỗi cặp. Nhánh mới dùng tổng trọng số của toàn bộ bộ ba dương fit. Giữ seed 1234, ID, các đầu vào, cách cập nhật KNN/HGT, hệ số loss loại 0,7, cách chấm và hai mốc 10/30. Chọn ngưỡng F1 bằng validation riêng cho từng nhánh tại từng mốc.

**Kiểm tại cùng dự đoán.** Trên tất cả cặp fit tại checkpoint scalar đã lưu, hai mẫu số lần lượt là 2.278,99713 và 3.510,44322. Loss loại giảm từ 2,43806 xuống 1,58280. Đạo hàm theo từng logit bằng 0,649205 lần giá trị cũ trong sai số 10⁻¹²; cosine bằng 1 ở độ chính xác tính toán. Mọi lớp đều được nhân cùng hệ số nên tỷ trọng của epigenetics trong tổng trọng số vẫn là 27,67%. Kết quả này chỉ mô tả gradient của hạng tử loại tại cùng đầu ra. Các phần khác của loss và quỹ đạo AdamW được giữ theo giao thức để đo tác động lên mô hình khi huấn luyện lại.

| Epoch | Nhãn dương cho loss | Mẫu số | AUC | AUPR | F1 |
|---:|---|---|---:|---:|---:|
| 10 | Một nhãn mỗi cặp | Tổng trên một nhãn mỗi cặp | 0,84148 | 0,84624 | 0,74866 |
| 10 | Đủ loại | Tổng trên một nhãn mỗi cặp | 0,82243 | 0,80272 | 0,74029 |
| 10 | Đủ loại | Tổng trên mọi nhãn | 0,82824 | 0,81109 | 0,74124 |
| 30 | Một nhãn mỗi cặp | Tổng trên một nhãn mỗi cặp | 0,87189 | 0,86188 | 0,79651 |
| 30 | Đủ loại | Tổng trên một nhãn mỗi cặp | 0,83744 | 0,78703 | 0,78706 |
| 30 | Đủ loại | Tổng trên mọi nhãn | 0,83628 | 0,78788 | 0,77444 |

Bảng dùng trung bình mười lượt âm TDRC của fold 0. Ở epoch 10, đổi mẫu số khi giữ đủ nhãn thu lại 0,00581 AUC, tương đương 30,5% mức hụt so với một nhãn. Ở epoch 30, AUC giảm thêm 0,00117 và F1 giảm 0,01263, trong khi AUPR tăng 0,00085. Trên bộ âm R4, AUC cũng tăng ở mốc 10 (+0,00578), giảm ở mốc 30 (−0,00072). Riêng nhóm cả cặp dương và âm chưa từng có liên kết dương trong fit, hiệu AUC trên bộ âm TDRC khi đổi mẫu số là +0,00693 và −0,00238 ở hai mốc. Chấm lại ba nhánh từ các tệp điểm cùng ID cho kết quả khớp số lưu trong sai số 10⁻¹².

**Quyết định.** Đổi mẫu số bù được một phần mức hụt AUC ở mốc sớm; riêng phép chuẩn hóa này chưa giải thích được mức hụt ở mốc 30 trên fold 0. Đây là hai mốc chẩn đoán, chưa phải kết quả chọn checkpoint cho nhánh đủ nhãn. Trước khi mở rộng huấn luyện, phép kiểm có căn cứ tiếp theo là tính lại trọng số theo phương trình 34 từ số bộ ba dương thực sự được đưa vào loss ở từng loại, chỉ dùng fit. Ví dụ số nhãn epigenetics của fold 0 tăng từ 139 lên 298 khi phục hồi nhãn. Giữ mẫu số là tổng trọng số trên mọi nhãn, kiểm thay đổi tỷ trọng lớp và hướng gradient tại cùng đầu ra trước khi quyết định chạy pilot tiếp. Chưa xác định cách tác giả đếm số mẫu theo lớp cho lần công bố.

Dùng `python -B paper_repro/check_v32_fit_label_gradient.py --denominator train` để chạy đối chứng. Dùng `--denominator score` để kiểm lại gradient và chấm từ điểm lưu. [Hai mẫu số, gradient và kết quả ba nhánh trên hai bộ âm](../paper_repro/evidence/table4-v32/native-knn-fit-denominator-pilot.json)

## Bảng 4 v3.2 · Đếm mẫu theo lớp ở phương trình 34 khi một cặp có nhiều nhãn dương

Hai nhánh cùng tính loss loại trên tất cả bộ ba dương của tập huấn luyện, cùng chia cho tổng trọng số của các bộ ba đó. Điểm khác biệt duy nhất ở đầu vào huấn luyện là cách tính năm trọng số lớp với β = 0,99999. Đối chứng đếm mỗi cặp một lần theo nhãn còn lại sau khi gộp. Nhánh mới đếm mỗi bộ ba dương một lần trước khi gộp. Cả hai tiếp tục dùng ma trận nhãn đã gộp để dựng đồ thị. Đếm theo bộ ba là cách diễn giải độc lập của phương trình 34 cho dữ liệu đa nhãn.

**Cơ chế trên năm fold.** Dùng cùng điểm dự đoán trên các cặp fit ở checkpoint đã lưu của mô hình một nhãn. Tỷ trọng một lớp ở đây là số nhãn của lớp nhân với trọng số lớp, chia tổng đó trên năm lớp. Ở fold 0, đếm đủ nhãn đưa số mẫu epigenetics từ 139 lên 298 và giảm trọng số lớp từ 3,25935 xuống 2,85338. Trên năm fold, tỷ trọng epigenetics trong loss đủ nhãn giảm từ 27,13–28,21% về 19,86%. Các lớp còn lại cùng nằm trong khoảng 19,86–20,13% sau khi đếm lại. Độ lớn gradient của hạng tử loại theo logits còn 78,53–80,31% so với trước, với cosine giữa hai vector gradient là 0,98006–0,98398. Ở các cặp chỉ có một nhãn, hướng gradient của từng cặp giữ nguyên. Đạo hàm giải tích khớp autograd với sai số tuyệt đối dưới 10⁻¹².

**Quyết định sau pilot.** Trên fold 0, epoch 30, đổi cách đếm nâng AUC từ 0,83628 lên 0,87639 và AUPR từ 0,78788 lên 0,85494 trên bộ âm TDRC. Bộ âm R4 cũng tăng ở cả hai chỉ số. Vì fold 0 đã được dùng để chọn hướng nghiên cứu, kiểm tra riêng bốn fold còn lại với cùng hai mốc epoch 10 và 30, cùng hai bộ âm và cả hai cách đếm. Dùng nhánh một nhãn đã chạy làm mốc so sánh thứ ba. [Kết quả gradient năm fold và pilot fold 0](../paper_repro/evidence/table4-v32/native-fit-weight-recount.json)

**Kết quả năm fold.** Các tập test bao phủ 11.748 bộ ba dương, mỗi bộ ba xuất hiện đúng một lần. Bảng lấy trung bình đều mười lượt âm TDRC trong từng fold, rồi trung bình đều các fold. Ngưỡng F1 lấy từ validation riêng cho từng nhánh và từng mốc. Hai nhánh học đủ nhãn có cùng hash mã mô hình, đồ thị ban đầu, đầu vào, ID âm và mặt nạ nhãn fit trong mỗi fold.

| Epoch | Nhãn dùng trong loss | Nhãn dùng để đếm trọng số | AUC | AUPR | F1 |
|---:|---|---|---:|---:|---:|
| 10 | Một nhãn/cặp | Một nhãn/cặp | 0,85608 | 0,85623 | 0,77675 |
| 10 | Đủ nhãn | Một nhãn/cặp | 0,84314 | 0,81860 | 0,77247 |
| 10 | Đủ nhãn | Đủ nhãn | 0,85721 | 0,85104 | 0,77889 |
| 30 | Một nhãn/cặp | Một nhãn/cặp | 0,87115 | 0,87081 | 0,79832 |
| 30 | Đủ nhãn | Một nhãn/cặp | 0,83820 | 0,79844 | 0,78129 |
| 30 | Đủ nhãn | Đủ nhãn | 0,87751 | 0,86252 | 0,80483 |

Trong hai nhánh cùng học đủ nhãn, đếm trước khi gộp nâng cả AUC, AUPR và F1 trên từng fold, ở cả hai mốc và trên cả hai bộ âm. Riêng bốn fold sau pilot, chênh lệch trung bình ở epoch 30 trên âm TDRC là +0,03910 AUC, +0,06333 AUPR và +0,02354 F1. Trên toàn bộ năm fold với âm R4, các chênh lệch tương ứng là +0,04015, +0,06586 và +0,02293. Đối với nhóm cặp dương và cặp âm đều chưa thấy liên kết dương trong fit, AUC trên âm TDRC tăng từ 0,80449 lên 0,84852.

So với nhánh chỉ học một nhãn/cặp, nhánh học và đếm đủ nhãn ở epoch 30 tăng AUC trung bình 0,00637 và F1 0,00651, trong khi AUPR giảm 0,00829. Chiều của từng chênh lệch này xuất hiện ở cả năm fold và trên cả hai bộ âm. Với một phân hoạch năm fold và một seed cho mỗi fold, các chênh lệch trên mô tả kết quả của giao thức đã chạy.

**Kết luận cho việc tái hiện.** Cách đếm theo lớp giải thích được mức hụt AUC ở epoch 30 khi phục hồi các nhãn dương trong đối chứng trước. So với Bảng 4 v3.2, sai lệch tuyệt đối của nhánh học và đếm đủ nhãn tại epoch 30 trên âm TDRC là 0,04059 AUC, 0,06458 AUPR và 0,06257 F1. Cả ba nằm trong dung sai 0,1 của dự án. Trạng thái vẫn là tái hiện một phần vì fold, quy tắc đếm và scorer của lần công bố chưa được xác minh. Câu hỏi còn mở là chiều chênh lệch AUC/AUPR giữa nhánh một nhãn và nhánh đủ nhãn khi từng nhánh được chọn checkpoint theo validation. Đối chứng kế tiếp có thể dùng quy tắc AUPR validation mỗi 10 epoch đã khóa ở phần trước và điểm của nhánh một nhãn đã lưu.

Dùng `python -B paper_repro/check_v32_fit_weight_recount.py cv` để chấm lại từ các tệp điểm. Lệnh `train-fold --fold N --counts scalar` hoặc `train-fold --fold N --counts full` chạy một nhánh trên fold N. [Chỉ số từng fold, hai bộ âm, AUPR validation và trung bình năm fold](../paper_repro/evidence/table4-v32/native-fit-weight-recount-cv.json)

## Bảng 4 v3.2 · Chọn checkpoint bằng validation khi học và đếm đủ nhãn

Ở epoch 30, học và đếm đủ nhãn cho AUC cao hơn và AUPR thấp hơn học một nhãn mỗi cặp. Để tách ảnh hưởng của mốc 30, hai nhánh dùng cùng quy tắc chọn epoch. Mỗi 10 epoch chấm AUPR trên validation, giữ lần đầu đạt giá trị cao nhất, dừng khi 100 epoch liên tiếp không vượt đỉnh hoặc ở epoch 650. Ngưỡng F1 lấy từ validation của chính checkpoint đã chọn. Chạy tiếp thí nghiệm trên nhánh đủ nhãn với các seed 1234–1238 và dùng lại checkpoint một nhãn đã có. Hai nhánh dùng cùng tập bộ ba, đồ thị đầu vào, lịch dựng lại KNN/HGT, hệ số loss và cách lấy log xác suất loại trực tiếp.

Để đọc sự khác biệt giữa AUC và AUPR, chia diện tích dưới đường precision–recall thành bốn khoảng recall có độ rộng 0,25. Với từng lượt âm, cắt các hình thang tại ranh giới khoảng rồi cộng diện tích từng phần. Bốn phần cộng lại bằng AUPR của chính lượt đó. Lấy trung bình đều mười lượt âm của mỗi fold, sau đó lấy trung bình đều năm fold. Đây là phép phân tích đầu ra sau khi chọn checkpoint.

**Kết quả chọn epoch.** Theo thứ tự fold 0–4, nhánh đủ nhãn chọn các epoch 90, 30, 20, 30, 30 và dừng đúng 100 epoch sau mỗi đỉnh. Nhánh một nhãn đã chọn 30, 40, 30, 20, 30. Ở từng fold, lượt đủ nhãn khớp từng phần tử của sáu kênh dự đoán đã lưu tại epoch 10 và 30 cho cả hai cách suy luận KNN dùng trong phép kiểm. Đường validation đến epoch 30 cũng khớp. Đã chấm lại checkpoint được chọn, tái tạo ngưỡng validation và các chỉ số test trong sai số 10⁻¹². Có 11.748 bộ ba dương test, mỗi bộ ba thuộc đúng một fold.

| Bộ âm | Nhãn học và đếm | AUC | AUPR | F1 | AUC khi cả hai cặp đều chưa có liên kết dương trong fit |
|---|---|---:|---:|---:|---:|
| TDRC | Một nhãn/cặp | 0,87174 | 0,87130 | 0,79819 | 0,83841 |
| TDRC | Đủ nhãn | 0,87741 | 0,86229 | 0,80426 | 0,84881 |
| R4 | Một nhãn/cặp | 0,87167 | 0,87277 | 0,79745 | 0,83815 |
| R4 | Đủ nhãn | 0,87706 | 0,86375 | 0,80313 | 0,84817 |

So với một nhãn/cặp, học và đếm đủ nhãn cho AUC cao hơn và AUPR thấp hơn ở 5/5 fold trên cả hai bộ âm. F1 cao hơn ở 4/5 fold. Ở fold 2, nhánh đủ nhãn chọn epoch 20 và F1 trên âm TDRC giảm 0,00506. Trên âm TDRC, chênh lệch AUC/AUPR trung bình giữa hai nhánh chuyển từ +0,00637/−0,00829 ở epoch 30 sang +0,00567/−0,00901 sau chọn checkpoint. Riêng nhánh đủ nhãn, so với chính nó ở epoch 30, ba chỉ số trung bình thay đổi lần lượt −0,00010, −0,00023 và −0,00057.

| Khoảng recall | Chênh diện tích AUPR trên âm TDRC (đủ nhãn trừ một nhãn) | Chênh diện tích AUPR trên âm R4 |
|---|---:|---:|
| 0–0,25 | −0,01169 | −0,01139 |
| 0,25–0,50 | −0,00146 | −0,00149 |
| 0,50–0,75 | +0,00072 | +0,00057 |
| 0,75–1 | +0,00342 | +0,00328 |

Khoảng recall đầu đóng góp mức hụt lớn nhất ở từng fold trên cả hai bộ âm. Trên âm TDRC, precision trung bình theo trục recall từ 0 đến 0,25 giảm từ 96,92% xuống 92,24%. Ở recall 0,75–1, nhánh đủ nhãn thu lại 0,00342 diện tích, bù một phần mức hụt đầu đường cong. Phép phân rã xác định vị trí mất precision trong thứ hạng. Để quy mức hụt cho một loại bằng chứng hay một nhóm cặp cụ thể cần đối chiếu ID của các bộ ba đứng đầu.

**Kết luận cho Bảng 4.** Chiều chênh AUC và AUPR giữa hai cách dùng nhãn vẫn giữ sau khi mỗi nhánh tự chọn epoch bằng validation. So với Bảng 4 v3.2 (0,91810 / 0,92710 / 0,86740), nhánh đủ nhãn trên âm TDRC còn thiếu 0,04069 AUC, 0,06481 AUPR và 0,06314 F1. Cả ba đạt dung sai 0,1 của dự án. Kết quả là tái hiện một phần theo giao thức độc lập, với một phân hoạch năm fold. Chưa có fold và scorer gốc để đồng nhất phép đo với lần công bố.

Chấm lại hai nhánh bằng `python -B paper_repro/check_v32_knn_selection.py --compare-full-counts`. Để chạy một fold đủ nhãn, dùng `--arm full_counts --fold N` với N từ 0 đến 4. [Điểm từng fold, các epoch chọn/dừng và diện tích theo khoảng recall](../paper_repro/evidence/table4-v32/native-fit-weight-recount-selected-cv.json)

## Bảng 4 v3.2 · Những bộ ba nào đóng góp vào mức hụt precision ở recall 0–0,25?

Chấm cùng ID test bằng hai checkpoint do validation chọn của từng fold. Định nghĩa phần diện tích hụt là 0,25 trừ diện tích dưới đường precision–recall ở khoảng recall đầu tiên. Tại một ngưỡng xếp hạng đã lấy K bộ ba, mỗi bộ ba âm đã lọt vào danh sách đóng góp 1/K vào đại lượng 1 − precision. Tích phân từng đóng góp theo cùng quy tắc hình thang của scorer, cắt tại recall 0,25 và cho tất cả điểm đồng hạng vào cùng một lượt. Tổng theo ID khôi phục phần diện tích hụt của từng mô hình trong từng lượt âm với sai số tuyệt đối dưới 10⁻¹². Trung bình đều mười lượt âm trong fold rồi trung bình đều năm fold. “Đã gặp” nghĩa là cặp miRNA–bệnh có ít nhất một loại dương trong tập huấn luyện của fold. Với bộ ba âm, tên loại là kênh được truy vấn của một bộ ba chưa ghi nhận trong dữ liệu.

| Loại được truy vấn trên mẫu âm | Mức tăng diện tích hụt trên âm TDRC | Tỷ lệ của mức tăng ròng | Mức tăng diện tích hụt trên âm R4 | Tỷ lệ của mức tăng ròng |
|---|---:|---:|---:|---:|
| Epigenetics | +0,00803 | 68,7% | +0,00804 | 70,6% |
| Genetics | +0,00456 | 39,0% | +0,00377 | 33,2% |
| Circulation | +0,00042 | 3,6% | +0,00042 | 3,7% |
| Target | < +0,00001 | < 0,1% | +0,00003 | 0,2% |
| Tissue | −0,00132 | −11,3% | −0,00087 | −7,7% |
| **Tổng** | **+0,01169** | **100%** | **+0,01139** | **100%** |

Epigenetics có đóng góp lớn nhất ở cả năm fold trên cả hai bộ âm, dù chỉ chiếm 20,59% lượt âm TDRC và 20,34% lượt âm R4. Xét tất cả loại, cặp đã gặp chiếm 4,25% và 4,31% lượt âm nhưng đóng góp 58,4% và 58,9% mức tăng ròng. Riêng epigenetics trên cặp đã gặp chiếm 38,8% và 41,8% tổng mức tăng. Đây là nhóm đóng góp lớn nhất tại bốn fold. Ở fold 0, epigenetics trên cặp chưa gặp đứng đầu ở cả hai bộ âm.

Ghép ID giữa hai mô hình trong cùng lượt âm cho thấy các ID đã góp vào diện tích hụt ở cả hai mô hình chiếm 70,2% phần tăng ròng trên TDRC và 66,1% trên R4. Trên TDRC, các ID chỉ góp ở mô hình đủ nhãn thêm 0,00409 diện tích hụt, các ID chỉ góp ở mô hình một nhãn bù 0,00061 và các ID góp ở cả hai thêm 0,00821. Về phía nhãn dương, khi đổi sang mô hình đủ nhãn, trung bình 115,7 bộ ba mỗi fold đi vào nhóm 25% dương xếp đầu và số tương ứng rời nhóm. Riêng tissue giảm ròng 89,05 bộ ba dương trong nhóm này. Các số đếm cho phép chia phần tại biên đồng hạng.

**Thành phần điểm gây thay đổi thứ hạng.** Trên cùng ID, ghép chéo điểm tồn tại và xác suất loại của hai checkpoint, tính lại diện tích cho cả bốn tích. Khi chuyển từ mô hình một nhãn sang đủ nhãn trên âm TDRC, thay xác suất loại trước làm phần hụt tăng 0,01284. Nếu thay điểm tồn tại trước, phần tăng do thay xác suất loại sau đó là 0,01174. Trung bình hai thứ tự, xác suất loại đóng góp +0,01229 còn điểm tồn tại bù −0,00060, tổng bằng +0,01169. Trên âm R4, hai phần tương ứng là +0,01207 và −0,00068. Phần do xác suất loại có dấu dương ở cả năm fold trên cả hai bộ âm. Phần do điểm tồn tại bù một phần mức hụt ở bốn fold và làm tăng nhẹ ở fold 4.

**Diễn giải.** Chênh lệch đầu ra xác suất loại tái tạo phần lớn thay đổi precision ở đầu danh sách, tập trung vào truy vấn âm epigenetics và genetics. Tissue giảm phần hụt trên mẫu âm nhưng cũng mất nhiều bộ ba dương xếp đầu. Phép ghép chéo thực hiện sau huấn luyện, trên các checkpoint đã chọn. Nó phân rã tác động của hai đầu ra lên phép chấm. Các checkpoint khác nhau cả về nhãn học, trọng số lớp và có thể cả epoch nên chưa thể quy kết riêng kết quả này cho phương trình 34. Trạng thái Bảng 4 vẫn là tái hiện một phần theo giao thức độc lập.

Chạy `python -B paper_repro/check_v32_early_precision.py` để tính từ điểm lưu. [Kết quả theo fold và nhóm](../paper_repro/evidence/table4-v32/native-first-quarter-attribution.json) · [Đóng góp của từng ID âm theo fold và bộ âm](../paper_repro/evidence/table4-v32/native-first-quarter-negative-ids.csv)

## Bảng 4 v3.2 · Tách tác động của nhãn học và trọng số lớp ở đầu danh sách

Thí nghiệm trước tìm được các loại đóng góp vào phần hụt precision ở các checkpoint chọn riêng bằng validation. Để kiểm tra phần nào có thể quy cho cách đếm ở phương trình 34, dùng thiết kế 2×2 ở cùng epoch 10 và 30. Yếu tố thứ nhất là dùng một nhãn hay đủ nhãn dương của mỗi cặp trong hạng tử phân loại. Yếu tố thứ hai là tính năm trọng số lớp từ số nhãn sau khi gộp hay từ tất cả bộ ba dương trong fit. Ở mỗi ô, mẫu số của loss là tổng trọng số trên chính các nhãn dùng để học. Chỉ cần chạy thêm ô học một nhãn nhưng đếm đủ nhãn. Trong ô này, các nhãn còn lại của cặp chỉ góp vào năm số đếm toàn tập fit.

Dùng cùng seed của từng fold, cùng đầu vào, khởi tạo đồ thị, lịch KNN/HGT và các ID chấm. So sánh precision trung bình theo trục recall 0–0,25 (bằng bốn lần diện tích hình thang trong khoảng). Hiệu ứng tương tác là mức thay đổi khi đếm lại ở mô hình học đủ nhãn trừ mức thay đổi khi đếm lại ở mô hình học một nhãn. Từng hiệu được tính trong cùng fold, trên cùng mười lượt âm. Hai mốc epoch đã được ấn định trước khi chấm ô thứ tư.

| Nhãn dùng để học | Nhãn dùng để đếm trọng số | Precision ở recall 0–0,25, epoch 10 | Precision ở recall 0–0,25, epoch 30 | AUC toàn dải, epoch 30 | AUPR toàn dải, epoch 30 | F1, epoch 30 |
|---|---|---:|---:|---:|---:|---:|
| Một nhãn/cặp | Một nhãn/cặp | 95,59% | 96,89% | 0,87115 | 0,87081 | 0,79832 |
| Một nhãn/cặp | Đủ nhãn | 97,38% | 97,34% | 0,89043 | 0,88828 | 0,81295 |
| Đủ nhãn | Một nhãn/cặp | 85,99% | 82,38% | 0,83820 | 0,79844 | 0,78129 |
| Đủ nhãn | Đủ nhãn | 93,55% | 92,19% | 0,87751 | 0,86252 | 0,80483 |

**Tác động ở đầu danh sách.** Bảng dùng âm TDRC và trung bình đều năm fold. Ở epoch 30, đếm lại khi học đủ nhãn nâng precision 9,81 điểm phần trăm, thu lại 67,6% mức hụt so với mốc 96,89% của mô hình học và đếm một nhãn. Cùng phép đếm lại khi học một nhãn chỉ nâng trung bình 0,45 điểm, với hai fold tăng và ba fold giảm nhẹ. Hiệu ứng tương tác là +9,36 điểm trên TDRC và +9,50 điểm trên R4. Ở epoch 10, các hiệu ứng tương ứng là +5,78 và +6,32 điểm. Hiệu ứng tương tác dương ở từng fold, trên cả hai bộ âm và ở cả hai mốc. Khi cố định cùng bộ trọng số đếm đủ nhãn, chuyển từ học một nhãn sang học đủ nhãn vẫn làm precision đầu danh sách giảm 5,15 điểm trên TDRC ở epoch 30.

**Phần phục hồi đến từ đâu?** Trong hai nhánh cùng học đủ nhãn ở epoch 30, đếm lại giúp lấy lại 0,02453 diện tích dưới đường precision–recall ở khoảng đầu trên TDRC. Mức hụt gắn với các truy vấn âm epigenetics giảm 0,01754, chiếm 71,5% phần phục hồi ròng. Trên R4, tỷ lệ này là 71,3%. Ghép chéo điểm tồn tại và xác suất loại trên cùng ID của riêng hai nhánh đủ nhãn, rồi lấy trung bình hai thứ tự thay thế, cho thấy thay đổi đầu ra xác suất loại chiếm 97,5% phần phục hồi trên TDRC và 97,6% trên R4. Các tỷ lệ mô tả thứ hạng đã đo ở epoch 30.

**Ý nghĩa cho việc tái hiện.** Ô đối chứng mới (học một nhãn, đếm đủ nhãn) đạt cả AUC, AUPR và F1 cao hơn ô học và đếm một nhãn trên 5/5 fold ở epoch 30, với cả hai bộ âm. So với Bảng 4 v3.2, sai lệch tuyệt đối trên TDRC tương ứng là 0,02767, 0,03882 và 0,05445. Tổ hợp này được chạy để tách hai yếu tố. Khoảng cách nhỏ hơn tại epoch cố định chưa xác nhận tác giả đã dùng tổ hợp này, và checkpoint chọn bằng validation của ô mới vẫn chưa được đo. Kết luận tái hiện một phần giữ nguyên.

Chạy `python -B paper_repro/check_v32_first_quarter_weights.py` để chấm lại bốn ô. Thêm `--train-fold N` để huấn luyện ô học một nhãn, đếm đủ nhãn trên fold N (0–4). Đã đối chiếu AUPR tích phân trên cả bốn khoảng recall với AUPR lưu của từng ô. Với ô mới, chấm lại từ điểm lưu tái tạo ngưỡng validation, AUC, AUPR và F1 trong sai số 10⁻¹². [Bốn ô, phân rã theo loại, hiệu ứng từng fold và hai bộ âm](../paper_repro/evidence/table4-v32/native-first-quarter-fixed-weight-contrast.json)

## Bảng 4 v3.2 · Học một nhãn, đếm đủ nhãn tại checkpoint do validation chọn

Ô học một nhãn mỗi cặp và đếm trọng số từ tất cả bộ ba dương fit cho kết quả gần Bảng 4 nhất trong bốn ô đã chấm ở epoch 30. Câu hỏi là độ gần này có giữ được khi áp dụng cùng quy tắc chọn epoch như hai đối chứng đã có. Chọn riêng trong mỗi fold theo đỉnh AUPR validation đầu tiên, đánh giá mỗi 10 epoch, dừng sau 100 epoch không vượt đỉnh hoặc khi đạt 650 epoch. Ngưỡng F1 cũng lấy từ validation. Phân tích dùng cùng phân hoạch đã dùng để nhận diện ô này, vì vậy đây là kiểm tra độ nhạy với cách chọn epoch trên phân hoạch đó.

**Căn cứ từ bài báo.** Trang 13–14 của bản xuất bản chính thức định nghĩa số đếm ở phương trình 34 là số mẫu thuộc loại k. Tác giả viện dẫn Bảng 2, trong đó epigenetics chiếm 403/11.748 bộ ba v3.2 (3,43%), để giải thích việc đặt trọng số lớp. Trong năm tập fit của thí nghiệm hiện tại, tỷ lệ tương ứng là 3,40–3,58% khi đếm đủ nhãn và 2,03–2,10% sau khi gộp về một nhãn. Điều này giải thích cơ sở để khảo sát bộ trọng số đếm đủ nhãn. Phần mô tả không chỉ rõ tác giả dùng số đếm toàn tập hay số đếm từng fold, cũng chưa xác nhận phép gộp một nhãn ở hạng tử học loại. [Bản xuất bản chính thức, trang 13–14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=13) · [Số đếm trong từng fold](../paper_repro/evidence/table4-v32/native-fit-weight-recount.json)

Theo thứ tự fold 0–4, nhánh học một nhãn và đếm đủ nhãn chọn epoch 50, 40, 30, 30, 30 và dừng ở 150, 140, 130, 130, 130. Các dự đoán ở epoch 10 và 30 khớp từng phần tử với lượt cố định trước đây. Đã chấm lại cả ba nhánh ở checkpoint đã chọn, kiểm đường validation, ngưỡng F1 và đủ 11.748 bộ ba test dương, mỗi ID xuất hiện đúng một fold. Bảng lấy trung bình đều mười lượt âm trong từng fold rồi trung bình đều năm fold.

| Bộ âm | Nhãn học | Nhãn dùng để đếm trọng số | AUC | AUPR | F1 |
|---|---|---|---:|---:|---:|
| TDRC | Một nhãn/cặp | Một nhãn/cặp | 0,87174 | 0,87130 | 0,79819 |
| TDRC | Đủ nhãn | Đủ nhãn | 0,87741 | 0,86229 | 0,80426 |
| TDRC | Một nhãn/cặp | Đủ nhãn | 0,89054 | 0,88805 | 0,81559 |
| R4 | Một nhãn/cặp | Một nhãn/cặp | 0,87167 | 0,87277 | 0,79745 |
| R4 | Đủ nhãn | Đủ nhãn | 0,87706 | 0,86375 | 0,80313 |
| R4 | Một nhãn/cặp | Đủ nhãn | 0,89052 | 0,88934 | 0,81479 |

So với chính cấu hình này ở epoch 30, chọn epoch theo validation làm AUC/AUPR/F1 trên TDRC thay đổi lần lượt +0,00010, −0,00022 và +0,00264. Cả ba chỉ số cao hơn từng đối chứng ở cả năm fold trên cả hai bộ âm. Riêng precision trung bình trong khoảng recall 0–0,25 đạt 97,41% trên TDRC. Mức tăng trung bình so với học và đếm một nhãn là 0,50 điểm phần trăm, chỉ tăng ở hai trong năm fold. Kết luận nhất quán từng fold áp dụng cho AUC, AUPR và F1 ở ngưỡng validation trong bảng.

**Sự cố và ảnh hưởng.** Lượt đầu ở fold 2 dừng khi tính cosine. Ở lần chạy hoàn tất, ghi nhận đúng một hàng đặc trưng bệnh bằng 0 (chỉ số 135 tính từ 0) khi làm mới KNN tại epoch 115. Quy ước tính toán là giữ hàng 0 sau chuẩn hóa, cho độ tương đồng 0 với mọi hàng và dùng quy tắc phá hòa theo thứ tự chỉ số đã có. Kiểm riêng trên dữ liệu có hàng 0 và hàng thường cho kết quả khớp với cosine của scikit-learn. Fold 2 chọn epoch 30, trước lần cập nhật này. Toàn bộ 41.143 dòng × 6 kênh ở checkpoint được chọn khớp điểm đã lưu trước khi sửa. Khi nối lại phiên, giữ kết quả đã ghi và chạy lại các fold còn thiếu tệp hoàn chỉnh với seed đã khóa.

**Kết luận cho Bảng 4 v3.2.** Độ gần quan sát ở epoch 30 vẫn giữ khi chọn checkpoint bằng validation. So với số công bố 0,9181 / 0,9271 / 0,8674, khoảng cách trên âm TDRC là 0,02756 AUC, 0,03905 AUPR và 0,05181 F1, đều trong dung sai 0,1. Đây là kết quả tái hiện một phần theo giao thức độc lập. Phân hoạch này đã được dùng để khảo sát nhiều cách đọc bài báo, và vẫn thiếu fold, scorer cùng quy tắc tạo nhãn học của tác giả cho v3.2.

Chạy `python -B paper_repro/check_v32_knn_selection.py --compare-scalar-recount` để chấm điểm lưu. Dùng `--arm scalar_full_counts --fold N` để chạy một fold. [Kết quả từng fold, so sánh với epoch 30 và hai đối chứng](../paper_repro/evidence/table4-v32/native-scalar-full-count-selected-cv.json)

## Bảng 4 v3.2 · Thử cấu hình đã chốt trên phân hoạch năm fold thứ hai

Nhiều cách đọc phương trình 33–34 đã được khảo sát trên phân hoạch seed 1234. Trước khi xem điểm của phân hoạch thứ hai, khóa cấu hình học một nhãn mỗi cặp, đếm trọng số từ đủ nhãn fit và chọn checkpoint theo AUPR validation. Đổi seed chia dữ liệu thành 42. Tiêu chí chính là cả AUC, AUPR và F1 trung bình năm fold trên mỗi bộ âm đều cách Bảng 4 không quá 0,1. Epoch 30 là mốc đối chiếu phụ. Câu hỏi là độ gần của chính cấu hình này khi đổi cách chia tập.

Seed huấn luyện vẫn là 1234–1238 theo chỉ số fold. Mỗi fold dựng lại nhãn, trọng số lớp, GIP, đồ thị và mẫu âm huấn luyện theo dữ liệu của phân hoạch tương ứng. Phương pháp chọn checkpoint và ngưỡng F1 dùng cùng quy tắc với phân hoạch đầu. Các lượt âm R4 được sinh lại theo bộ chia. Với TDRC, thứ tự âm do seed của lượt rút và tập bộ ba chưa ghi nhận quyết định, nên giữ cùng ID âm cho hai phân hoạch có cùng cỡ fold. Đã kiểm trực tiếp thứ tự ID từ bộ sinh số ngẫu nhiên của TDRC.

Trên mỗi phân hoạch, tập fit, validation và test dương trong từng fold rời nhau và phủ đủ 11.748 bộ ba. Mỗi ID dương xuất hiện đúng một lần trong test qua năm fold. Chỉ 2.309/11.748 ID (19,65%) giữ cùng chỉ số fold test giữa hai phân hoạch. Đây là hai lần chia lại cùng tập quan sát HMDD v3.2. Phép so sánh dùng trung bình đều qua fold và không coi hai fold cùng số là hai mẫu độc lập hay một cặp có cùng test.

**Mẫu âm dùng chung giữa validation và test.** Bộ chia rút các bộ ba chưa ghi nhận cho validation và cho từng lượt test. Trên phân hoạch 42, trong một fold có 34–44 ID âm validation xuất hiện trong hợp mười lượt âm TDRC và 31–43 ID trong hợp mười lượt âm R4. Để đo ảnh hưởng trực tiếp lên phép chấm, giữ checkpoint và ngưỡng validation đã chọn, loại đúng các ID trùng khỏi từng lượt test. Mỗi âm còn lại nhận cùng trọng số sao cho tổng trọng số âm bằng số dương. Chấm AUC, AUPR hình thang và F1 theo ngưỡng với trọng số này. Phép chấm trước khi loại ID khớp scorer chính trên từng lượt trong sai số 10⁻¹². Bộ lấy mẫu âm huấn luyện vẫn theo quy tắc R4 trước đây, trong đó mặt nạ loại cả các cặp có trong danh sách validation và các lượt test R4.

| Seed chia dữ liệu | Bộ âm | AUC | AUPR | F1 |
|---:|---|---:|---:|---:|
| 1234 | TDRC | 0,89054 | 0,88805 | 0,81559 |
| 42 | TDRC | 0,88975 | 0,88712 | 0,81195 |
| 1234 | R4 | 0,89052 | 0,88934 | 0,81479 |
| 42 | R4 | 0,88986 | 0,88799 | 0,81165 |

Trên phân hoạch 42, năm fold chọn epoch 40, 40, 30, 30, 50 và dừng ở 140, 140, 130, 130, 150. Chấm lại điểm lưu khớp chỉ số chính của từng fold trong sai số 10⁻¹². So với Bảng 4 (0,91810 / 0,92710 / 0,86740), sai lệch tuyệt đối lần lượt là 0,02835 / 0,03998 / 0,05545 trên TDRC và 0,02824 / 0,03911 / 0,05575 trên R4. Cả ba chỉ số đạt tiêu chí đã chốt trên cả hai bộ âm. Nếu dùng epoch 30, kết quả TDRC là 0,89006 / 0,88772 / 0,81427. Khi bỏ ID âm chung với validation, thay đổi tuyệt đối lớn nhất trên hai bộ âm của phân hoạch 42 nhỏ hơn 0,00003.

**Kết luận.** Khi đổi phân hoạch từ seed 1234 sang 42, trên âm TDRC, AUC giảm 0,00079, AUPR giảm 0,00093 và F1 giảm 0,00364. Khoảng cách với bài báo vẫn lớn hơn mức thay đổi giữa hai phân hoạch. Hai lần chia lại củng cố kết luận thực nghiệm rằng cấu hình đã chốt đạt dung sai 0,1 trên HMDD v3.2. Bằng chứng này chỉ bao phủ hai phân hoạch của cùng dữ liệu, với cùng quy tắc lấy âm và chọn checkpoint. Kết luận về giao thức của tác giả vẫn là tái hiện một phần vì chưa có fold và scorer gốc.

Chạy `python -B paper_repro/check_v32_second_partition.py` để chấm lại. Cờ `--check-split` kiểm ID và cờ `--fold N` chạy một fold nếu chưa có tệp kết quả (N từ 0 đến 4). [Ma trận giao giữa hai phân hoạch, chỉ số từng fold và phép chấm bỏ âm chung](../paper_repro/evidence/table4-v32/native-scalar-full-count-second-partition.json)

## Bảng 4 v3.2 · Ảnh hưởng của việc dùng ID validation và test khi lấy âm huấn luyện

Trong phép thử trên phân hoạch 42, bộ lấy mẫu R4 loại các cặp dương fit rồi loại thêm mọi cặp thuộc validation, test dương, các lượt test âm R4 và các danh sách âm validation/test đơn. Câu hỏi là cấu hình DHGCMDA đã chốt đạt kết quả nào khi bộ lấy mẫu chỉ biết tập fit. Nhánh mới chỉ nhận danh sách bộ ba train và rút đều không hoàn lại từ các cặp chưa có nhãn dương trong danh sách đó. Giữ nguyên tỷ lệ mười cặp âm cho một cặp dương fit, seed rút mẫu, seed mô hình, đồ thị khởi tạo và các tham số huấn luyện. Mỗi nhánh tự chọn epoch và ngưỡng F1 trên cùng tập validation. Mốc epoch 30 là đối chứng phụ.

Đơn vị lấy âm trong hạng tử tồn tại là cặp miRNA–bệnh. Đơn vị chấm là bộ ba gồm cả loại bằng chứng. Khi bỏ mặt nạ, một cặp có thể được học như âm ở hạng tử tồn tại rồi xuất hiện ở một bộ ba dương test. Báo cáo phép chấm chính trên tất cả ID và phép chấm phụ chỉ giữ các bộ ba dương và âm có cặp chưa bị nhánh nào lấy làm âm huấn luyện. Ở phép phụ, dùng cùng tập con cho hai nhánh, giữ ngưỡng validation riêng và cân lại tổng trọng số âm bằng số dương trong từng lượt chấm. Thành phần các loại và độ khó có thể thay đổi khi lọc, nên cần đọc riêng hai phép chấm.

Bài báo mô tả CVtriplet bằng cách lấy số bộ ba chưa ghi nhận bằng số bộ ba dương test và dùng các mẫu chưa ghi nhận khác trong tập huấn luyện. Đoạn mô tả ở trang 14 phân biệt các mẫu ở cấp bộ ba nhưng để ngỏ cách xử lý hai bộ ba khác loại cùng một cặp miRNA–bệnh khi tạo nhãn âm cho hạng tử tồn tại. Đây là giới hạn khi dùng đối chứng này để suy ra quy trình của tác giả. [Bản xuất bản, trang 14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=14)

| ID mà bộ lấy mẫu âm huấn luyện sử dụng | Bộ âm test | AUC | AUPR | F1 theo ngưỡng validation |
|---|---|---:|---:|---:|
| Train, validation và test R4 | TDRC | 0,88975 | 0,88712 | 0,81195 |
| Chỉ train | TDRC | 0,89042 | 0,88777 | 0,81378 |
| Train, validation và test R4 | R4 | 0,88986 | 0,88799 | 0,81165 |
| Chỉ train | R4 | 0,89059 | 0,88885 | 0,81346 |
| Bảng 4 v3.2 | Bộ âm gốc chưa xác minh | 0,91810 | 0,92710 | 0,86740 |

Giá trị là trung bình đều năm fold sau khi lấy trung bình mười lượt âm mỗi fold. Nhánh chỉ dùng train chọn epoch 40, 40, 30, 30, 40 và dừng ở 140, 140, 130, 130, 140. Bốn fold đầu chọn cùng epoch với đối chứng. Hai nhánh dùng chung 218.114 trong 337.700 lượt cặp âm mỗi nhánh, tính theo cặp trong từng fold. Ở nhánh chỉ dùng train, 4.773/11.748 bộ ba dương test (40,63%) có cặp được lấy làm âm cho hạng tử tồn tại. Nhánh đối chứng có 0 trường hợp như vậy.

Trên âm TDRC, bỏ bước đọc ID validation và test làm AUC trung bình tăng 0,00068, AUPR tăng 0,00065 và F1 tăng 0,00183. AUC và AUPR giảm ở hai trong năm fold. Tại epoch 30 cố định, F1 đổi chiều, giảm 0,00079 trên TDRC và 0,00104 trên R4. Riêng trên 6.975 bộ ba dương còn lại và các âm test có cặp chưa bị nhánh nào lấy làm âm huấn luyện, mức chênh AUC/AUPR/F1 ở checkpoint được chọn là +0,00073/+0,00051/+0,00116 trên TDRC. Cả hai phép chấm đo tác động của việc thay toàn bộ chính sách lấy mẫu ở một phân hoạch và một seed lấy mẫu. Chúng chưa tách riêng tác động của 4.773 trường hợp chồng lấn.

**Giới hạn của cách giải thích bằng ngưỡng.** Giữ nguyên checkpoint, điểm tích xác suất và từng lượt test. Khi dùng nhãn test để duyệt mọi ngưỡng phân loại, giữ nguyên các nhóm đồng điểm và chọn ngưỡng thuận lợi nhất riêng cho từng lượt, F1 trung bình tối đa của nhánh chỉ dùng train đạt 0,81721 trên TDRC và 0,81671 trên R4. Số công bố 0,86740 vẫn cao hơn các cận lần lượt 0,05019 và 0,05069. Kết luận về ngưỡng chỉ áp dụng cho các điểm, ID và cách gộp trong phép thử này.

**Quyết định.** Khép đối chứng lấy âm huấn luyện trên phân hoạch 42. Cấu hình chỉ đọc ID train ở bước lấy âm vẫn đạt dung sai 0,1 cho cả ba chỉ số trên cả hai bộ âm. Riêng trên TDRC, khoảng cách tới số công bố là 0,02768 AUC, 0,03933 AUPR và 0,05362 F1. Kết luận chung vẫn là tái hiện một phần theo giao thức độc lập. Việc lựa chọn giữa hai chính sách lấy âm trong đối chứng này chỉ làm thay đổi một phần nhỏ của khoảng cách quan sát được.

Chạy `python -B paper_repro/check_v32_fit_only_negatives.py` để chấm lại từ các tệp điểm của hai nhánh. Cờ `--fold N` huấn luyện nhánh chỉ dùng train nếu fold N chưa có kết quả. [Điểm từng fold, số cặp trùng, cận F1 và phân rã AUC](../paper_repro/evidence/table4-v32/native-fit-only-negatives-split42.json)

## Bảng 4 v3.2 · Năm ngưỡng theo loại có giải thích được F1 công bố?

Giữ nguyên tích xác suất tồn tại và xác suất của loại được truy vấn, ID test và checkpoint do validation chọn trong từng fold. Nhánh chính là phân hoạch 42 với bộ lấy mẫu âm huấn luyện chỉ đọc train. Hai đối chứng là cấu hình dùng mặt nạ R4 trên phân hoạch 42 và 1234. Với mỗi cấu hình, chấm đủ năm fold, mười lượt âm TDRC và mười lượt R4 mỗi fold. Đoạn mô tả CVtriplet ở trang 14 liệt kê F1 nhưng chưa xác định ngưỡng hay cách gộp theo loại. [Bản xuất bản, trang 14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=14)

| Cách tính F1 trên nhánh chính | TDRC, ngưỡng validation | TDRC, cận dùng nhãn test | R4, ngưỡng validation | R4, cận dùng nhãn test |
|---|---:|---:|---:|---:|
| Gộp TP, FP, FN, một ngưỡng chung | 0,81378 | 0,81721 | 0,81346 | 0,81671 |
| Gộp TP, FP, FN, năm ngưỡng cùng tối ưu F1 gộp | 0,81686 | 0,82567 | 0,81660 | 0,82577 |
| Trung bình đều F1 năm loại, năm ngưỡng | 0,77144 | 0,78742 | 0,76910 | 0,78684 |
| Trung bình F1 theo số bộ ba dương từng loại, năm ngưỡng | 0,81616 | 0,82559 | 0,81592 | 0,82574 |

Ở hai dòng cuối, mỗi ngưỡng tối ưu F1 của loại tương ứng. Cả bốn dòng giữ nguyên thành phần loại trong từng lượt test 1:1, sau đó lấy trung bình đều theo lượt rồi theo fold. Các cột dùng nhãn test cho phép chọn lại ngưỡng riêng ở từng lượt. Mọi ngưỡng phân biệt, kể cả dự đoán rỗng, đều được xét và các mẫu đồng điểm luôn nhận cùng quyết định trong một loại. Cực đại F1 gộp dùng phép quy hoạch động đã kiểm trên v2.0, kèm chứng nhận tối ưu bằng số nguyên cho từng lượt. Kiểm thêm trên 32 bộ điểm nhỏ gồm năm loại có điểm hòa cho cùng F1 với vét cạn mọi tổ hợp ngưỡng.

Nếu còn cho chọn lượt âm thuận lợi nhất trong 20 lượt của mỗi fold, cận của nhánh chính là 0,83182 với F1 gộp, 0,79645 với trung bình đều và 0,83183 với trung bình theo số dương. Trên hai đối chứng dùng mặt nạ, giá trị lớn nhất trong các cận cùng cách tính là 0,83181 (seed 42) và 0,83232 (seed 1234). Do đó **khoảng cách nhỏ nhất đến 0,86740 trong ba cấu hình là 0,03508 sau khi làm tròn** khi chọn một cách gộp cố định trong các cách đã kiểm. Kết luận bao phủ cả phép đổi thang điểm tăng nghiêm ngặt riêng cho từng loại rồi áp ngưỡng chung, vì quyết định cuối vẫn tương đương một ngưỡng trong mỗi loại.

**Vị trí sai số.** Với năm ngưỡng tối ưu F1 gộp trên validation, tissue chiếm 31,05% tổng FP + FN trên TDRC và 30,46% trên R4. Circulation lần lượt chiếm 26,33% và 26,59%. Epigenetics có F1 khi dùng ngưỡng tối ưu riêng trên validation thấp nhất (0,64523 trên TDRC), nhưng chỉ chiếm 5,69% tổng lỗi ở phép chấm F1 gộp trên TDRC. Tỷ trọng tính từ tổng số lỗi năm fold sau khi lấy trung bình mười lượt âm trong fold. Tổng này mô tả gánh nặng lỗi quan sát, không quy đổi trực tiếp thành phần đóng góp vào độ lệch F1 so với tác giả.

Trong các dương giả tissue, 91,86% trên TDRC và 91,24% trên R4 đến từ cặp miRNA–bệnh chưa có bất kỳ loại liên kết nào được ghi nhận trong HMDD v3.2. Mẫu số ở đây là số dương giả tissue. Nếu lấy mẫu số là toàn bộ truy vấn âm tissue trên các cặp chưa ghi nhận, tỷ lệ bị gọi dương tương ứng là 44,84% và 43,09%. Với circulation, tỷ lệ bị gọi dương cùng cách tính là 24,84% và 25,20%. Trạng thái cặp dùng toàn bộ nhãn HMDD để mô tả lỗi sau khi chấm. “Dương giả” ở đây được xác định theo nhãn của bộ đánh giá, vốn dùng các bộ ba chưa ghi nhận làm âm.

**Quyết định.** Khép giả thuyết chỉ thay ngưỡng theo loại hoặc cách trung bình F1 là đủ để đạt số công bố trên các dự đoán hiện có. Cận trên phụ thuộc vào thứ hạng trong từng loại, tập ID và các checkpoint đã lưu. Phép thử chưa xác định F1 của scorer gốc hoặc kết quả trên mẫu âm khác. Câu hỏi tiếp theo là hai đầu xác suất tồn tại và xác suất loại đóng góp thế nào vào điểm tissue trên những cặp chưa ghi nhận bị gọi dương. Chạy `python -B paper_repro/check_v32_triplet_type_thresholds.py` để chấm lại. [Kết quả 300 lượt, cận từng fold và sai số theo loại](../paper_repro/evidence/table4-v32/native-type-threshold-bounds.json)

## Bảng 4 v3.2 · Thành phần nào đưa điểm tissue qua ngưỡng?

Giữ checkpoint và ngưỡng tissue của phép tối ưu F1 gộp bằng năm ngưỡng trên validation. Trong phần âm, chỉ xét những cặp miRNA–bệnh chưa có loại liên kết nào được ghi nhận trong toàn bộ v3.2. Trong phần dương, chỉ xét bộ ba tissue ngoài fold mà cặp chưa có liên kết dương trong train. Nhánh chính dùng phân hoạch 42 và chỉ đọc train khi lấy âm huấn luyện. Mỗi lượt được chấm riêng, sau đó lấy trung bình đều mười lượt âm rồi năm fold. “Dương giả” và “âm đúng” bên dưới đều theo nhãn của phép đánh giá.

Với mỗi dương giả, ghép với từng âm đúng tissue trong lượt. Bắt đầu từ điểm tích của âm đúng nằm dưới ngưỡng, thay điểm tồn tại, điểm loại tissue, rồi cả hai bằng giá trị của dương giả. Thay cả hai luôn khôi phục quyết định gọi dương ban đầu. Mỗi dương giả có trọng số bằng nhau trong lượt, các âm đúng ghép với nó cũng có trọng số bằng nhau.

| Thành phần đủ để đưa âm đúng qua ngưỡng | TDRC | R4 |
|---|---:|---:|
| Chỉ phép thay điểm tồn tại làm vượt ngưỡng | 84,09% | 84,45% |
| Chỉ phép thay điểm loại tissue làm vượt ngưỡng | 0,32% | 0,35% |
| Thay riêng thành phần nào cũng đủ | 7,35% | 7,17% |
| Phải thay cả hai thành phần | 8,24% | 8,02% |

Khi buộc hai cặp cùng bệnh, trường hợp chỉ phép thay điểm tồn tại làm vượt ngưỡng chiếm 92,48% trên TDRC và 92,45% trên R4. Chỉ 38,21% và 39,08% dương giả có âm đúng cùng bệnh trong từng lượt theo cách lấy trung bình trên. Khi ghép cùng miRNA, tỷ lệ tương ứng là 74,32% và 75,33%, với độ bao phủ 32,90% và 34,54%. Đây là phép thay thành phần trên điểm đã lưu. Tỷ lệ mô tả các so sánh được ghép và phụ thuộc cách chọn điểm tham chiếu.

**Đối chiếu với các bộ ba dương đã ghi nhận.** Trên TDRC, điểm tồn tại trung bình của âm đúng, dương giả và dương đúng lần lượt là 0,0892, 0,2793 và 0,4461. Điểm loại tissue tương ứng là 0,2535, 0,2886 và 0,3056. Khi xếp tất cả dương tissue ngoài fit với các âm chưa ghi nhận, AUC của điểm tồn tại, điểm loại và điểm tích là 0,8337 / 0,7996 / 0,8338 trên TDRC và 0,8397 / 0,8052 / 0,8399 trên R4. Ngay trong nhóm đã vượt ngưỡng, xác suất xếp một dương đúng cao hơn một dương giả trên TDRC, tính nửa điểm khi hòa, là 0,7680 với đầu tồn tại và 0,7668 với điểm tích.

**Kiểm bằng điểm thật của từng cặp.** Với từng đầu riêng, đặt ngưỡng sao cho số truy vấn tissue được gọi dương trên validation bằng chính xác số của điểm tích trong fold. Trên test, dùng riêng đầu tồn tại giữ lại 97,00% số dương giả của điểm tích trên TDRC và 96,96% trên R4, tính trên tổng lượt dương giả. Recall của các dương tissue ngoài fit là 88,38% với điểm tích, 88,56% với đầu tồn tại và 85,31% với đầu loại. Tỷ lệ gọi dương trên các cặp chưa ghi nhận lần lượt là 44,80%, 44,36% và 46,58% trên TDRC. Các tỷ lệ ở đây lấy trung bình đều lượt và fold, trong khi tỷ lệ 44,84% ở phần trước lấy tổng số gọi dương chia tổng số truy vấn.

**Vì sao hai cách lấy âm có tỷ lệ gọi dương khác nhau?** Ở phân hoạch 42, hai nhánh tự chọn năm ngưỡng trên cùng tập validation. Số lượt tissue được gọi dương của nhánh chỉ dùng train là 333, 399, 385, 370, 409 ở fold 0–4. Nhánh dùng mặt nạ R4 có 332, 342, 384, 369, 345. Chênh lệch tập trung ở fold 1 và 4. Giữ nguyên điểm của nhánh mặt nạ và đặt lại ngưỡng tissue của nó để khớp đúng số lượt gọi trên validation của nhánh chỉ dùng train trong từng fold. Trên TDRC, tỷ lệ gọi dương của nhánh mặt nạ tăng từ 35,89% lên 44,43%, so với 44,80% ở nhánh chỉ dùng train. Trên R4, các giá trị tương ứng là 34,38%, 42,95% và 43,07%. Chênh lệch giữa hai nhánh giảm từ 8,91 xuống 0,37 điểm phần trăm trên TDRC và từ 8,68 xuống 0,11 trên R4. Recall ở nhánh mặt nạ cũng chuyển từ 83,14% lên 88,30%, gần mức 88,38% của nhánh chỉ dùng train. Đây là phép kiểm bổ sung được chọn sau khi thấy hai nhánh có tỷ lệ gọi khác nhau. Việc đặt ngưỡng dùng riêng số lượt gọi trên validation.

**Quyết định.** Trên các checkpoint đã kiểm, thành phần tồn tại chi phối đa số so sánh vượt ngưỡng tissue trên cặp chưa ghi nhận, đồng thời có khả năng xếp dương tissue đã ghi nhận cao hơn các cặp này. Kết quả định vị hành vi của scorer hiện tại. Việc quy sai lệch F1 so với bài báo cho đầu tồn tại vẫn cần điểm hoặc giao thức đối ứng của tác giả. Câu hỏi có thể kiểm tiếp ngay từ validation là vì sao cực đại F1 gộp chọn số lượt tissue chênh 57 và 64 ở fold 1 và 4 sau khi đổi chính sách lấy âm. [Tệp chấm 300 lượt và số liệu từng fold](../paper_repro/evidence/table4-v32/native-tissue-call-components.json) · [Mã chấm lại](../paper_repro/check_v32_tissue_calls.py)

## Bảng 4 v3.2 · Vì sao số lượt gọi tissue trên validation đổi mạnh ở fold 1 và 4?

Trên phân hoạch 42, cố định lần lượt mọi số lượt gọi tissue khả thi trên validation. Ở từng số lượt, tối ưu lại bốn ngưỡng còn lại để đạt F1 gộp cao nhất trên đủ năm loại. Duyệt theo nhóm đồng điểm, có xét trường hợp không gọi mẫu nào. Tử số và mẫu số của mỗi cực đại được lưu và kiểm bằng số nguyên. Kiểm riêng trên 25 bộ điểm nhỏ có điểm hòa cho kết quả trùng vét cạn ở mọi số lượt gọi. Phân tích dùng cùng ID validation cho cả hai nhánh và dùng các checkpoint đã lưu.

| Fold | Nhánh lấy âm | Epoch chọn | Lượt tissue tại đỉnh duy nhất | F1 gộp validation tại đỉnh | F1 khi dùng số lượt của nhánh kia | Số dương thêm khi mở từ mức thấp lên mức cao |
|---|---|---:|---:|---:|---:|---:|
| 1 | Mặt nạ R4 | 40 | 342 | 0,82575 | 0,82423 | 22/57 |
| 1 | Chỉ dùng train | 40 | 399 | 0,82598 | 0,82341 | 26/57 |
| 4 | Mặt nạ R4 | 50 | 345 | 0,82167 | 0,81934 | 24/64 |
| 4 | Chỉ dùng train | 40 | 409 | 0,82969 | 0,82501 | 31/64 |

**Vì sao vài nhãn có thể đổi quyết định?** Với F1 gộp bằng F, nếu giữ bốn loại khác cố định và tăng thêm K lượt gọi tissue, F1 tăng khi tỷ lệ dương trong K lượt đó lớn hơn F/2. Ở các nghiệm trong bảng, F/2 xấp xỉ 41%. Trên fold 1, hai tỷ lệ là 38,60% và 45,61%. Trên fold 4, chúng là 37,50% và 48,44%. Do thứ hạng cục bộ khác nhau, phần mở rộng nằm ở hai phía của mức hòa vốn. Tối ưu lại bốn loại còn lại vẫn cho hai đỉnh khác nhau như bảng. Ở cả năm fold, phép đổi chéo bốn danh sách điểm của các loại khác giữ nguyên số lượt tại đỉnh của nhánh cung cấp điểm tissue.

**Mức thay đổi thứ hạng.** Trên fold 1, Spearman giữa hai danh sách tissue là 0,99879. Khi cùng gọi 342 lượt, hai nhánh có 338 ID chung. Khi cùng gọi 399 lượt, có 396 ID chung. Trên fold 4, Spearman là 0,98348 và số ID chung lần lượt là 328/345 và 391/409. Ở mỗi nhánh của hai fold, số lượt tối ưu là duy nhất. Khi cho phép hụt F1 tối đa 0,001, các số lượt khả thi ở fold 1 nằm trong 341–361 cho mặt nạ và 394–406 cho nhánh chỉ dùng train. Fold 4 tương ứng là 320–349 và 369–413. Đây là khoảng từ nhỏ nhất đến lớn nhất, có thể có số lượt ở giữa vượt dung sai. Mức hụt lớn nhất trong đoạn giữa hai đỉnh đạt 0,00671 ở fold 4.

![Đường F1 gộp validation ở fold 1 và 4 theo số lượt gọi tissue](../paper_repro/evidence/table4-v32/native-tissue-validation-profile.png)

**Đối chứng epoch.** Ở epoch 30 của cùng hai lượt huấn luyện, fold 1 chọn 401 và 403 lượt, fold 4 chọn 393 và 386 lượt (thứ tự mặt nạ rồi chỉ dùng train). Tới epoch 40, fold 1 tách thành 342 và 399 dù hai nhánh vẫn ở cùng epoch. Fold 4 dùng hai epoch khác nhau ở checkpoint được chọn, nên độ lệch 64 lượt ở đó bao gồm cả khả năng ảnh hưởng của việc chọn epoch. Ba fold còn lại chỉ chênh một lượt tại checkpoint được chọn.

**Kết luận.** Trên hai fold đã nêu, thay đổi nhỏ trong thứ tự các nhãn quanh ngưỡng đủ làm cực đại F1 chuyển sang một số lượt gọi khác xa. Việc chuyển sang số lượt của nhánh kia làm F1 gộp giảm 0,00152–0,00468. Kết quả giải thích sự thay đổi số lượt tissue của scorer nội bộ và khép câu hỏi này trên phân hoạch 42. Điểm F1 test của bài báo vẫn là đại lượng khác. [Đường F1 chính xác và giao ID ở từng fold](../paper_repro/evidence/table4-v32/native-tissue-validation-profile.json) · [Mã chấm lại](../paper_repro/check_v32_tissue_validation_profile.py)

## Bảng 4 v3.2 · Một lượt âm mới từ toàn bộ bộ ba chưa ghi nhận có thể giải thích khoảng cách không?

Trang 14 mô tả tập test CVtriplet gồm các bộ ba dương của fold và số bộ ba chưa ghi nhận được lấy ngẫu nhiên bằng số dương. Phân tích này xét cách hiểu cụ thể là rút đều, không hoàn lại trong từng lượt. Giữ phân hoạch 42, nhánh chỉ dùng train khi lấy âm huấn luyện, checkpoint do validation chọn và điểm bằng tích xác suất tồn tại với xác suất loại. Xét thêm hai tập con để phân biệt bộ ba chưa ghi nhận trên cặp hoàn toàn chưa có loại nào với bộ ba chưa ghi nhận trên cặp đã có bằng chứng loại khác. Mọi phép chấm đều giữ nguyên các dương test của fold. [Bản xuất bản, trang 14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=14)

Khôi phục toàn bộ sáu kênh bằng cách chạy đúng tiền tố huấn luyện đến epoch đã chọn. Ở lượt suy luận theo đúng lịch cập nhật đồ thị, lấy tensor trước khi evaluator lọc theo danh sách ID. Kiểm khớp từng phần tử với sáu kênh đã lưu, chấm lại ngưỡng validation và cả hai bộ mười lượt âm. Mỗi tensor phủ 411 miRNA × 271 bệnh. Năm tập dương test hợp thành đúng 11.748 bộ ba đã ghi nhận, mỗi bộ ba xuất hiện một lần.

Với ngưỡng cố định, mỗi lượt rút âm cho số dương giả có phân phối siêu bội. Lấy kỳ vọng F1 trên các số dương giả khả thi. AUC kỳ vọng bằng tỷ lệ thắng của các dương trước toàn bộ ứng viên âm, hòa được nửa điểm. AUPR kỳ vọng lấy tích phân hình thang sau khi tính kỳ vọng precision tại các mức điểm dương. Các kết quả dưới đây lấy kỳ vọng trên lượt rút có tỷ lệ 1:1 trong từng fold, rồi trung bình đều năm fold.

| Quần thể rút âm đều | Số ứng viên | AUC kỳ vọng | AUPR kỳ vọng | F1 kỳ vọng, ngưỡng validation |
|---|---:|---:|---:|---:|
| Bảng 4 HMDD v3.2 | Chưa xác minh | 0,91810 | 0,92710 | 0,86740 |
| Mọi bộ ba chưa ghi nhận | 545.157 | 0,89125 | 0,88948 | 0,81415 |
| Cặp chưa ghi nhận bất kỳ loại nào | 513.230 | 0,90463 | 0,90662 | 0,82619 |
| Cặp đã có loại khác, loại truy vấn chưa ghi nhận | 31.927 | 0,67613 | 0,68833 | 0,65965 |

Trên 20 lượt âm gốc của hai nguồn, F1 của nhánh này là 0,81378 (TDRC) và 0,81346 (R4), đều gần kỳ vọng 0,81415. Bỏ các cặp đã có bằng chứng loại khác giúp F1 kỳ vọng tăng 0,01204, vẫn còn cách số công bố 0,04121. Hai tập con phân hoạch toàn bộ ứng viên. Do AUC là trung bình theo ứng viên âm khi giữ nguyên dương, cho phép thay tỷ trọng hai tập con tùy ý riêng từng fold vẫn chỉ đạt AUC kỳ vọng cao nhất 0,90463 nếu giữ cách rút đều bên trong mỗi tập con. Mức này còn cách AUC công bố 0,01347.

**Cận xác suất của một lượt mới.** Sự kiện cần xét là F1 trung bình năm fold đạt ít nhất 0,86735, biên dưới để làm tròn thành 0,8674. Phân bổ một mức đích cho từng fold sao cho trung bình đúng bằng 0,86735. Nếu F1 trung bình đạt đích, ít nhất một fold phải đạt mức riêng của nó. Cộng các xác suất đuôi siêu bội cho một cận trên, không cần giả định các fold độc lập. Với ngưỡng validation và toàn bộ 545.157 ứng viên, xác suất này nhỏ hơn **4,93 × 10⁻⁵³**.

Ngay cả khi được chọn lại một ngưỡng chung thuận lợi nhất bằng nhãn test trong từng lượt, cận vẫn nhỏ hơn **1,21 × 10⁻⁴⁷** với một lượt mỗi fold và **1,21 × 10⁻⁴⁶** nếu được chọn một trong mười lượt mỗi fold. Phép tính xét mọi mức điểm có dương test, giữ nguyên các nhóm đồng điểm và cộng cận trên trên các ngưỡng khả thi. Đây là cận cho việc rút mẫu đều. Nếu cố ý chọn các âm có điểm thấp, số lượng ứng viên cho phép F1 trung bình đạt đến 0,91130 ngay tại ngưỡng validation. Vì vậy 0,8674 vẫn khả thi về số học trên các điểm này.

**Nếu ghép theo loại bằng chứng.** Giữ số âm mỗi loại bằng đúng số dương của loại đó trong fold, rút đều không hoàn lại riêng từng loại, rồi gộp mọi bộ ba và dùng cùng một ngưỡng validation. AUC kỳ vọng tính theo tỷ trọng từng loại âm. Với F1, lấy phân phối số dương giả bằng phép chập năm phân phối siêu bội độc lập trong một fold. AUPR được ước lượng riêng từ 512 lượt mô phỏng mỗi fold và mỗi quần thể.

| Quần thể rút âm khi ghép theo loại | AUC kỳ vọng | AUPR mô phỏng (sai số chuẩn Monte Carlo) | F1 kỳ vọng |
|---|---:|---:|---:|
| Mọi bộ ba chưa ghi nhận | 0,86838 | 0,86192 (0,00010) | 0,79763 |
| Cặp chưa ghi nhận bất kỳ loại nào | 0,88245 | 0,88237 (0,00009) | 0,80799 |

Ghép theo loại làm F1 kỳ vọng trên toàn bộ ứng viên giảm thêm 0,01652 so với rút đều không phân loại. Cả hai cách hiểu tỷ lệ 1:1 vẫn đạt dung sai tuyệt đối 0,1 trên toàn bộ ứng viên. Khi buộc mọi âm phải lấy từ cặp đã có loại khác, cả ba chỉ số đều vượt dung sai. Sai số Monte Carlo trong bảng chỉ phản ánh số lượt mô phỏng khi giữ điểm cố định.

**Kiểm chứng và quyết định.** Các tensor khớp đúng sáu kênh ở 206.213 lượt cặp–fold đã lưu tại epoch 40, 40, 30, 30, 40. Kiểm công thức F1 cố định ngưỡng và cận chọn ngưỡng test với toàn bộ 210 lượt rút trên một ví dụ nhỏ có điểm hòa. Kiểm thêm AUC và F1 ghép theo loại bằng vét cạn 243 lượt trên năm loại. Trong phép kiểm này, đổi số học trọng số đối chiếu sang float64 để bộ đếm của scikit-learn trên Windows chứa được tổng trọng số của quần thể v3.2.

Khép giả thuyết chỉ đổi seed rút âm đều là đủ giải thích F1 Bảng 4 trên cấu hình và phân hoạch này. Quy tắc tạo quần thể âm có ảnh hưởng đáng kể và cần đi kèm mọi kết quả tái hiện. Các phép kiểm vẫn để mở khả năng tác giả dùng quần thể, checkpoint, fold hoặc cách tính điểm khác. Chạy `python -B paper_repro/check_v32_negative_population.py` để chấm cả năm tensor. Cờ `--fold N` khôi phục tensor của fold còn thiếu. [Kết quả và cận xác suất theo fold](../paper_repro/evidence/table4-v32/native-fit-only-negative-population.json) · [Mã khôi phục và chấm](../paper_repro/check_v32_negative_population.py)

## Bảng 4 v3.2 · Chấm điểm tồn tại của cặp hay điểm của từng bộ ba?

Nhánh nhị phân của evaluator phát hành dùng cột 0 khi tính AUC, AUPR và F1. Khi áp vào CV bộ ba, lựa chọn này gán cùng điểm tồn tại cho cả năm loại của một cặp. Phép đối chiếu giữ năm checkpoint đã chọn theo AUPR validation của điểm liên hợp trên phân hoạch 42, 11.748 dương test và nhãn của từng bộ ba. Mỗi cách chấm chọn ngưỡng F1 riêng trên cùng validation. Bảng dưới lấy kỳ vọng trên một lượt rút âm đều 1:1 trong fold rồi trung bình đều năm fold. [Evaluator phát hành, nhánh chấm nhị phân](../faithful_repro/independent_v20_release_20261116/pinned_release/main_experiments_hetero1.py#L1072)

| Quần thể âm | Điểm dùng để chấm | AUC | AUPR | F1 |
|---|---|---:|---:|---:|
| Bảng 4 công bố | Chưa xác minh | 0,91810 | 0,92710 | 0,86740 |
| Mọi bộ ba chưa ghi nhận | Tồn tại × xác suất loại | 0,89125 | 0,88948 | 0,81415 |
| Mọi bộ ba chưa ghi nhận | Tồn tại | 0,87356 | 0,87459 | 0,80052 |
| Cặp chưa ghi nhận loại nào | Tồn tại × xác suất loại | 0,90463 | 0,90662 | 0,82619 |
| Cặp chưa ghi nhận loại nào | Tồn tại | 0,89154 | 0,90156 | 0,81318 |
| Cặp đã có loại khác | Tồn tại × xác suất loại | 0,67613 | 0,68833 | 0,65965 |
| Cặp đã có loại khác | Tồn tại | 0,58447 | 0,59615 | 0,64030 |

Trên toàn bộ ứng viên âm, bỏ thành phần xác suất loại làm giảm cả ba chỉ số ở từng fold. AUC trung bình giảm 0,01769, AUPR giảm 0,01489, F1 giảm 0,01363. Nhóm cặp đã có loại khác chứa 31.927/545.157 ứng viên (5,86%), nhưng đóng góp 30,34% mức giảm AUC. Tỷ lệ đóng góp tính từ mức giảm AUC trong nhóm nhân tỷ trọng ứng viên, chia cho mức giảm toàn bộ. Trên mỗi fold, chênh AUC cũng đã được khôi phục độc lập từ thay đổi số so sánh thắng và hòa với từng ứng viên âm.

Khi buộc so hai loại trên **cùng cặp**, có 38.658 so sánh giữa một bộ ba dương test và một loại chưa ghi nhận cho chính cặp đó. Điểm tồn tại hòa trong mọi so sánh. Điểm liên hợp xếp loại dương cao hơn loại chưa ghi nhận với tỷ lệ 74,14% trung bình đều theo fold, tính nửa điểm khi hòa. AUC 0,58447 trong hàng cuối dùng điểm tồn tại là phép so với quần thể âm trên các cặp đã có loại khác, trong đó dương và âm có thể thuộc hai cặp khác nhau.

**Kiểm bằng mã phát hành.** Gọi trực tiếp `Metric_fun.get_metrics` từ Git `06f9ba3` trên cột 0, với vector nhãn bộ ba của từng lượt test đã khóa. SHA-256 của mã khớp manifest phát hành. Trung bình 5 fold × 10 lượt TDRC cho AUC/AUPR/F1 bằng 0,87310 / 0,87352 / 0,80330. Trên R4, ba số tương ứng là 0,87267 / 0,87352 / 0,80258. Hai chỉ số diện tích khớp phép tính từ thứ hạng trong sai số 10⁻¹² trên cả 100 lượt. Hàm phát hành chọn ngưỡng F1 bằng nhãn test của từng lượt. Nếu dùng ngưỡng chọn trên validation, F1 của chính cột 0 là 0,80045 trên TDRC và 0,79960 trên R4.

Khi giữ cột 0 và rút đều từ toàn bộ ứng viên âm, kể cả cho phép chọn một ngưỡng sau khi biết nhãn test ở từng fold, xác suất trung bình năm F1 đạt biên làm tròn 0,86735 có cận trên 1,40 × 10⁻⁷⁵ cho một lượt mỗi fold. Cận dùng phân phối siêu bội và cùng phép cộng cận qua các ngưỡng, fold như mục ngay trước. Nó chỉ áp dụng khi giữ nguyên điểm và tập dương.

**Quyết định.** Giữ tích điểm tồn tại và xác suất loại làm phép chấm chính cho tái hiện độc lập CV bộ ba v3.2. Cách chấm này phân biệt được các loại trong cùng cặp và gần cả ba số Bảng 4 hơn cột 0 trong thí nghiệm đối ứng. Trên v2.0 từng thấy chiều ngược lại ở ba chỉ số toàn quần thể. Hai phiên bản dùng các checkpoint và dữ liệu khác nhau, nên sự khác biệt giữa chúng chưa xác định scorer của tác giả. Chạy `python -B paper_repro/check_v32_population_heads.py` để chấm lại từ năm tensor. [Kết quả theo fold và quần thể, kèm hash mã phát hành](../paper_repro/evidence/table4-v32/native-fit-only-population-heads.json)

## Bảng 4 v3.2 · Ảnh hưởng của việc đếm một cặp nhiều lần trong CV bộ ba

Trên phân hoạch 42, 11.748 bộ ba dương test tương ứng với 10.994 lượt cặp–fold và 8.735 cặp miRNA–bệnh phân biệt. Có 1.822 cặp xuất hiện ở nhiều fold test do mang nhiều loại bằng chứng, đóng góp 4.081 lượt cặp–fold. 6.913 cặp còn lại chỉ xuất hiện ở một fold test và vắng trong nhãn dương của cả train lẫn validation ở fold đó. Trong nhóm 4.081 lượt có trùng cặp, 3.810 lượt có nhãn dương khác trong train và 271 lượt chỉ có nhãn dương khác trong validation. Mọi bộ ba test riêng lẻ đều nằm ngoài nhãn dương train/validation.

**Đối chiếu trực tiếp trên điểm liên hợp.** Giữ năm checkpoint, ngưỡng validation từng fold và quần thể 545.157 bộ ba âm. Ở phép chấm mỗi cặp một lần, chọn đều một loại trong các nhãn **dương test** của chính cặp đó, độc lập giữa các cặp. Rút đều âm không hoàn lại sao cho tỷ lệ 1:1 đúng với số dương được chấm. Hai hàng cuối dùng cùng quần thể âm và cùng ngưỡng, chỉ thay nhóm cặp dương. Trạng thái trùng cặp chỉ xét nhãn dương train và validation, không xét việc bộ lấy mẫu âm huấn luyện có rút cặp đó hay không.

| Nhóm dương và đơn vị chấm | AUC | AUPR | F1 |
|---|---:|---:|---:|
| Bài báo, Bảng 4 v3.2 | 0,91810 | 0,92710 | 0,86740 |
| Tất cả bộ ba dương test | 0,89125 | 0,88948 | 0,81415 |
| Một loại dương test cho mỗi cặp trong fold | 0,88686 | 0,88518 | 0,80894 |
| Một loại mỗi cặp, chỉ cặp vắng trong train và validation dương | 0,84476 | 0,83598 | 0,75893 |
| Một loại mỗi cặp, chỉ cặp đã có loại khác trong train hoặc validation dương | 0,95818 | 0,95140 | 0,88482 |

AUC kỳ vọng tính bằng cách cho các loại dương trong một cặp chia đều trọng số của cặp. Với F1, mỗi cặp có xác suất vượt ngưỡng bằng tỷ lệ loại dương test của nó vượt ngưỡng. Chập các phân phối Bernoulli này để lấy phân phối số dương đúng, sau đó tính kỳ vọng F1 cùng phân phối siêu bội của số dương giả. AUPR cho các hàng chọn một loại được ước lượng bằng 512 lượt mỗi fold, với sai số chuẩn Monte Carlo của trung bình năm fold lần lượt là 0,00010, 0,00016 và 0,00012. Kiểm độc lập các phép tính trên ví dụ có 120 kết quả lấy mẫu có thể liệt kê đủ và có điểm hòa.

**Vì sao hai nhóm cặp có AUC khác nhau?** Ở cách đếm một loại mỗi cặp, AUC chênh 0,11343 giữa nhóm có và nhóm vắng nhãn dương trong train/validation. Hai nhóm có thành phần khác nhau rõ rệt. Trong 6.913 lượt cặp vắng, có 6.625 lượt chỉ có một loại được ghi nhận trong toàn bộ HMDD v3.2. Theo định nghĩa, cặp chỉ có một loại không thể thuộc nhóm trùng. Ngược lại, cả 611 lượt có từ bốn loại trở lên đều thuộc nhóm trùng.

Chỉ các tầng hai và ba loại có cặp ở cả hai nhóm. Trong từng fold và tầng, tính chênh AUC trên cùng quần thể âm, rồi dùng số lượt cặp của nhóm nhỏ hơn làm trọng số chung cho hai nhóm. Trung bình đều năm fold cho chênh AUC **0,01501**. Chênh lệch riêng từng fold là +0,01228, +0,01891, +0,02779, +0,02001 và −0,00396. Tổng trọng số chung chỉ là 288 lượt cặp, gồm 269 lượt hai loại và 19 lượt ba loại ở nhóm vắng. Mức 0,01501 mô tả vùng mà hai nhóm có thể đối chiếu được. Dữ liệu này chưa tách được tác động nhân quả của việc mô hình từng gặp cặp đó, và việc điều chỉnh ở đây chỉ áp dụng cho AUC.

**Đối chứng với điểm tồn tại.** Nếu giữ âm là các cặp chưa có loại nào được ghi nhận, mỗi cặp âm có năm bộ ba cùng điểm. Đếm bộ ba cho AUC/AUPR/F1 bằng 0,89154 / 0,90156 / 0,81318. Đếm mỗi cặp dương và âm đúng một lần trong quần thể của fold, giữ ngưỡng cũ, cho 0,88598 / 0,89574 / 0,80843. Chọn lại ngưỡng bằng các cặp validation phân biệt, sau khi loại các cặp âm validation đã có bằng chứng loại khác, chỉ đổi ngưỡng ở fold 1 và đưa F1 trung bình tới 0,80801. Hai phép dùng điểm tồn tại và điểm liên hợp có quần thể âm riêng như đã nêu trong từng phép.

**Quyết định.** Giữ đơn vị bộ ba cho đối chiếu chính. Đếm mỗi cặp một lần làm F1 của điểm liên hợp giảm 0,00522 và không khép khoảng cách tới Bảng 4. Khi đổi mục tiêu sang các cặp vắng nhãn dương trong cả train và validation, F1 thấp hơn số công bố 0,10847, vượt dung sai 0,1. Cần ghi rõ nhóm dương khi diễn giải mức độ tái hiện. [Kết quả từng fold và theo số loại bằng chứng](../paper_repro/evidence/table4-v32/native-fit-only-pair-units.json) · [Mã chấm lại](../paper_repro/check_v32_triplet_pair_units.py)

## Bảng 4 v3.2 · Cùng một bộ ba khi loại khác của cặp xuất hiện trong train

Phép so trước có chênh AUC thô 0,11343 giữa **hai nhóm cặp khác nhau** trên phân hoạch 42. Ở đây, ghép đúng ID miRNA–bệnh–loại giữa hai phân hoạch seed 1234 và 42. Cả hai lượt dùng cấu hình học một nhãn, đếm trọng số từ đủ nhãn và bộ lấy âm theo mặt nạ R4, là chính sách có sẵn ở cả hai phân hoạch. Đã dựng lại và kiểm hash các cặp âm huấn luyện. Không có cặp dương test nào nằm trong danh sách âm huấn luyện của fold tương ứng.

Cả hai phân hoạch đều chấm ngoài fold đúng 11.748 ID dương. Có 849 bộ ba thuộc 455 cặp thỏa điều kiện so sánh: ở một lần chia, cặp vắng nhãn dương trong cả train lẫn validation; ở lần chia còn lại, một loại khác của cặp có trong train. Những lần chỉ có loại khác trong validation được ghi riêng. Với mỗi bộ ba dương, tính tỷ lệ thắng khi so điểm của nó với từng bộ ba âm, tính nửa điểm khi hòa. Trong mỗi lượt TDRC lấy 2.349 ID âm đầu tiên, là phần chung đã kiểm trùng cả ID lẫn thứ tự trên cả mười fold của hai phân hoạch. Trung bình mười lượt cho một giá trị xếp hạng trên mỗi bộ ba. Bảng dưới lấy trung bình theo bộ ba, cùng chiều có nhãn khác trong train trừ vắng nhãn dương.

| Nhóm so sánh tại checkpoint do validation chọn | Bộ ba | Khi cặp vắng | Khi train có loại khác | Chênh lệch |
|---|---:|---:|---:|---:|
| Tất cả ID đổi trạng thái | 849 | 0,93753 | 0,94486 | +0,00733 |
| Chỉ seed 42 có loại khác trong train | 427 | 0,94528 | 0,94903 | +0,00375 |
| Chỉ seed 1234 có loại khác trong train | 422 | 0,92969 | 0,94064 | +0,01095 |
| Cùng chỉ số fold và cùng seed mô hình | 163 | 0,93308 | 0,94235 | +0,00927 |

Điểm tích cải thiện thứ hạng ở 54,42% trong 849 bộ ba. Khi cho mỗi cặp trọng số bằng nhau, chênh lệch là +0,00818. Ở epoch 30 cố định cho cả hai lượt, chênh lệch theo bộ ba là +0,00647. Khi giữ riêng các âm có cùng loại truy vấn với bộ ba dương, chênh lệch tại checkpoint được chọn là +0,00887. Chấm riêng đầu tồn tại cho +0,00882, riêng đầu xác suất loại cho +0,00001 trên tập âm chung. Các con số theo đầu là thay đổi thứ hạng của từng cách chấm, không cộng được thành chênh lệch của điểm tích.

**Độ nhạy với cặp checkpoint và thành phần ID.** Cả 25 tổ hợp fold cũ × fold mới đều có ID đổi trạng thái theo hai chiều. Trong từng tổ hợp, lấy trung bình đều hiệu ứng hai chiều rồi dùng số ID của chiều ít mẫu hơn làm trọng số giữa các tổ hợp. Chênh còn +0,00776, dương ở 22/25 tổ hợp. Với 5.000 lượt lấy lại mẫu theo cụm và giữ nguyên các checkpoint cùng danh sách âm, khoảng phân vị 95% của chênh lệch thô là [0,00304; 0,01178] khi lấy theo cặp, [0,00286; 0,01218] khi lấy theo miRNA và [0,00314; 0,01266] khi lấy theo bệnh. Đây là ba phép kiểm độ nhạy riêng trên cùng tập ID, chưa bao phủ biến động khi huấn luyện lại.

**Quyết định.** Trên các bộ ba đa nhãn có thể tự đối chiếu giữa hai phân hoạch, loại khác của cùng cặp xuất hiện trong train đi kèm mức tăng nhỏ về thứ hạng. Việc ghép cùng ID giữ cố định cả loại truy vấn lẫn số loại được ghi nhận của cặp. Đổi phân hoạch vẫn thay nhiều hàng huấn luyện, trọng số lớp và đồ thị cùng lúc. Vì vậy phép thử chưa xác định tác động nhân quả của một liên kết riêng lẻ. Mức +0,00733 cũng không phải số có thể trừ trực tiếp khỏi AUC hoặc F1 Bảng 4. Chạy `python -B paper_repro/check_v32_paired_fit_exposure.py` để chấm lại. [Ma trận chuyển trạng thái, kết quả theo loại và 25 tổ hợp fold](../paper_repro/evidence/table4-v32/native-paired-fit-exposure.json)

## Bảng 4 v3.2 · Giữ hoặc bỏ nhãn đồng cặp trong cùng fold

Một bộ ba test gồm miRNA, bệnh và loại bằng chứng. Trong CV theo bộ ba, cùng cặp miRNA–bệnh có thể xuất hiện trong train với một loại bằng chứng khác. Để đo hệ quả trên chính bộ ba test ấy, chọn các cặp có đúng hai loại đã ghi nhận, một loại trong train và một loại trong test. Toàn bộ cặp được chọn đều vắng trong tập dương validation. Trong từng nhóm có cùng loại train và loại test, xáo thứ tự bằng seed 611 rồi ghép từng hai cặp. Nếu nhóm có số cặp lẻ, giữ cặp dư ngoài phép so.

Mỗi fold có hai mô hình A và B. Với hai cặp đã ghép, mô hình A bỏ nhãn train của cặp thứ nhất, B bỏ nhãn train của cặp thứ hai. Như vậy mỗi bộ ba có hai kết quả, một khi train có nhãn đồng cặp và một khi train vắng cặp. A và B có cùng số dương theo loại, trọng số loss, seed khởi tạo, ID validation, ID test và ID âm. Cả hai dùng cùng đoạn đầu của danh sách âm huấn luyện R4 ban đầu, theo giới hạn 10 âm trên một cặp dương của mã phát hành. Dựng lại hai ma trận GIP từ các liên kết train còn lại ở mỗi mô hình, giữ hai ma trận tương đồng còn lại, và cập nhật HGT/KNN mỗi năm epoch như cấu hình tham chiếu. Dùng nhãn test để thiết kế phép đối chứng hồi cứu; đây là thí nghiệm về giao thức chia dữ liệu.

Cố định epoch 30 trước khi đọc kết quả. Đối với mỗi bộ ba dương, tính tỷ lệ điểm cao hơn một bộ ba âm (hòa tính nửa điểm), rồi lấy trung bình trên mười lượt lấy âm. Điểm chính là tích của xác suất tồn tại cặp và xác suất loại có điều kiện. Đối chiếu trung bình trên toàn bộ test với AUC tính từ scorer ở cả hai bộ âm, cho cả A, B và mô hình gốc. Fold 0 là pilot. Sau khi đọc pilot, giữ cùng quy tắc để chấm riêng các fold 1–4 của phân hoạch 42.

| Phạm vi | Bộ ba so được | Tỷ lệ thắng trên âm TDRC khi bỏ | Khi giữ | Chênh TDRC | Chênh R4 |
|---|---:|---:|---:|---:|---:|
| Fold 0, pilot | 396 | 0,94579 | 0,94884 | +0,00305 | +0,00304 |
| Fold 1–4, kiểm tra sau pilot | 1.646 | 0,94735 | 0,95094 | +0,00359 | +0,00359 |
| Cả năm fold | 2.042 | 0,94705 | 0,95054 | +0,00349 | +0,00348 |

Trên bốn fold kiểm tra, 1.646 bộ ba thuộc 973 cặp miRNA–bệnh. Chênh trên âm TDRC lần lượt là +0,00304, +0,00368, +0,00458 và +0,00313. Có 61,42% bộ ba xếp hạng cao hơn khi giữ nhãn train. Khoảng phân vị 95% từ 5.000 lần lấy lại mẫu theo cặp là [0,00206; 0,00508], với các mô hình đã huấn luyện và danh sách âm cố định. Phép tính này chỉ mô tả độ nhạy với thành phần cặp trong mẫu. Các fold dùng chung nguồn HMDD và có tập train giao nhau. Chấm riêng xác suất tồn tại cho chênh +0,00468, chấm riêng xác suất loại cho −0,00122. Hai chênh lệch này dùng hai cách xếp hạng khác nhau và không cộng lại thành chênh của điểm tích.

**Quyết định nghiên cứu.** Trong cấu hình đang tái lập, nhãn của loại khác giúp mô hình xếp hạng bộ ba của cùng cặp cao hơn một lượng nhỏ và cùng chiều ở năm fold. Bốn fold kiểm tra cho thấy lợi thế rõ hơn khi chấm khả năng tồn tại cặp; khả năng phân biệt loại bằng chứng vẫn là câu hỏi riêng. Mỗi lượt đổi nhiều cặp cùng lúc và dựng lại đồ thị toàn fold. Kết quả chỉ áp dụng cho nhóm có đúng hai loại và cùng quy tắc ghép. Chênh lệch giữa các mô hình trên nhóm này chưa định lượng được phần chênh AUC hoặc F1 của Bảng 4 do giao thức tác giả gây ra. Giữ kết luận tái hiện một phần.

Đã lưu điểm của mười mô hình tại epoch 30. Chấm lại từ điểm đã lưu bằng `python -B paper_repro/check_v32_companion_pilot.py --summarize`. Để huấn luyện lại một mô hình, dùng `--fold 0 --arm A` với chỉ số fold 0–4 và nhánh A hoặc B. [Kết quả năm fold và độ nhạy theo cặp](../paper_repro/evidence/table4-v32/native-companion-pilot-cv.json)

## Bảng 4 v3.2 · Nhãn đồng cặp có giúp nhận đúng loại bằng chứng?

Dùng cùng 10 mô hình, epoch 30 và các ID ghép ở mục trước. Với mỗi bộ ba dương test, giữ nguyên miRNA và bệnh, rồi so điểm của loại test với từng loại trong ba loại chưa ghi nhận của cặp. Loại dương thứ hai được loại khỏi tập đối chiếu cho cả hai nhánh, kể cả khi nhãn này bị bỏ khỏi train. Tỷ lệ thắng cho nửa điểm khi hòa. Top-1 trong phép chẩn đoán này hỏi loại test có đứng đầu trong bốn ứng viên còn lại hay không. Đã kiểm từng phép so bằng thứ hạng và kiểm điểm tích cho cùng kết quả với điểm loại trên toàn bộ ID. Các loại chưa ghi nhận vẫn có thể là liên kết thật.

| Trên fold 1–4, 1.646 bộ ba của 973 cặp | Tỷ lệ thắng | Tỷ lệ thắng trung bình đều năm loại | Đứng đầu trong bốn ứng viên |
|---|---:|---:|---:|
| Bỏ nhãn đồng cặp khỏi train | 76,448% | 58,245% | 53,827% |
| Giữ nhãn đồng cặp trong train | 76,387% | 58,309% | 53,888% |
| Chỉ xếp theo số bộ ba train của mỗi loại | 80,235% | 57,096% | 59,174% |

Trong 4.938 phép so của bốn fold, 29 phép đổi từ thua sang thắng, 32 từ thắng sang thua và 4.877 giữ thứ tự, không có hòa. Chênh tỷ lệ thắng là −0,061 điểm phần trăm. Khoảng phân vị 95% khi lấy lại mẫu theo 973 cặp là [−0,365; +0,245] điểm phần trăm, có điều kiện trên các mô hình và phép ghép đã dùng. Gộp cả fold thử nghiệm đầu tiên, 30 trên 6.126 phép so tốt lên và 33 xấu đi. Trọng số theo loại cũng ảnh hưởng cách đọc số tổng hợp. Ví dụ, trong nhánh giữ nhãn, tissue thắng 100% trên 526 bộ ba, còn epigenetics thắng 12,07% trên 58 bộ ba. Tần suất train xếp target rất tốt và bỏ lỡ epigenetics trên nhóm này.

**Điểm riêng của từng cặp còn mang thông tin gì?** Trong từng fold và từng mô hình, hoán vị nguyên vector điểm giữa các cặp có cùng loại nhãn đồng cặp và cùng trạng thái giữ/bỏ. Giữ nguyên nhãn truy vấn và tập ứng viên của mỗi cặp. Kỳ vọng được tính chính xác bằng cách lấy trung bình thứ tự từng cặp loại trên toàn bộ vector có thể được gán, kể cả chính vector gốc. Trên fold 1–4, tỷ lệ thắng kỳ vọng là 73,952% khi giữ và 74,020% khi bỏ. Gán đúng vector cho cặp cao hơn kỳ vọng lần lượt 2,435 và 2,428 điểm phần trăm. Các vector mang thông tin gắn với ID cặp sau khi đã kiểm soát theo loại nhãn đồng cặp. Phép này chưa tách được đóng góp riêng của miRNA, bệnh hoặc quan hệ giữa hai thực thể.

**Quyết định.** Khép lại phép đối chứng nhãn đồng cặp trên phân hoạch 42. Lợi thế xếp hạng bộ ba trước mẫu âm của mục trước lặp lại ở cả năm fold. Khi so các loại trong chính cặp đó, phép thử chưa ghi nhận lợi thế nhất quán từ việc giữ thêm nhãn. Đối chứng tần suất cao hơn khi gộp từng bộ ba, còn mô hình cao hơn khi cho các loại trọng số bằng nhau. Các phép đo này áp dụng cho cặp có đúng hai loại đã ghi nhận, với nhiều nhãn train được thay cùng lúc trong mỗi mô hình. Đánh giá tái hiện Bảng 4 vẫn ở mức một phần.

Chạy `python -B paper_repro/check_v32_companion_type_rank.py` để chấm từ điểm đã lưu. [Kết quả theo loại, fold và phép hoán vị](../paper_repro/evidence/table4-v32/native-companion-type-rank.json)

## Bảng 4 · Chấm chung dự đoán ngoài fold trên HMDD v2.0 và v3.2

Giữ nguyên các checkpoint do validation chọn và điểm tích giữa xác suất tồn tại cặp và xác suất loại. Với v2.0 dùng mô hình phát hành và đầu vào bundled; với v3.2 dùng bản chuyển năm loại, phân hoạch 42, lấy âm huấn luyện từ các cặp vắng trong tập dương train. Đã khớp SHA-256 của 10 kho điểm, ngưỡng trên validation và toàn bộ chỉ số tham chiếu theo fold. Mỗi bộ ba dương xuất hiện đúng một lần ngoài fold, tổng cộng 1.679 ở v2.0 và 11.748 ở v3.2.

Với mỗi chỉ số lượt âm từ 0 đến 9, ghép điểm test của năm fold trước khi tính AUC và diện tích hình thang dưới đường precision–recall. F1 dùng quyết định theo ngưỡng validation riêng đã khóa của mỗi mô hình, cộng TP, FP và FN trước khi tính. Sau đó lấy trung bình mười lượt. Giữ đủ mọi lần một ID âm được chấm bởi các mô hình khác nhau. Với TDRC, mỗi lượt gộp chỉ có 336 ID âm phân biệt ở v2.0 và 2.350 ở v3.2, dù số lượt chấm âm bằng số dương. Các lần lặp không phải các quan sát độc lập.

| Phiên bản và bộ âm | AUC theo fold → gộp | AUPR theo fold → gộp | F1 theo fold → gộp |
|---|---|---|---|
| v2.0, TDRC | 0,92710 → 0,92747 | 0,92188 → 0,92231 | 0,85764 → 0,85729 |
| v2.0, R4 | 0,92175 → 0,92241 | 0,91027 → 0,91094 | 0,85570 → 0,85537 |
| v3.2, TDRC | 0,89042 → 0,88973 | 0,88777 → 0,88711 | 0,81378 → 0,81377 |
| v3.2, R4 | 0,89059 → 0,88992 | 0,88885 → 0,88815 | 0,81346 → 0,81347 |

**Cận F1 khi biết trước nhãn test.** Cho mỗi fold tự chọn lượt thuận lợi nhất trong 20 lượt âm TDRC/R4. Trong lượt đã chọn, cho phép một ngưỡng riêng cho mỗi loại. Các mẫu có cùng điểm trong một loại được gọi cùng nhau. Trên toàn bộ năm fold, F1 bằng hai lần tổng TP chia cho số dương cộng tổng số dự đoán dương. Với một tỷ số ứng viên, tối đa hóa hiệu giữa tử số và tích của tỷ số với mẫu số bằng cách duyệt các ngưỡng từng loại và chọn lượt tốt nhất của từng fold. Tỷ số đạt được có hiệu tối đa bằng 0 khi tính bằng số nguyên. Đã đối chiếu thuật toán với duyệt vét cạn trên 12 ví dụ nhỏ có điểm hòa.

| Phiên bản | Một ngưỡng mỗi fold | Một ngưỡng mỗi loại trong mỗi fold | F1 Bảng 4 | Thiếu so với F1 công bố ở cận rộng nhất |
|---|---:|---:|---:|---:|
| v2.0 | 0,87428 | 3.096 / 3.448 = 0,89791 | 0,9278 | 0,02989 |
| v3.2 | 0,82420 | 20.000 / 24.044 = 0,83181 | 0,8674 | 0,03559 |

**Quyết định.** Với điểm, nhãn và 20 lượt âm đã lưu của mỗi fold, chấm chung năm fold vẫn không thể đạt F1 làm tròn của Bảng 4 ở cả hai phiên bản, kể cả khi được chọn lượt và ngưỡng riêng theo loại bằng nhãn test. Cận áp dụng cho F1 gộp theo số đếm, mỗi fold dùng một lượt âm chung cho các loại và mỗi lần chấm có trọng số bằng nhau. Kết luận về giao thức hoặc điểm mô hình gốc của tác giả vẫn để mở. Trạng thái tái hiện một phần được giữ nguyên.

Chấm lại bằng `python -B paper_repro/check_table4_pooled_folds.py`. [Số liệu từng lượt, ID nguồn và chứng nhận cận](../paper_repro/evidence/table4-pooled-folds.json)

## Bảng 4 · Mỗi bộ ba âm đóng góp một lần khi gộp năm fold

Dùng lại mười checkpoint, điểm tích, ngưỡng validation và hai bộ âm đã kiểm ở mục trước. Cả 1.679 ID dương v2.0 và 11.748 ID dương v3.2 đều có đúng một dự đoán ngoài fold. Với một lượt âm TDRC có cùng chỉ số ở năm fold, chỉ có 336 ID âm phân biệt ở v2.0 và 2.350 ở v3.2. “Âm” ở đây là bộ ba chưa ghi nhận theo quy ước đánh giá.

**Hai đối chứng.** Thứ nhất, với từng ID âm, chọn đều một trong các lần ID đó được chấm, dùng cả điểm lẫn quyết định theo ngưỡng của fold đã chọn. Chấm cùng tập đại diện hai lần, một lần cho mỗi ID trọng số bằng nhau và một lần chuẩn hóa tổng trọng số âm bằng số dương. AUC kỳ vọng lấy từ số lần từng dương thắng âm, hòa tính nửa điểm. F1 kỳ vọng lấy từ phân phối tổng số dương giả khi chọn đại diện độc lập theo ID. AUPR dùng trung bình 32 lần chọn đại diện cho mỗi lượt âm, rồi trung bình đều mười lượt.

Thứ hai, giữ đúng số ID âm bằng số dương cả trong từng fold và sau gộp. Xoay chỉ số lượt âm theo fold để tận dụng mười danh sách đã có. Nếu ID đã dùng, lấy ID chưa dùng có cùng loại truy vấn từ một lượt khác của chính fold đó. Thứ tự ưu tiên fold xoay qua mười lượt. Lựa chọn chỉ dùng ID và loại. Đã kiểm mọi ID âm trong từng tập gộp là phân biệt, mọi vị trí thay thế giữ loại của lượt trước thay và mỗi điểm vẫn do mô hình của fold tương ứng chấm. Các lượt có thể dùng lại ID của nhau.

| Bộ âm TDRC, trung bình 10 lượt | AUC v2.0 | AUPR v2.0 | F1 v2.0 | AUC v3.2 | AUPR v3.2 | F1 v3.2 |
|---|---:|---:|---:|---:|---:|---:|
| Gộp dự đoán gốc, dương/âm 1:1 theo lượt chấm | 0,92747 | 0,92231 | 0,85729 | 0,88973 | 0,88711 | 0,81377 |
| Mỗi ID một lần, khoảng 5 dương trên 1 âm | 0,92746 | 0,98189 | 0,93034 | 0,88973 | 0,97269 | 0,89021 |
| Cùng đại diện, chuẩn hóa trọng số về 1:1 | 0,92746 | 0,92230 | 0,85729 | 0,88973 | 0,88714 | 0,81378 |
| ID âm phân biệt, 1:1 theo số ID thực | 0,92747 | 0,92227 | 0,85717 | 0,88971 | 0,88703 | 0,81375 |

Trên cùng các đại diện TDRC, AUC giữ nguyên khi chỉ thay tổng trọng số âm. Với 83,3% mẫu là dương, quy tắc gọi tất cả là dương đạt F1 0,90904 ở v2.0 và 0,90908 ở v3.2. Riêng F1 v2.0 0,93034 gần mức 0,9278 công bố, trong khi đối chứng 1:1 theo ID thực chỉ đạt 0,85717. Trên R4, các ID âm vốn ít lặp hơn. Chuyển sang 1:1 theo ID thực cho F1 v2.0 là 0,85537 và v3.2 là 0,81346, so với 0,85537 và 0,81347 khi gộp gốc. Sai số chuẩn Monte Carlo lớn nhất của AUPR trung bình trong hai phép chọn đại diện là 0,000305, có điều kiện trên các danh sách âm và mô hình đã lưu.

**Quyết định.** Trong hai bộ âm và mười lượt đã kiểm, việc dùng lại ID âm giữa các fold có ảnh hưởng nhỏ đến ba chỉ số khi duy trì đánh giá 1:1. Phần tăng F1 lớn xuất hiện khi chỉ khử trùng phía âm, làm tỷ lệ dương tăng từ 50% lên khoảng 83,3%. Đây là một cách tạo ra số gần ô F1 bằng thay đổi thành phần tập chấm. Hiện chưa có dấu vết cho thấy tác giả dùng cách đó. Giữ kết luận tái hiện một phần và khép phép kiểm này.

Chạy `python -B paper_repro/check_table4_unique_negatives.py` để chấm lại. [Kết quả từng lượt, tỷ lệ lớp và số ID thay](../paper_repro/evidence/table4-unique-negatives.json)

## Bảng 4 · Có một tỷ lệ lớp chung nào khớp đồng thời AUPR và F1?

Dùng đúng các bộ ba và điểm tích từ 10 checkpoint đã khóa. Giữ ngưỡng validation của từng fold cho F1. Gọi p là tỷ lệ dương hiệu dụng khi mọi dương có cùng trọng số và mọi âm có cùng trọng số. Ở từng mức điểm, tính precision bằng TPR / (TPR + ((1−p)/p) × FPR), rồi tích phân hình thang trên recall, xử lý các mẫu hòa cùng lúc. Khi gộp dự đoán, F1 dùng số TP và FP từ ngưỡng riêng đã khóa của mỗi mô hình. Tính cho cả hai cách tổng hợp, lấy trung bình các chỉ số theo fold hoặc ghép năm fold trước khi chấm từng lượt. Dùng cùng p trong cả mười lượt và cả năm fold. Đây là phép đổi trọng số trên tập cố định; lấy một tập âm mới có thể đổi luôn thứ hạng.

Ở mỗi cách đọc, tìm riêng khoảng p đưa AUPR và F1 vào sai số làm tròn ±0,00005 của ô công bố. Vì cả hai chỉ số tăng theo p trong các dữ liệu này, hai khoảng rời nhau đủ để loại khả năng khớp đồng thời. Đã tái lập chỉ số 1:1 từ hồ sơ cũ và kiểm AUC, AUPR, F1 tại p = 0,8 bằng bộ chấm có trọng số riêng cho từng lượt gộp.

| Phiên bản, bộ âm TDRC, gộp năm fold | AUPR / F1 đích | p để khớp AUPR | F1 khi đó | p để khớp F1 | AUPR khi đó |
|---|---|---:|---:|---:|---:|
| v2.0, thứ tự cột dùng trong báo cáo | 0,9738 / 0,9278 | 77,14% | 0,92091 | 81,57% | 0,97972 |
| v2.0, đổi chỗ AUC và AUPR | 0,9669 / 0,9278 | 72,41% | 0,91275 | 81,57% | 0,97972 |
| v3.2 | 0,9271 / 0,8674 | 62,86% | 0,85116 | 70,23% | 0,94550 |

Các khoảng đều rời nhau trên cả TDRC và R4, với cả hai cách gộp và cả hai cách đọc của v2.0. Nếu cho phép chọn p hồi cứu để giảm sai số tuyệt đối lớn hơn giữa AUPR và F1, sai số nhỏ nhất trong các thiết kế đã xét là 0,00168 ở v2.0 và 0,00859 ở v3.2. AUC giữ nguyên khi chỉ đổi tỷ lệ lớp vì thứ tự điểm và trọng số tương đối trong mỗi lớp giữ nguyên. Trên TDRC gộp năm fold, AUC là 0,92747 và 0,88973, so với 0,9669 và 0,9181 trong cách đọc chính.

**Quyết định.** Với các điểm và ngưỡng validation đang có, một tỷ lệ lớp chung không tái tạo được đồng thời ba ô Bảng 4 ở độ chính xác công bố. Việc đạt dung sai dự án 0,1 vẫn là kết quả riêng của giao thức độc lập. Không có căn cứ dùng tỷ lệ khớp riêng một ô để suy ra tỷ lệ tác giả đã dùng. Dừng hướng điều chỉnh tỷ lệ lớp trên các checkpoint này.

Chạy `python -B paper_repro/check_table4_class_ratio.py` để dựng lại các khoảng và sai số. [Các nghiệm theo bộ âm, cách gộp và thứ tự cột](../paper_repro/evidence/table4-class-ratio.json)

## Bảng 4 v3.2 · Đặc trưng nào thực sự đi vào nhánh HGCN thứ hai?

Phương trình (1)–(2) định nghĩa ma trận đặc trưng riêng cho từng view. Phần giải thích phương trình (5) mô tả hai nhánh HGCN dùng đặc trưng và siêu đồ thị của các view bổ sung cho nhau. Trong mã phát hành, bộ huấn luyện dựng hai ma trận đặc trưng và hai siêu đồ thị cho mỗi phía miRNA và bệnh. Tại lời gọi hai bộ mã hóa, cả hai đối số đặc trưng lại trỏ tới cùng tensor view 1. Vì ma trận truyền trên siêu đồ thị vẫn là đối số riêng, hai nhánh có thể cho biểu diễn khác nhau ngay cả khi nhận cùng đặc trưng. [Phương pháp trong bản xuất bản](https://link.springer.com/article/10.1186/s12859-026-06436-w) · [Lời gọi HGCN trong mã phát hành](../faithful_repro/independent_v20_release_20261116/pinned_release/hetero_model.py#L637)

Phép so dùng năm fold CV bộ ba HMDD v3.2 của phân hoạch 42, cấu hình học một nhãn, đếm trọng số theo đủ nhãn train và lấy âm huấn luyện chỉ dựa vào train. Đối chứng giữ cách truyền tensor của release. Nhánh thử đưa ma trận đặc trưng view 2 vào đối số đặc trưng thứ hai của HGCN cho cả miRNA và bệnh, ở cả lúc học và lúc đánh giá. Giữ thứ tự ghép các cột của mã phát hành, vẫn dùng các ma trận tương đồng của dự án. Ma trận GIP view 1 được tính từ train trong từng fold. Siêu đồ thị ban đầu trùng giữa hai nhánh và lịch HGT/KNN vẫn là mỗi năm epoch. Những đồ thị được dựng lại từ biểu diễn đã học có thể thay đổi theo can thiệp.

Đặt trước epoch 30 và chỉ tiêu chính là AUC trên mười lượt âm TDRC. Dùng cùng ID và seed theo từng fold, cùng cách chấm điểm tích. Mỗi mô hình chọn ngưỡng F1 từ validation của chính nó ở epoch 30. Phép so này bổ sung cho đối chứng định tuyến C1 v2.0 trước đây, vốn dùng CV theo cặp và bốn loại bằng chứng.

Đã kiểm đủ 30 lượt truyền khi học và 5 lượt truyền khi đánh giá trên mỗi phía ở từng fold của nhánh dùng đặc trưng riêng. Ở fold 0, chạy lại cách truyền đặc trưng của release cho điểm epoch 30 khớp từng phần tử với kho đối chứng. Với cả năm fold, mã mô hình trước can thiệp, seed, siêu đồ thị khởi tạo, nhãn fit, ID âm train và phân hoạch đều khớp đối chứng tương ứng. Chấm lại từ điểm theo ID cho đủ 11.748 bộ ba dương ngoài fold.

| Trung bình đều 5 fold, epoch 30 | Chung đặc trưng view 1 | Mỗi nhánh nhận đặc trưng của view tương ứng | Chênh lệch |
|---|---:|---:|---:|
| AUC trên âm TDRC | 0,89040 | 0,88911 | −0,00129 |
| AUPR trên âm TDRC | 0,88794 | 0,88732 | −0,00063 |
| F1 trên âm TDRC | 0,81348 | 0,81495 | +0,00147 |
| AUC trên âm R4 | 0,89041 | 0,88886 | −0,00155 |
| AUPR trên âm R4 | 0,88893 | 0,88806 | −0,00087 |
| F1 trên âm R4 | 0,81259 | 0,81388 | +0,00130 |
| Tỷ lệ thắng của loại test trước loại chưa ghi nhận của cùng cặp | 0,74850 | 0,75232 | +0,00382 |

Hiệu AUC trên TDRC lần lượt là −0,00106, −0,00176, −0,00165, +0,00001 và −0,00197. Khi đo riêng đóng góp xếp hạng của mỗi bộ ba dương trước cùng danh sách âm, 47,24% bộ ba lên hạng. Tính trung bình trong từng loại, tissue tăng 0,00156 trên 3.900 bộ ba, genetics giảm 0,00756 trên 1.155 và epigenetics giảm 0,00833 trên 403. AUPR validation trung bình là 0,88539 khi dùng chung đặc trưng và 0,88536 khi dùng đặc trưng riêng.

**Quyết định nghiên cứu.** Đã xác minh được một khác biệt giữa mô tả phương pháp và đường truyền tensor trong mã phát hành. Đưa đặc trưng riêng vào nhánh thứ hai làm F1 tăng nhẹ và xếp loại trong cùng cặp tốt hơn ở trung bình năm fold, trong khi AUC chính và AUPR giảm. Thay đổi này chưa giải thích được khoảng cách Bảng 4. Giữ kết quả ở dạng đối chứng tái lập tại epoch 30. Bốn ma trận gốc và checkpoint của tác giả cho HMDD v3.2 vẫn thiếu. Việc đổi đồng thời ở phía miRNA và bệnh cũng giới hạn khả năng quy hiệu ứng cho từng phía.

Chấm lại từ năm kho điểm bằng `python -B paper_repro/check_v32_triplet_view_routing.py`. Để chạy riêng một fold, thêm `--fold 0 --mode own` hoặc `--fold 0 --mode shared`. [Điểm tổng hợp và theo từng loại](../paper_repro/evidence/table4-v32/native-triplet-view-routing-cv.json)

## Bảng 4 v3.2 · HGT sử dụng độ tương đồng sau khi cạnh đã được chọn như thế nào?

Bài báo mô tả cạnh miRNA–miRNA và bệnh–bệnh có trọng số từ hai ma trận tương đồng tái dựng. Phương trình (27)–(28) tính attention từ đặc trưng nút và tham số theo loại quan hệ. Phương trình (30)–(31) xác định tập cạnh nhị phân, bỏ đường chéo và lấy độ tương đồng lớn hơn 0,5. Các phương trình này không chỉ ra một hệ số tương đồng vô hướng riêng nhân với thông điệp sau khi đã chọn cạnh. [Phần HGT và cập nhật đồ thị trong bản xuất bản](https://link.springer.com/article/10.1186/s12859-026-06436-w)

Trong mã phát hành, hàm dựng đồ thị ghi cả chỉ số hai đầu cạnh và giá trị tương đồng vào `edge_attr`. Mô hình trích `edge_index_dict` rồi gọi HGTConv với đặc trưng nút và chỉ số cạnh theo từng quan hệ. Ma trận tương đồng vì vậy có đường tác động qua việc một cạnh có vượt ngưỡng hay không. Attention còn có tham số học riêng theo quan hệ. [Hàm tạo cạnh tương đồng](../faithful_repro/independent_v20_release_20261116/pinned_release/main_experiments_hetero1.py#L358) · [Đầu vào hai tầng HGT](../faithful_repro/independent_v20_release_20261116/pinned_release/hetero_model.py#L686)

Thí nghiệm dùng bản chuyển năm loại, phân hoạch 42, lấy âm fit chỉ từ train, cách truyền đặc trưng chung của release và nhịp dựng đồ thị năm epoch. Chọn fold 0 và 3 để quan sát ở hai mốc epoch do validation đã chọn. Ngay sau mỗi lần dựng đồ thị, kiểm toàn bộ chỉ số cạnh theo ma trận đầu vào và quy tắc ngưỡng, kiểm giá trị từng thuộc tính cạnh rồi thay toàn bộ thuộc tính tương đồng bằng 0. Giữ nguyên cạnh liên kết miRNA–bệnh theo cả hai chiều, ma trận đầu vào, siêu đồ thị KNN và dữ liệu tính loss tái dựng. Đối chiếu AUPR validation tại từng lần chấm và toàn bộ tensor sáu kênh ở checkpoint với kho đã lưu. Tại checkpoint, phép kiểm thứ hai cố định đặc trưng đầu vào HGT và các tham số, bỏ lần lượt một hoặc cả hai tập cạnh tương đồng rồi chạy lại hai tầng HGT và đầu dự đoán.

| Phép kiểm | Fold 0, epoch 40 | Fold 3, epoch 30 |
|---|---:|---:|
| Số lần dựng đồ thị đã xóa giá trị thuộc tính tương đồng | 9 | 7 |
| Số giá trị điểm khác kho gốc sau khi học | 0 / 668.286 | 0 / 668.286 |
| Số giá trị điểm đổi khi bỏ cả hai tập cạnh lúc suy luận | 668.286 / 668.286 | 668.285 / 668.286 |
| Chênh tuyệt đối trung bình khi chỉ bỏ cạnh miRNA–miRNA | 0,00580 | 0,00882 |
| Chênh tuyệt đối trung bình khi chỉ bỏ cạnh bệnh–bệnh | 0,01851 | 0,02253 |
| Chênh tuyệt đối trung bình khi bỏ cả hai tập cạnh | 0,01720 | 0,02851 |

Mỗi tensor gồm 411 miRNA × 271 bệnh × 6 điểm (một điểm tồn tại và năm điểm loại); SHA-256 trên dữ liệu tensor chạy lại trùng với tensor gốc của từng fold. Chạy lại riêng hai tầng HGT và đầu dự đoán với cạnh giữ nguyên cũng khớp toàn bộ điểm. Bỏ hai tập cạnh lúc suy luận cho chênh tuyệt đối lớn nhất 0,20556 trên fold 0 và 0,38284 trên fold 3. Phép này đo độ nhạy của điểm với cấu trúc đồ thị ở mô hình đã học; chưa đo phần đóng góp vào AUC, AUPR hay F1 của một mô hình huấn luyện lại.

**Mật độ cạnh thực tế.** Cả hai fold bắt đầu với 13.412 cạnh miRNA và 832 cạnh bệnh. Ngay lần tái dựng đầu tiên ở epoch 5, fold 0 giữ 99,92% cạnh miRNA và 92,49% cạnh bệnh có thể có ngoài đường chéo; fold 3 giữ 99,32% và 97,37%. Tại checkpoint, hai tỷ lệ còn 10,62% và 5,99% ở fold 0, 26,51% và 34,27% ở fold 3. Đây là số cạnh có hướng, mẫu số tương ứng 168.510 và 73.170.

**Quyết định.** Trên đường chạy đã kiểm, độ tương đồng tác động đến HGT qua chọn cạnh ở ngưỡng 0,5. Sau khi hai đầu cạnh đã cố định, thay giá trị lưu trong `edge_attr` không làm đổi điểm. Các phương trình công bố chưa xác lập thêm một quy tắc nhân trọng số trong HGT. Giữ cách truyền cạnh hiện hành làm mốc tái lập; hai fold đủ để kiểm đường truyền trong mã, chưa đủ để gán nguyên nhân chênh Bảng 4 cho mật độ đồ thị.

Lệnh kiểm là `python -B paper_repro/check_v32_hgt_edge_weights.py --fold 0` và đổi thành `--fold 3` cho mốc còn lại. [Fold 0](../paper_repro/evidence/table4-v32/native-hgt-edge-weights-fold0.json) · [Fold 3](../paper_repro/evidence/table4-v32/native-hgt-edge-weights-fold3.json)

## Bảng 4 v3.2 · Các cạnh nào còn lại sau khi tái dựng?

Theo dấu từng cặp nút có hướng ngoài đường chéo trên hai fold đã kiểm, giữ ngưỡng lớn hơn 0,5. Epoch 0 dùng ma trận đầu vào. Từ epoch 5, bộ giải mã chiếu đặc trưng nút, áp ReLU rồi lấy tích vô hướng giữa các hàng đã chuẩn hóa L2. Phân bố cosine thu được thay đổi theo epoch. Mỗi lần dựng lại đều kiểm danh sách cạnh với phép so ngưỡng trực tiếp và với hash của lần kiểm trước. Cả hai tensor cuối gồm 668.286 điểm mỗi fold đều khớp SHA-256 của bản lưu.

| Fold và loại nút | Trung vị ban đầu | Trung vị epoch 5 | Trung vị ở checkpoint | Cạnh ban đầu còn ở checkpoint / tổng cạnh ban đầu | Tổng cạnh ở checkpoint |
|---|---:|---:|---:|---:|---:|
| 0, miRNA, epoch 40 | 0,324 | 0,819 | 0,298 | 4.404 / 13.412 | 17.890 |
| 0, bệnh, epoch 40 | 0,000 | 0,810 | 0,146 | 102 / 832 | 4.384 |
| 3, miRNA, epoch 30 | 0,324 | 0,784 | 0,366 | 8.474 / 13.412 | 44.668 |
| 3, bệnh, epoch 30 | 0,000 | 0,830 | 0,347 | 360 / 832 | 25.078 |

Trên cả hai fold và cả hai loại nút, trung vị giảm sau từng lần tái dựng kể từ epoch 5. Dù tổng số cạnh cũng giảm ở từng mốc, các tập cạnh vẫn có sự thay thế. Riêng bước 35→40 trên fold 0 thêm 7.376 cạnh miRNA và bỏ 19.606. Vì vậy hai đồ thị gần nhau về số cạnh vẫn có thể dùng các láng giềng rất khác nhau. Dữ liệu xác định được nguồn ma trận và các lần vượt ngưỡng. Chưa tách được phần tác động của từng thành phần loss hay của dropout lên phân bố cosine.

Lượt đầu dùng thiết lập luồng mặc định gặp sai khác danh sách cạnh ở fold 0 và sai khác điểm tối đa 4,18 × 10⁻⁷ trên các cặp lưu của fold 3. Đặt `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1` và `OMP_NUM_THREADS=1` trước khi chạy Python của dự án đã khôi phục được các hash đã khóa. Lệnh kiểm là `python -B paper_repro/check_v32_hgt_edge_turnover.py --fold 0` và `--fold 3`. [Toàn bộ các mốc fold 0](../paper_repro/evidence/table4-v32/native-hgt-edge-turnover-fold0.json) · [Toàn bộ các mốc fold 3](../paper_repro/evidence/table4-v32/native-hgt-edge-turnover-fold3.json)

**Quyết định.** Giữ nguyên ngưỡng đã khóa. Phép đối chứng tiếp theo có thể dùng cùng checkpoint, đặc trưng và ID chấm, chỉ đổi danh sách cạnh đầu vào HGT giữa epoch 0, epoch 5 và epoch được validation chọn. Đọc AUC, AUPR và F1 trên cùng các lượt âm, giữ ngưỡng F1 của checkpoint đối chứng để đo riêng tác động lúc suy luận. Hai fold hiện tại chỉ mô tả diễn biến cấu trúc của bản tái lập.

## Bảng 4 v3.2 · Đổi láng giềng lúc suy luận ảnh hưởng bao nhiêu đến chỉ số?

Giữ cố định mô hình ở epoch 40 của fold 0 và epoch 30 của fold 3. Với mỗi mô hình, lấy đúng đặc trưng nút đi vào tầng HGT đầu tiên và giữ cạnh liên kết miRNA–bệnh theo cả hai chiều. Đổi đồng thời cạnh tương đồng miRNA và bệnh, chạy lại hai tầng HGT cùng đầu dự đoán. Có ba cấu hình cạnh lấy từ epoch 0, epoch 5 và epoch của checkpoint. Điểm bộ ba bằng điểm tồn tại nhân xác suất loại. Cả ba cấu hình dùng ngưỡng F1 của checkpoint chọn trên validation, lần lượt là 0,0451733 và 0,0458426. Khi trả lại cạnh của checkpoint, toàn bộ 668.286 giá trị của mỗi fold khớp tensor lưu trữ và cả ba chỉ số trên hai bộ lượt âm khớp trong sai số 10⁻¹².

| Fold | Epoch của cạnh | AUC TDRC | AUPR TDRC | F1 TDRC | AUC R4 | AUPR R4 | F1 R4 |
|---|---|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0,89127 | 0,88568 | 0,80709 | 0,89258 | 0,88773 | 0,80848 |
| 0 | 5 | 0,89699 | 0,89450 | 0,80932 | 0,89830 | 0,89646 | 0,81043 |
| 0 | 40 (đối chứng) | 0,89274 | 0,88907 | 0,81665 | 0,89434 | 0,89150 | 0,81813 |
| 3 | 0 | 0,87850 | 0,87187 | 0,79072 | 0,87943 | 0,87473 | 0,78987 |
| 3 | 5 | 0,88793 | 0,88685 | 0,81056 | 0,88901 | 0,88912 | 0,81095 |
| 3 | 30 (đối chứng) | 0,88858 | 0,88655 | 0,81087 | 0,88962 | 0,88887 | 0,81148 |

Mỗi ô là trung bình mười lượt âm cân bằng, dùng chung 2.350 bộ ba dương ở fold 0 hoặc 2.349 ở fold 3. Cạnh epoch 0 cho cả ba chỉ số thấp hơn đối chứng ở hai fold trên cả TDRC lẫn R4. Với cạnh epoch 5, fold 0 tăng AUC và AUPR nhưng giảm F1. Ở fold 3, cả ba chênh lệch đều dưới 0,00065 về trị tuyệt đối trên từng bộ lượt âm. Mật độ cao ở epoch 5 chưa giải thích được khoảng cách đến Bảng 4. Đây là phép đo lúc suy luận trên hai fold của bản chuyển năm loại. Việc đổi cả hai tập cạnh cùng lúc cũng hạn chế khả năng quy chênh lệch cho từng phía.

**Quyết định.** Giữ checkpoint và quy tắc dựng đồ thị hiện tại. Nếu kiểm tra tính nhất quán trên ba fold còn lại, dùng nguyên ba cấu hình cạnh, checkpoint do validation chọn và hai bộ lượt âm. Dùng AUC TDRC cho so sánh chính và báo đầy đủ AUPR, F1, R4. Cách này tránh chọn mốc cạnh theo điểm test từng fold.

Chạy với cùng thiết lập luồng như phép truy cạnh ở trên bằng `python -B paper_repro/check_v32_hgt_graph_swap.py --fold 0` và đổi thành `--fold 3`. [Điểm từng lượt và hash tensor fold 0](../paper_repro/evidence/table4-v32/native-hgt-graph-swap-fold0.json) · [Fold 3](../paper_repro/evidence/table4-v32/native-hgt-graph-swap-fold3.json)

## Bảng 4 v3.2 · Đối chứng đổi đồ thị trên đủ năm fold

Đã bổ sung các fold 1, 2 và 4 theo giao thức ở trên. Epoch do validation chọn lần lượt là 40, 30 và 40. Cả ba lượt đã kiểm cạnh theo ngưỡng của ma trận, tái tạo đúng toàn bộ tensor điểm ở checkpoint và dùng chung ngưỡng F1 trong từng fold. Khi gộp với fold 0 và 3, ID dương test phủ đúng 11.748 bộ ba, mỗi bộ ba xuất hiện ở một fold. Trị số dưới đây là trung bình đều năm fold sau khi lấy trung bình mười lượt âm trong từng fold.

| Cạnh lúc suy luận | AUC TDRC | AUPR TDRC | F1 TDRC | AUC R4 | AUPR R4 | F1 R4 |
|---|---:|---:|---:|---:|---:|---:|
| Checkpoint do validation chọn | 0,89042 | 0,88777 | 0,81378 | 0,89059 | 0,88885 | 0,81346 |
| Epoch 0 | 0,88538 | 0,87915 | 0,80689 | 0,88570 | 0,88072 | 0,80658 |
| Epoch 5 | 0,89093 | 0,88903 | 0,78437 | 0,89098 | 0,88988 | 0,78454 |

Cạnh epoch 0 làm AUC và AUPR giảm trên cả năm fold ở cả hai bộ lượt âm. Riêng F1 tăng nhẹ ở fold 1 và 4. Với cạnh epoch 5, AUC TDRC tăng ở fold 0 và 4, giảm ở ba fold còn lại. Trung bình năm fold tăng 0,00051, trong khi trung bình riêng ba fold bổ sung giảm 0,00035. F1 giảm ở cả năm fold trên cả hai bộ lượt âm. Mức giảm F1 TDRC trung bình là 0,02941 trên năm fold và 0,04646 trên ba fold bổ sung. Fold 4 thể hiện rõ sự khác nhau giữa xếp hạng và quyết định ở ngưỡng đã khóa: AUC tăng 0,00207 trong khi F1 giảm 0,05495.

**Quyết định.** Giữ đồ thị của checkpoint làm mốc tái lập. Việc lấy cạnh từ epoch 5 ở lúc suy luận chưa giải thích được khoảng cách Bảng 4. Kết quả này chỉ áp dụng cho hai loại cạnh tương đồng thay đồng thời trong bản chuyển năm loại, với quá trình huấn luyện giữ nguyên. Nếu truy tiếp nguyên nhân F1 giảm, có thể đối chiếu TP, FP, FN ở cùng ngưỡng rồi áp thêm ngưỡng chọn riêng từ validation của từng cấu hình lên test. Điều đó cho phép đo phần chênh lệch F1 còn lại sau khi điều chỉnh ngưỡng.

Lệnh tổng hợp từ năm tệp đã chấm là `python -B paper_repro/check_v32_hgt_graph_swap.py`. [Kết quả năm fold và riêng ba fold bổ sung](../paper_repro/evidence/table4-v32/native-hgt-graph-swap-cv.json)

## Bảng 4 v3.2 · Vì sao F1 giảm với cạnh epoch 5?

Tái chạy năm fold và đối chiếu được cả 15 hash tensor, ID của hai bộ lượt âm và toàn bộ điểm từng lượt với phép đổi đồ thị đã lưu. Đếm dương đúng (TP), dương giả (FP) và âm giả (FN) khi giữ ngưỡng của checkpoint. Sau đó, với mỗi cấu hình cạnh, chọn ngưỡng tối đa hóa F1 trên cùng tập validation của fold, dùng quy tắc xử lý hòa đã dùng cho checkpoint, rồi chấm lại trên test. Bảng dưới là trung bình đều mười lượt âm trong mỗi fold rồi trung bình đều năm fold. Số đếm là trung bình cho một lượt của một fold; F1 được tính riêng trước khi lấy trung bình.

| Cạnh | Ngưỡng | TP TDRC | FP TDRC | FN TDRC | F1 TDRC | F1 R4 |
|---|---|---:|---:|---:|---:|---:|
| Checkpoint | Validation của checkpoint | 1.968,0 | 519,20 | 381,6 | 0,81378 | 0,81346 |
| Epoch 5 | Giữ ngưỡng checkpoint | 1.717,4 | 305,70 | 632,2 | 0,78437 | 0,78454 |
| Epoch 5 | Validation của epoch 5 | 1.962,6 | 524,42 | 387,0 | 0,81142 | 0,81124 |
| Epoch 0 | Giữ ngưỡng checkpoint | 2.105,8 | 765,56 | 243,8 | 0,80689 | 0,80658 |
| Epoch 0 | Validation của epoch 0 | 1.973,6 | 535,32 | 376,0 | 0,81230 | 0,81222 |

Trên cả năm fold, ở ngưỡng cũ, cạnh epoch 5 làm số âm giả tăng và số dương giả TDRC giảm. Validation chọn ngưỡng thấp hơn cho cạnh epoch 5 ở cả năm fold. Chấm trên test với các ngưỡng này thu lại 0,02705 trong mức giảm 0,02941 F1 TDRC (92,0%). Chênh còn lại so với checkpoint là −0,00236 trên TDRC và −0,00223 trên R4. Theo thứ tự fold 0–4, các chênh F1 TDRC còn lại là −0,00112, −0,00807, +0,00025, −0,00096 và −0,00190. Trong đối chứng cạnh epoch 0, giữ ngưỡng cũ làm tăng cả số dương đúng và số dương giả trung bình.

ID dương validation và test tách rời trong từng fold. Khi đối chiếu ID bộ ba chưa ghi nhận, có 211/117.480 lượt âm TDRC và 190/117.480 lượt âm R4 trên test trùng ID âm validation của fold tương ứng. Giữ nguyên các lượt này để đối chiếu trực tiếp với kết quả trước. Các phép đếm FP dùng nhãn đánh giá của bộ dữ liệu; một bộ ba chưa ghi nhận vẫn có thể là liên kết sinh học thật.

**Quyết định.** Phần lớn mức giảm F1 sau khi thay cạnh epoch 5 lúc suy luận có thể thu lại bằng cách chọn ngưỡng trên validation. Thí nghiệm này giải thích chênh lệch giữa hai cách chấm của bản tái lập. F1 TDRC của cả ba cấu hình ở ngưỡng riêng đều dưới 0,814, trong khi Bảng 4 ghi 0,8674. Khép giả thuyết đổi mốc cạnh và chọn lại một ngưỡng chung cho các loại là đủ để đạt F1 công bố trong giao thức đang kiểm. Giữ checkpoint đã chọn làm mốc.

Chạy bằng thiết lập luồng đã khóa với `python -B paper_repro/check_v32_hgt_graph_swap.py --fold N --thresholds` cho N từ 0 đến 4, rồi dùng `--thresholds` riêng để tổng hợp. [Số đếm, ngưỡng và F1 từng fold](../paper_repro/evidence/table4-v32/native-hgt-graph-thresholds-cv.json)

## Bảng 4 v3.2 · Chỉ chấm bốn trong năm loại ở CV bộ ba

Các phép kiểm bốn loại trước đây ở CV theo cặp chấm Top-1. Ở đây đơn vị test là bộ ba và điểm của nó bằng điểm tồn tại nhân xác suất loại. Đối chứng chính bỏ tissue, loại thứ năm trong thứ tự kênh của bản chuyển, ở cả validation, dương test và các lượt âm test. Bốn lựa chọn bỏ loại khác dùng để kiểm độ nhạy với cách ánh xạ mã. Giữ nguyên năm checkpoint học đủ năm loại, bao phủ 11.748 bộ ba dương trước khi lọc. Không loại cả cặp khi cặp còn bộ ba thuộc loại được giữ.

Với mỗi lựa chọn, thử giữ nguyên xác suất hoặc chia xác suất mỗi kênh được giữ cho tổng xác suất bốn kênh của cùng cặp. Giữ tỷ lệ dương/âm thực tế sau lọc hoặc dùng trọng số để hai lớp có tổng trọng số bằng nhau trong từng lượt; cách thứ hai dùng lại toàn bộ ID đã lọc. Mỗi cách chọn ngưỡng chung bằng F1 trên validation tương ứng. Giữ đủ năm loại khôi phục cả ba chỉ số của từng fold trên TDRC và R4. Đã kiểm độc lập phép chấm có trọng số bằng scikit-learn trên ví dụ có đồng điểm và số dương khác số âm.

| Loại bỏ ở bước chấm | Dương còn lại | AUC TDRC | AUPR TDRC | F1 TDRC |
|---|---:|---:|---:|---:|
| Giữ đủ năm loại | 11.748 | 0,89042 | 0,88777 | 0,81378 |
| Tissue | 7.848 | 0,89637 | 0,89726 | 0,81552 |
| Genetics | 10.593 | 0,88497 | 0,88322 | 0,80915 |
| Epigenetics | 11.345 | 0,87864 | 0,87626 | 0,80306 |
| Circulation | 9.455 | 0,90605 | 0,90279 | 0,82769 |
| Target | 7.751 | 0,88419 | 0,88027 | 0,80974 |

Bảng dùng xác suất gốc và trọng số cân bằng, trung bình mười lượt âm mỗi fold rồi trung bình đều năm fold. Bỏ tissue mà giữ tỷ lệ sau lọc cho F1 TDRC 0,79836. Chuẩn hóa lại bốn kênh và cân bằng lớp cho 0,81438. Sự khác nhau giữa 0,79836 và 0,81552 cho thấy cần nêu rõ cách xử lý tỷ lệ lớp khi báo kết quả bỏ loại.

**Cận cho một ngưỡng chung.** Với mỗi bộ bốn loại và quy tắc chấm cố định, cho phép mỗi fold chọn lượt thuận lợi nhất trong 20 lượt TDRC/R4 và chọn ngưỡng bằng chính nhãn test của lượt đó. Mọi điểm cắt phân biệt đều được xét, nhóm đồng điểm nhận cùng quyết định. Trung bình năm cực đại fold lớn nhất trong 20 cấu hình là **0,84085**, khi bỏ circulation, chuẩn hóa bốn kênh và giữ tỷ lệ sau lọc. Mức này còn cách F1 Bảng 4 (0,8674) **0,02655**. F1 cao nhất với ngưỡng validation trên một bộ lượt âm cố định là **0,83065** (R4). Riêng phương án bỏ tissue có cận cao nhất **0,82691**. Cận áp dụng cho các ID, checkpoint và các quy tắc vừa xét, với mô hình học năm loại.

**Quyết định.** Khép giả thuyết chỉ bỏ một loại ở bước chấm là đủ tái hiện Bảng 4 trên các checkpoint hiện tại. Bỏ circulation cho điểm cao nhất trong kiểm độ nhạy hồi cứu; kết quả không xác định tác giả đã bỏ loại nào. Việc giới hạn bốn loại ngay từ lúc chia fold hoặc lúc học là giả thuyết riêng, cần căn cứ về bộ dữ liệu hoặc danh sách bộ ba gốc để ưu tiên.

Lệnh tái tính là `python -B paper_repro/check_v32_table4_four_type_scoring.py`. [Điểm theo fold, quy tắc chấm và cận F1](../paper_repro/evidence/table4-v32/native-four-type-scoring.json)

## Bảng 4 v3.2 · Đếm bộ ba trước khi chia fold và kiểm vai trò của validation

Bản xuất bản mô tả HMDD v3.2 có thêm loại tissue. Đoạn CV bộ ba dùng toàn bộ bộ ba đã biết, chia năm phần đều và rút số âm bằng số dương test. Cụm nói chấm bốn loại nằm ở đoạn CV theo cặp dùng Top-1. Phương trình 33 lấy tổng đến số loại C. Cách đọc trực tiếp cho Bảng 4 v3.2 vì vậy là chia bộ ba của cả năm loại. Việc tác giả dùng file hay tham số nào để chạy ra hàng số vẫn chưa được xác minh. [Bản xuất bản, các mục Unified training objective, Dataset và Evaluation settings](https://link.springer.com/article/10.1186/s12859-026-06436-w)

Đếm theo ID trên tensor SPLD v3.2 và đối chiếu năm fold seed 42 với hash phân hoạch của các checkpoint. Số dương theo thứ tự genetics, epigenetics, circulation, target, tissue là 1.155, 403, 2.293, 3.997 và 3.900. Tập fit, validation và test trong mỗi fold phân hoạch đầy đủ tensor dương. Hợp năm tập test phủ đúng một lần mỗi bộ ba. Nếu lọc trước khi chia rồi giữ tất cả bộ ba còn lại, số dương mỗi fold bằng phần nguyên dưới hoặc trên của tổng chia năm.

| Loại được bỏ | Tổng bộ ba dương | Cặp còn liên kết | Dương test/fold khi lọc trước chia |
|---|---:|---:|---:|
| Giữ đủ năm | 11.748 | 8.735 | 2.349–2.350 |
| Tissue | 7.848 | 6.342 | 1.569–1.570 |
| Genetics | 10.593 | 8.251 | 2.118–2.119 |
| Epigenetics | 11.345 | 8.595 | 2.269 |
| Circulation | 9.455 | 7.424 | 1.891 |
| Target | 7.751 | 6.438 | 1.550–1.551 |

Sáu tập số đếm ở cột cuối rời nhau. Một số đếm dương test gắn đúng fold và đúng đơn vị đủ phân biệt sáu giả thuyết này nếu dữ liệu, cách lọc và cách chia đều giữ đúng như giả định. Nếu bỏ tissue *sau* khi chia đủ năm loại ở seed 42, cùng tổng 7.848 lại cho 1.552, 1.610, 1.579, 1.543 và 1.564 dương. Số 1.571 trong log K* là số **cặp** dương của fold theo cặp, nên sự gần nhau về trị số không xác nhận cách chia bộ ba.

**Bốn phần ngoài test được dùng thế nào?** Bài báo mô tả dừng sớm theo validation. Trong bản tái lập, mỗi fold có 9.398 hoặc 9.399 dương ngoài test. Dùng 8.458 hoặc 8.459 để fit và giữ 940 cho validation. Nếu chuyển 940 dương này vào fit, mỗi fold có thêm 594–613 cặp mang liên kết dương trong đồ thị fit. Trên cả năm fold có 302 bộ ba dương test thuộc các cặp vừa có liên kết, trong đó có 12 âm giả theo ngưỡng đã khóa.

Để đo giới hạn của việc chỉ sửa dự đoán trên những cặp liên quan, giữ nguyên phân loại test ở mọi cặp khác, dùng nhãn test để sửa hoàn hảo tất cả lỗi trên cặp được phép. Giữ nguyên mười lượt âm trong fold. Nếu chỉ sửa trên cặp vừa có liên kết, cận F1 trung bình là 0,81552 trên TDRC và 0,81519 trên R4. Nếu cho sửa trên **mọi cặp mang nhãn dương validation**, kể cả các cặp đã có liên kết lúc fit, cận là **0,81630 và 0,81595**, từ mốc 0,81378 và 0,81346. Phép thứ hai sửa được 18 âm giả trong năm fold. Mô hình học lại có thể đổi điểm của cả các nút và cặp khác, nên hai cận này chỉ áp dụng cho can thiệp cục bộ ở đầu ra.

**Quyết định.** Ưu tiên đối chứng fit lại đủ bốn phần ngoài test với năm loại, cùng test và seed, trước khi dành tài nguyên huấn luyện bốn loại. Chọn trước số epoch từ validation của lượt fit ban đầu; giữ ngưỡng validation trước khi fit lại để tránh dùng test chọn ngưỡng. So sánh chính là AUC TDRC. Báo thêm AUPR, F1 và tách các cặp có nhãn dương validation khỏi phần còn lại để đo mức thay đổi gián tiếp. Đây là giả thuyết về cách sử dụng dữ liệu ngoài test trong bản tái lập, chưa có tài liệu xác nhận tác giả đã fit lại.

Tái tính bằng `python -B paper_repro/check_v32_table4_fold_counts.py`. [Số đếm từng fold và cận F1 từng nhóm cặp](../paper_repro/evidence/table4-v32/native-triplet-fold-counts.json)

## Bảng 4 v3.2 · Huấn luyện lại trên toàn bộ dương ngoài fold test

Chạy đủ năm fold seed chia 42 trên bản chuyển năm loại. Mỗi lượt khởi tạo lại mô hình với seed 1234 + chỉ số fold. Bổ sung 940 bộ ba dương validation của chính fold vào tập fit, cho tổng 9.398 hoặc 9.399 bộ ba dương ngoài test. Dựng lại nhãn scalar, GIP từ fit, trọng số loại, đồ thị và mẫu âm huấn luyện theo cùng quy tắc. Giữ epoch đã chọn bằng validation ở lượt fit trước (40, 40, 30, 30, 40), giữ ngưỡng F1 tương ứng và dùng đúng các ID của hai bộ test. Trong lúc fit lại, mô hình chạy thẳng tới epoch định trước. Đối chứng fold 0 dùng lại tập fit cũ cho toàn bộ sáu kênh điểm trên mọi cặp được chấm khớp từng phần tử với kho ở epoch 40.

| Trung bình đều năm fold | AUC TDRC | AUPR TDRC | F1 TDRC | AUC R4 | AUPR R4 | F1 R4 |
|---|---:|---:|---:|---:|---:|---:|
| Giữ 940 bộ ba cho validation | 0,89042 | 0,88777 | 0,81378 | 0,89059 | 0,88885 | 0,81346 |
| Fit lại đủ bốn phần ngoài test | 0,89059 | 0,88705 | 0,81246 | 0,89086 | 0,88812 | 0,81218 |
| Chênh lệch từ số chưa làm tròn | +0,00016 | −0,00072 | −0,00132 | +0,00027 | −0,00073 | −0,00128 |

Năm chênh lệch AUC TDRC theo thứ tự fold là +0,00152, −0,00010, −0,00180, +0,00057 và +0,00061. Hợp các bộ ba test dương khớp đủ 11.748 ID; trong từng fold, hợp dương fit mới và test chứa đúng mỗi ID một lần. Số cặp âm fit dao động từ 67.470–67.670 trước khi bổ sung lên 73.430–73.610 sau khi bổ sung; có 47.392–47.658 cặp âm chung giữa hai lượt trong mỗi fold. Tác động đo được bao gồm việc rút lại mẫu âm và cập nhật các đầu vào phụ thuộc tập fit.

**Phân theo cặp.** Có 627 bộ ba dương test trên cặp mang một nhãn dương validation và 11.121 trên các cặp còn lại. Khi giới hạn cả dương lẫn âm vào nhóm còn lại, AUC TDRC từ 0,88781 lên 0,88799 và F1 từ 0,80622 xuống 0,80475. Trong nhóm cặp mang nhãn validation, AUC từ 0,82974 xuống 0,82618 và F1 từ 0,94820 lên 0,94990. Nhóm sau chỉ có trung bình 14 lượt âm cho 125,4 dương mỗi fold mỗi lượt TDRC; tỷ lệ lớp này cần được tính đến khi đọc F1. AUC toàn tập còn gồm cả so sánh chéo giữa hai nhóm.

**Quyết định.** Giữ kết quả fit lại làm đối chứng. Với cách dựng mẫu âm, số epoch và ngưỡng đã khóa, đưa toàn bộ dương ngoài test vào fit có tác động nhỏ và khác chiều giữa các fold trên AUC chính. F1 TDRC còn cách 0,8674 khoảng 0,05494. Chưa có căn cứ quy khoảng cách Bảng 4 cho việc giữ riêng 940 bộ ba validation, hoặc xác định tác giả đã dùng cách fit nào.

Chạy `python -B paper_repro/check_v32_triplet_outer_refit.py --fold N` cho N từ 0 đến 4 với cấu hình luồng đã khóa. Thêm `--control` ở fold 0 để kiểm cách đọc điểm ở epoch cố định. Bỏ các tham số để chấm lại từ năm kho điểm. [Kết quả từng fold và hai nhóm cặp](../paper_repro/evidence/table4-v32/native-triplet-outer-refit-cv.json)

## Bảng 4 v3.2 · Thêm dương khi giữ nguyên từng cặp âm huấn luyện

Phép fit lại trước đây thay đổi đồng thời tập dương và danh sách âm. Để tách hai thay đổi, dùng bốn cấu hình theo thứ tự sau trong mỗi fold. Hai cấu hình đầu và cuối của toàn bộ phép so là lượt đối chứng và lượt fit lại đã lưu ở mục trước; hai bước trung gian được huấn luyện từ đầu.

| Cấu hình | Dương dùng để fit | Âm dùng để fit |
|---|---|---|
| A | Dương fit ban đầu | Danh sách ban đầu |
| B | Dương fit ban đầu | Đoạn đầu danh sách của D, lấy đúng số âm của A |
| C | Thêm 940 bộ ba dương validation | Cùng đoạn đầu như B, giữ nguyên thứ tự |
| D | Thêm 940 bộ ba dương validation | Toàn bộ danh sách sau khi mở rộng fit |

Mã phát hành giới hạn số âm ở 10 lần số cặp dương. Cấu hình B và C dùng 67.470–67.670 cặp âm tùy fold để danh sách đi nguyên vẹn vào loss. Kiểm ID ở mỗi bước optimizer và đối chiếu SHA-256 giữa B và C sau khi chạy. Danh sách này loại các cặp có nhãn dương validation ở cả hai phía. Do đó B có dùng thông tin validation khi chọn âm và chỉ phục vụ đối chứng. Cả bốn cấu hình dùng cùng seed trong fold, số epoch và ngưỡng F1 đã chọn từ lượt A. So sánh chính là AUC TDRC.

| Bước so sánh | Δ AUC TDRC | Δ AUPR TDRC | Δ F1 TDRC | Δ AUC R4 | Δ AUPR R4 | Δ F1 R4 |
|---|---:|---:|---:|---:|---:|---:|
| A → B · thay ID âm, cùng số lượng | −0,00003 | −0,00006 | −0,00006 | −0,00003 | −0,00002 | +0,00012 |
| B → C · thêm dương, giữ đủ ID âm | −0,00015 | −0,00136 | −0,00105 | +0,00003 | −0,00127 | −0,00071 |
| C → D · thêm 5.940–6.130 cặp âm | +0,00034 | +0,00070 | −0,00021 | +0,00027 | +0,00057 | −0,00069 |
| A → D · toàn bộ thay đổi | +0,00016 | −0,00072 | −0,00132 | +0,00027 | −0,00073 | −0,00128 |

Mỗi ô lấy trung bình mười lượt âm test rồi trung bình đều năm fold, phủ đủ 11.748 bộ ba dương. Sau bước A → B, 43.493–43.864 ID âm của A còn trong danh sách B. Trong mỗi fold, 365–395 cặp âm của A có nhãn dương trong tập validation. Bước C → D nối thêm phần còn lại của đúng danh sách, giữ nguyên thứ tự phần đầu. Hai cách chấm độc lập khớp AUC, AUPR và F1 của B và C trong dung sai 10⁻¹². Chấm lại A và D từ kho điểm cũng khớp số đã lưu.

Khi giữ ID âm cố định, AUC TDRC lần lượt đổi +0,00078, −0,00047, −0,00142, +0,00067 và −0,00029. AUPR TDRC giảm ở cả năm fold. F1 TDRC giảm từ 0,81371 xuống 0,81267 tại ngưỡng validation đã khóa. Khi cho chọn ngưỡng chung tối ưu theo nhãn test riêng ở từng lượt, trung bình các cực đại F1 của B và C lần lượt là 0,81749 và 0,81909; đây là cận hồi cứu trên các lượt đã chấm. Cả bốn cấu hình đều có cận trung bình dưới 0,820 trên cả TDRC và R4.

**Quyết định.** Khép giả thuyết việc rút lại âm đã che khuất một mức tăng đủ lớn để giải thích hàng DHGCMDA Bảng 4 v3.2 trong phép fit lại này. Mức tăng AUC nhỏ ở A → D có phần đóng góp từ số cặp âm bổ sung. Chênh ở B → C bao gồm thay đổi GIP, cạnh đồ thị và trọng số lớp phát sinh khi thêm dương; ba hiệu phụ thuộc thứ tự các bước đã kiểm. Giữ A làm mốc tái hiện độc lập. Bốn cấu hình đều là các lượt chạy của bản chuyển năm loại.

Chạy `python -B paper_repro/check_v32_outer_refit_matched_negatives.py --fold N --arm inner` và `--arm outer` cho N từ 0 đến 4 với thiết lập luồng đã khóa, rồi bỏ các tham số để chấm lại. [Điểm và cận F1 từng fold](../paper_repro/evidence/table4-v32/native-triplet-matched-negatives-cv.json)

## Bảng 4 · Cận F1 khi kết hợp đơn điệu hai đầu dự đoán

Giữ nguyên năm checkpoint của mô hình phát hành trên CV bộ ba v2.0 và năm checkpoint của bản chuyển năm loại v3.2 (seed chia 42, âm fit chỉ lấy theo train). Với từng bộ ba, lấy hai tọa độ: điểm tồn tại của cặp và xác suất của đúng loại đang truy vấn. Câu hỏi là F1 có thể đạt bao nhiêu nếu toàn quyền chọn cách kết hợp hai điểm nhưng yêu cầu tăng một trong hai điểm, giữ nguyên điểm còn lại, không thể biến một quyết định dương thành âm. Quy tắc này bao hàm tích, tổng có trọng số không âm, hiệu chỉnh đơn điệu và cả những biên quyết định dạng bậc thang. Thử cả một quy tắc dùng chung và quy tắc riêng từng loại. Mỗi lượt được dùng chính nhãn test để tìm cận. Mỗi ID có cùng hai điểm trong phạm vi một quy tắc phải nhận cùng quyết định.

| Dữ liệu và cách chọn lượt âm | Cận F1 điểm tích | Cận mọi quy tắc đơn điệu chung | Cận quy tắc đơn điệu riêng từng loại | F1 Bảng 4 |
|---|---:|---:|---:|---:|
| v2.0, trung bình mười lượt TDRC | 0,86513 | 0,87992 | 0,90867 | 0,9278 |
| v2.0, trung bình mười lượt R4 | 0,86356 | 0,87732 | 0,90490 | 0,9278 |
| v2.0, chọn tốt nhất trong 20 lượt từng fold | 0,87462 | 0,88877 | **0,91782** | 0,9278 |
| v3.2, trung bình mười lượt TDRC | 0,81721 | 0,83270 | 0,84020 | 0,8674 |
| v3.2, trung bình mười lượt R4 | 0,81671 | 0,83292 | 0,84039 | 0,8674 |
| v3.2, chọn tốt nhất trong 20 lượt từng fold | 0,82425 | 0,83982 | **0,84723** | 0,8674 |

Các cột đều cho phép chọn ngưỡng hoặc quy tắc riêng mỗi lượt, tính F1 bằng TP, FP và FN gộp trên các bộ ba của lượt đó, rồi trung bình đều năm fold. Với quy tắc riêng theo loại, các loại trong cùng fold dùng chung một lượt âm. Đã đối chiếu hash kho điểm, các bộ ba dương ngoài fold (1.679 và 11.748), và tái tạo điểm tích từng phần tử.

**Kiểm cận.** Nếu một âm có cả hai điểm lớn hơn hoặc bằng một dương, quy tắc đơn điệu phải bỏ sót dương đó hoặc gọi nhầm âm đó. Với tỷ số F1 ứng viên a/b, mỗi FN có chi phí 2b−a và mỗi FP có chi phí a. Ghép các xung đột theo sức chứa để tìm chi phí tối thiểu, rồi kiểm điều kiện tối ưu bằng số nguyên. Phép kiểm độc lập sắp đầu tồn tại tăng dần. Ở mỗi mức, gọi dương một đoạn đầu của danh sách điểm loại đã sắp giảm dần; độ dài đoạn chỉ có thể tăng khi chuyển sang mức tồn tại cao hơn. Quy hoạch động duyệt các độ dài này và xác nhận đúng tỷ số cho cả 400 bài toán (hai họ quy tắc, hai bộ dữ liệu, năm fold, hai bộ lượt âm, mười lượt). Vét cạn thêm 40 trường hợp nhỏ có điểm hòa.

**Quyết định.** Với các đầu ra và cách lấy trung bình nêu trên, chỉ thay quy tắc kết hợp đơn điệu hai đầu không thể đạt F1 Bảng 4 đến bốn chữ số. Dù cho quy tắc riêng từng loại và chọn lượt thuận lợi nhất, cận còn cách đích v2.0 **0,00998** và v3.2 **0,02017**. Điều này thu hẹp nhóm cách chấm còn khả dĩ. Nó chưa xác định đường chấm của tác giả, và cận có thể thay đổi nếu thay checkpoint, tập test, cách gộp F1 hoặc đưa thêm đầu vào cho scorer.

Chạy `python -B paper_repro/check_table4_monotone_heads.py`. Hai tệp kết quả lưu cận theo phân số cho từng lượt và khớp SHA-256 sau khi chạy lại. [Cận từng lượt v2.0](../paper_repro/evidence/table4-v20/monotone-head-f1.json) · [Cận từng lượt v3.2](../paper_repro/evidence/table4-v32/monotone-head-f1.json)

## Bảng 4 · Cận F1 khi cộng số đếm của năm fold trước khi chấm

Giữ nguyên hai đầu dự đoán, ID test và 20 lượt âm TDRC/R4 trong mỗi fold. Cho mỗi fold chọn một lượt âm và một quy tắc kết hợp đơn điệu bằng nhãn test. Trong phương án linh hoạt nhất, mỗi loại có quy tắc riêng nhưng các loại trong một fold phải dùng chung lượt âm. Lần này tối đa hóa trực tiếp F1 bằng hai lần tổng TP chia cho tổng của 2TP, FP và FN trên cả năm fold. Các quyết định trong một fold có thể phụ thuộc vào mục tiêu F1 gộp.

| Dữ liệu | Họ quy tắc trong mỗi fold | Cận khi lấy trung bình F1 từng fold | Cận khi cộng số đếm trước | TP / FP / FN đạt cận gộp | F1 công bố |
|---|---|---:|---:|---:|---:|
| v2.0 | Chung cho các loại | 0,88877 | 0,88863 | 1.512 / 212 / 167 | 0,9278 |
| v2.0 | Riêng từng loại | 0,91782 | 0,91782 | 1.558 / 158 / 121 | 0,9278 |
| v3.2 | Chung cho các loại | 0,83982 | 0,83984 | 10.178 / 2.312 / 1.570 | 0,8674 |
| v3.2 | Riêng từng loại | 0,84723 | 0,84721 | 10.194 / 2.123 / 1.554 | 0,8674 |

Đã khớp các ID dương ngoài fold với toàn bộ 1.679 và 11.748 bộ ba tương ứng. Với mỗi tỷ số F1 ứng viên, tối ưu số lỗi có trọng số trên từng lượt rồi chọn phương án tốt nhất trong mỗi fold. Ở nghiệm cuối, quy hoạch động độc lập xác nhận giá trị mục tiêu ở từng lượt và truy được số đếm của một nghiệm đạt cận. Số đếm cộng lại cho đúng các phân số 3.116/3.395 ở v2.0 và 20.388/24.065 ở v3.2 với quy tắc riêng từng loại. Đã kiểm cả biên dưới để làm tròn đến số công bố và so với duyệt vét cạn trên 12 bài toán nhỏ có điểm hòa.

**Quyết định.** Khép hai cách gộp F1 theo fold đã xét trong họ quy tắc đơn điệu trên hai đầu ra. Việc cộng số đếm trước vẫn để lại khoảng cách tối thiểu 0,00998 và 0,02019 so với F1 Bảng 4. Đây là cận trên khi biết nhãn test và tự chọn lượt âm trong kho. Giao thức của tác giả trên các checkpoint và mẫu thực tế của lần công bố vẫn chưa xác định.

Lệnh chấm là `python -B paper_repro/check_table4_pooled_monotone.py`. [Số đếm và lượt âm từng fold v2.0](../paper_repro/evidence/table4-v20/pooled-monotone-head-f1.json) · [Số đếm và lượt âm từng fold v3.2](../paper_repro/evidence/table4-v32/pooled-monotone-head-f1.json)

## Bảng 4 · Có thể xếp hạng để đạt AUC công bố trên các checkpoint hiện có?

Giữ hai điểm dự đoán của mỗi bộ ba (điểm tồn tại và điểm loại liên kết), năm fold và hai bộ lượt âm của phép kiểm F1. Quy tắc xếp hạng được phép dùng nhãn test, có thể khác nhau giữa các lượt và phải đơn điệu theo cả hai điểm. Khi dùng quy tắc riêng từng loại, các loại vẫn được xếp hạng chung để tính một ROC AUC trên toàn bộ bộ ba của lượt. Mỗi cặp dương–âm hòa điểm được tính nửa điểm. Lấy trung bình đều các lượt rồi các fold.

| HMDD | Cách lấy lượt âm trong từng fold | AUC của tích hai điểm | AUC cao nhất, quy tắc chung | AUC cao nhất, riêng từng loại |
|---|---|---:|---:|---:|
| v2.0 | Trung bình 10 lượt TDRC | 0,92710 | 0,95085 | 0,97406 |
| v2.0 | Trung bình 10 lượt R4 | 0,92175 | 0,94721 | 0,97183 |
| v2.0 | Lượt tốt nhất trong 20 | 0,93458 | 0,95640 | 0,97810 |
| v3.2 | Trung bình 10 lượt TDRC | 0,89042 | 0,91356 | 0,92355 |
| v3.2 | Trung bình 10 lượt R4 | 0,89059 | 0,91378 | 0,92381 |
| v3.2 | Lượt tốt nhất trong 20 | 0,89673 | 0,91902 | 0,92912 |

**Đối chiếu với số in.** Ở v2.0, ngay cả lượt âm thuận lợi nhất trong mỗi fold cũng cho cận 0,95640 khi dùng chung quy tắc, thấp hơn cả 0,9669 và 0,9738. Trên đủ mười lượt TDRC, quy tắc riêng từng loại cho phép dựng hai ví dụ cho AUC 0,9669173 và 0,9738011, lần lượt làm tròn tới từng cách đọc. Ở v3.2, quy tắc chung còn dưới 0,9181 khi lấy trung bình đủ mười lượt của từng bộ âm. Nếu chọn một lượt âm thuận lợi trong từng fold, có thể dựng AUC 0,9181010 bằng quy tắc chung. Nếu giữ đủ mười lượt TDRC, có thể dựng AUC 0,9181007 bằng quy tắc riêng từng loại. Các ví dụ lần lượt cho hòa điểm các nhóm xếp hạng thấp sau khi xem nhãn test. Chúng chứng minh khả năng đạt một số AUC đã làm tròn, chưa xác định cách chấm của tác giả.

**Kiểm chứng.** Với mỗi đoạn của đường ROC đạt cận, quy hoạch động tìm cách phân nhóm điểm. Phép ghép các xung đột thứ tự kiểm độc lập rằng mọi ngưỡng đơn điệu đều nằm trên hoặc dưới đường thẳng đỡ tương ứng. Thứ hạng dựng lại thỏa điều kiện đơn điệu, có AUC khớp với scikit-learn và F1 tốt nhất theo ngưỡng khớp kết quả đã lưu trong cả 400 trường hợp. Ngoài ra đã vét cạn mọi cách xếp hạng có cho phép hòa trên 24 trường hợp năm điểm. Các ví dụ đạt số in được kiểm lại bằng đếm cặp dương–âm. Hai tệp kết quả lưu các đỉnh ROC theo thứ tự FP,TP và số đoạn giữ lại ở từng lượt để dựng lại ví dụ.

**Kết luận.** Có thể đạt riêng AUC công bố ở cả hai bộ dữ liệu trong các điều kiện hồi cứu nêu trên. Trên cùng các checkpoint và mẫu test, F1 trung bình năm fold vẫn có cận 0,91782 và 0,84723 so với 0,9278 và 0,8674 trong bài. Vì vậy, cách kết hợp đơn điệu hai đầu dự đoán chưa thể giải thích đồng thời hai chỉ số. Phép kiểm này chưa cho cận AUPR và không áp dụng cho các checkpoint hoặc mẫu test khác.

Lệnh chấm là `python -B paper_repro/check_table4_monotone_auc.py`. [Đường ROC và các ví dụ v2.0](../paper_repro/evidence/table4-v20/monotone-head-auc.json) · [Đường ROC và các ví dụ v3.2](../paper_repro/evidence/table4-v32/monotone-head-auc.json)

## Bảng 4 · Cận F1 khi chấm từng loại liên kết rồi lấy trung bình

Hai phép kiểm trước tối ưu F1 trên tất cả các bộ ba hoặc chỉ đổi ngưỡng của tích hai đầu dự đoán theo loại. Ở đây cho mỗi loại một quy tắc riêng, đơn điệu theo cả điểm tồn tại lẫn điểm loại. Tính F1 nhị phân trong mỗi loại, sau đó cho mỗi loại trọng số bằng nhau (macro) hoặc trọng số tỷ lệ với số bộ ba dương của loại đó. Cách tính này là giả thuyết về Bảng 4. Mã CV_triplet của TDRC gom điểm các bộ ba vào một mảng trước khi tính chỉ số. Mô tả CVtriplet của DHGCMDA chưa xác định cách gộp theo loại. [Mã TDRC](../faithful_repro/lit/TDRC/experiments.py#L103) · [Bản xuất bản, trang 14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=14)

| HMDD | Cách gộp F1 từng loại | Trung bình 10 lượt TDRC | Trung bình 10 lượt R4 | Chọn lượt tốt nhất trong 20 ở mỗi fold | F1 Bảng 4 |
|---|---|---:|---:|---:|---:|
| v2.0 | Macro | 0,90254 | 0,89805 | 0,91337 | 0,9278 |
| v2.0 | Theo số dương | 0,90867 | 0,90493 | 0,91782 | 0,9278 |
| v3.2 | Macro | 0,80864 | 0,80809 | 0,81694 | 0,8674 |
| v3.2 | Theo số dương | 0,83987 | 0,84021 | 0,84691 | 0,8674 |

Mỗi ô là cận có thể đạt khi cho dùng nhãn test chọn quy tắc riêng ở từng lượt. Tất cả các loại trong một fold dùng chung lượt âm. Tổng số dương khác nhau ngoài fold là 1.679 trên v2.0 và 11.748 trên v3.2. Trên v3.2, target có 3.997 bộ ba dương và cận F1 trung bình trên TDRC là 0,87645. Epigenetics có 403 bộ ba dương và cận 0,72602. Vì vậy hai loại này đóng góp rất khác nhau khi chuyển từ trọng số bằng nhau sang trọng số theo số dương.

**Nếu cộng số đếm trước.** Trong từng bộ âm, giữ đủ 50 lượt (năm fold × mười lượt), cộng TP, FP, FN riêng từng loại rồi mới tính các F1 và trung bình. Mỗi bộ ba dương góp mười lượt chấm. Tối ưu lại các quyết định theo mục tiêu gộp này. Trên TDRC và R4 tương ứng, cận macro v2.0 là 0,90344 và 0,89895, cận theo số dương là 0,90849 và 0,90476. Ở v3.2 các cặp số tương ứng là 0,80880 và 0,80811, cùng 0,83979 và 0,84008. Phép cộng số đếm này áp dụng cho đủ 50 lượt cố định của từng bộ âm.

**Kiểm chứng và kết luận.** Đã đối chiếu mốc ngưỡng trên tích hai điểm với lần chấm trước ở cả 200 lượt. Với hai đầu điểm riêng, dựng quyết định đạt cận bằng quy hoạch động và kiểm tối ưu độc lập bằng chi phí tối thiểu của các xung đột thứ tự. Vét cạn thêm 40 trường hợp nhỏ có hòa điểm và 20 trường hợp cộng số đếm nhiều lượt. Với cách lấy trung bình từng fold, ngay cả cận theo số dương và lượt âm thuận lợi nhất vẫn thấp hơn F1 công bố 0,00998 ở v2.0 và 0,02049 ở v3.2. Đổi giữa hai cách cho trọng số loại đã xét không giải thích được độ lệch trên các checkpoint và tập âm này. Tình trạng tái hiện vẫn là một phần.

Lệnh chấm là `python -B paper_repro/check_table4_type_mean_f1.py`. [Số đếm theo loại v2.0](../paper_repro/evidence/table4-v20/type-mean-monotone-f1.json) · [Số đếm theo loại v3.2](../paper_repro/evidence/table4-v32/type-mean-monotone-f1.json)

## Bảng 4 · Có thể buộc loại liên kết dự đoán đứng đầu mới gọi bộ ba là dương?

Mã Top-1 của bản phát hành lấy loại có xác suất cao nhất trên từng cặp miRNA–bệnh. Để kiểm tra liệu có thể dùng điều kiện này trong CV bộ ba, giữ mọi bộ ba dương ngoài fold trong mẫu số. Chỉ cho phép gọi một bộ ba là dương nếu loại được hỏi đứng trong k vị trí đầu trên chính cặp đó. Với P bộ ba dương và H bộ ba qua điều kiện, TP tối đa bằng H. Ngay cả khi nhận đúng toàn bộ H và tránh được mọi FP, F1 gộp trong fold chỉ bằng 2H/(P+H). Cận áp dụng cho bất kỳ mẫu âm và bất kỳ cách quyết định nào sau bước lọc. Nó phụ thuộc vào thứ hạng loại trên dương test và cách gộp F1. [Đối chiếu mã Top-1](../paper_repro/trace_table3_metrics.py)

| HMDD | k | Dương đủ điều kiện theo tên loại | Cận F1 trung bình năm fold theo tên loại | Cận nếu được đổi thứ tự kênh chung cả năm fold | Cận nếu được đổi thứ tự kênh riêng từng fold |
|---|---:|---:|---:|---:|---:|
| v2.0 | 1 | 298 / 1.679 | 0,29903 | 0,58754 | 0,58817 |
| v2.0 | 2 | 621 / 1.679 | 0,53890 | 0,78646 | 0,80144 |
| v2.0 | 3 | 1.113 / 1.679 | 0,79581 | 0,92897 | 0,93526 |
| v3.2 | 1 | 3.933 / 11.748 | 0,50148 | 0,51344 | 0,51757 |
| v3.2 | 2 | 7.939 / 11.748 | 0,80651 | 0,80651 | 0,80651 |
| v3.2 | 3 | 9.965 / 11.748 | 0,91786 | 0,91796 | 0,91796 |
| v3.2 | 4 | 10.974 / 11.748 | 0,96586 | 0,96993 | 0,97061 |

**So với Bảng 4.** Để F1 trung bình có thể làm tròn đến 0,9278 hoặc 0,8674 theo đúng tên loại, điều kiện cần là cho phép ít nhất bốn loại ở v2.0 và ba loại ở v3.2. Đây mới là điều kiện về số dương có thể thu hồi. Chẳng hạn ở v3.2, khi giữ ba loại, dùng tích hai đầu và ngưỡng validation trên đủ mười lượt TDRC cho F1 **0,75855**. Cho phép chọn ngưỡng test lẫn lượt âm tốt nhất trong 20 lượt mỗi fold cũng chỉ đạt **0,77274** với điểm tích này. Khi cộng số đếm năm fold trước, cận Top-1 theo tên loại lần lượt là 0,30147 và 0,50163.

**Kiểm cách đánh số kênh.** Duyệt mọi ánh xạ một-một giữa tên loại và kênh điểm (24 trên v2.0, 120 trên v3.2), kể cả cho dùng nhãn test để chọn. Ngay khi chọn riêng từng fold, cận Top-2 vẫn thấp hơn F1 công bố ở cả hai phiên bản. Riêng Top-3 v2.0 có cận 0,92897 khi cho đổi thứ tự kênh chung, nên chỉ phép đếm dương này chưa đủ loại trừ trường hợp đó. Việc đổi thứ tự là đối chứng độ nhạy, chưa có bằng chứng tác giả đã đổi kênh.

**Kiểm số liệu.** Đã khớp hash điểm và fold, kiểm đủ ID dương ngoài fold và giữ mọi loại hòa ở biên k. Không có dương test nào hòa ở biên. Khi giữ đủ loại, khôi phục kết quả ngưỡng validation từng bộ âm và cận ngưỡng trên tích hai điểm ở cả 200 lượt. Nghiệm gán kênh riêng từng fold cũng khớp phép gán tối ưu trên ma trận số đếm; 32 ví dụ nhỏ kiểm riêng phép tối ưu ngưỡng khi một phần dương bị loại. Phép thử xác định giới hạn của việc chuyển quy tắc Top-1 sang CV bộ ba trên các checkpoint tái lập. Cách chấm Bảng 4 của tác giả vẫn chưa xác định.

Lệnh chấm là `python -B paper_repro/check_table4_type_rank_gate.py`. [Số đếm và F1 từng lượt v2.0](../paper_repro/evidence/table4-v20/type-rank-gate.json) · [Số đếm và F1 từng lượt v3.2](../paper_repro/evidence/table4-v32/type-rank-gate.json)

## Bảng 4 v2.0 · Kiểm cận Top-3 sau khi tính cả mẫu âm và đổi thứ tự kênh

Phép đếm dương ở mục trước cho cận F1 0,92897 nếu chọn một ánh xạ tên loại vào kênh điểm dùng chung năm fold, giữ ba loại đầu, nhận đúng mọi dương qua bước lọc và không mắc FP. Số công bố là 0,9278. Để kiểm giả định về FP, giữ nguyên 1.679 bộ ba dương ngoài fold và đưa đủ mười lượt âm TDRC cùng mười lượt R4 mỗi fold trở lại phép chấm. Với mỗi ánh xạ trong 24 hoán vị, dùng cùng một kênh cho bước xét hạng và lấy điểm của loại đó. Bộ ba rớt Top-3 vẫn đóng góp FN nếu là dương. Đối chứng giữ đủ bốn loại bỏ điều kiện về hạng.

| Điều kiện về loại | Quy tắc chấm sau bước xét hạng | Đúng tên kênh | Ánh xạ tốt nhất dùng chung năm fold | Chọn ánh xạ riêng từng fold |
|---|---|---:|---:|---:|
| Top-3 | Ngưỡng trên tích hai điểm | 0,70414 | 0,83139 | 0,83877 |
| Top-3 | Quy tắc đơn điệu riêng từng loại | 0,73951 | **0,85625** | **0,86335** |
| Giữ đủ bốn loại | Ngưỡng trên tích hai điểm | 0,87462 | 0,88647 | 0,88784 |
| Giữ đủ bốn loại | Quy tắc đơn điệu riêng từng loại | 0,91782 | **0,92012** | **0,92286** |

Bảng lấy trung bình đều F1 của năm fold, mỗi fold được chọn một lượt âm thuận lợi nhất trong 20 lượt. Mỗi lượt được biết nhãn test để chọn ngưỡng hoặc quy tắc kết hợp điểm tồn tại và xác suất của kênh đã gán. Khi buộc dùng đủ mười lượt, cận Top-3 với ánh xạ chung và quy tắc đơn điệu riêng từng loại là 0,84553 trên TDRC và 0,84212 trên R4. Ánh xạ chung đạt 0,85625 khi được chọn lượt cũng chính là ánh xạ đạt 0,92897 khi chỉ đếm dương.

**Cộng số đếm trước.** Tối ưu trực tiếp F1 gộp trên năm fold với quy tắc đơn điệu riêng từng loại. Với Top-3, cận là 0,85653 khi giữ một ánh xạ chung và 0,86336 khi được chọn ánh xạ riêng từng fold. Nghiệm sau đạt 1.409 TP, 176 FP và 270 FN. Khi giữ đủ bốn loại, hai cận lần lượt là 0,92008 và 0,92276. Với đúng thứ tự kênh và đủ bốn loại, khôi phục đúng phân số 3.116/3.395 của đối chứng trước.

**Kiểm và kết luận.** Tính các đỉnh ROC có thể đạt bằng quy tắc đơn điệu trong từng tổ hợp loại truy vấn và kênh dự đoán. Tối ưu F1 theo số đếm nguyên trên bốn loại, với cùng một lượt âm trong mỗi fold. Các cận của ánh xạ gốc khớp từng lượt với đối chứng đã lưu khi giữ đủ kênh. Vét cạn thêm 40 bộ điểm nhỏ cho bước lọc và 9 phép so khi gộp nhiều fold và đổi ánh xạ. Trên các checkpoint và lượt âm đã xét, đổi thứ tự kênh ở bước chấm không giải thích được F1 Bảng 4 đến bốn chữ số, kể cả khi bỏ điều kiện Top-3. Kết luận chỉ bao phủ cách chấm đơn điệu theo hai điểm sau khi gán kênh. Thí nghiệm không xác định thứ tự nhãn trong lần huấn luyện của tác giả.

Lệnh chấm là `python -B paper_repro/check_v20_table4_channel_maps.py`. [Kết quả từng ánh xạ, lượt âm và nghiệm gộp](../paper_repro/evidence/table4-v20/permuted-top3-f1.json)

## Bảng 4 v2.0 · Xác định nhãn huấn luyện từ CSV, số đếm của loss và đầu vào KNN

Trên CSV của release `06f9ba3`, 1.679 bộ ba thuộc 1.498 cặp, trong đó 161 cặp có nhiều loại. Bộ nạp của release ghi tên bốn mã 1–4 lần lượt là circulation, epigenetics, target và genetics. Việc đối chiếu tên trong HMDD cũ cho cách đọc khác ở mã 3–4. Khi giữ dòng cuối cùng của mỗi cặp, số nhãn theo mã là 367, 157, 293 và 681, đúng với bốn hằng số trong loss. Trong 24 thứ tự ưu tiên cố định, chỉ thứ tự tăng dần **1 → 2 → 3 → 4** cho bốn số này. Các thứ tự còn lại thay đổi từ 1 đến 161 nhãn cặp trên toàn dữ liệu. [Bộ nạp CSV của release](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3/prepareData.py) · [Loss và đầu vào KNN](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3/main_experiments_hetero1.py) · [Đối chiếu tên HMDD](#doi-chieu-kenh-v20)

**Bốn số đếm xác định được đến từng cặp trong điều kiện nào?** Giữ tập loại được ghi nhận của mỗi cặp, yêu cầu mỗi cặp chọn đúng một loại có trong tập đó và giữ bốn số đếm trên. Tổng mã số của 1.498 lựa chọn khi đó bắt buộc bằng 4.284. Chọn mã lớn nhất có mặt ở từng cặp đã đạt đúng 4.284. Đổi dù chỉ một lựa chọn sẽ làm tổng giảm. Phép gán tối ưu độc lập trên 161 cặp đa nhãn cũng cho số cặp tối đa có thể đổi là 0. Kết quả này xác định ma trận nhãn trên toàn CSV v2.0 với các giả định đã nêu. Các hằng số trong release chưa xác nhận scorer hay split của lần công bố.

**Năm fold tái lập.** Lọc dòng CSV theo ID fit rồi chạy đúng bộ nạp của release. Từng ma trận ghép giữa nhãn và view tương đồng khớp SHA-256 đã ghi khi chạy năm checkpoint, đủ **20/20 đầu vào**. Ở từng fold, duy nhất thứ tự 1 → 2 → 3 → 4 trong 24 thứ tự tái tạo toàn bộ nhãn fit. Nếu chỉ có nhãn thắng trên toàn dữ liệu mà mất thứ tự các dòng CSV, một phần cặp vẫn mơ hồ sau khi bỏ dòng ngoài fit:

| Fold | Cặp fit có nhiều loại | Cặp fit thiếu loại thắng toàn dữ liệu | Trong đó còn ít nhất hai loại để chọn |
|---|---:|---:|---:|
| 0 | 94 | 33 | 4 |
| 1 | 94 | 33 | 2 |
| 2 | 87 | 34 | 1 |
| 3 | 95 | 25 | 2 |
| 4 | 94 | 35 | 5 |

**Đổi mã trước khi dựng đồ thị.** Kiểm riêng phép đổi mã 3 và 4 vì đây là hoán vị chung cho cận F1 cao nhất ở đối chứng giữ đủ bốn kênh và dùng quy tắc đơn điệu trong mục trước. Nếu đổi thứ tự ưu tiên nhưng giữ nguyên số mã, 34–36 cặp fit đổi loại giữa target và genetics mỗi fold. Nếu giữ nguyên thứ tự dòng CSV, chỉ đổi số 3 ↔ 4 rồi giải mã về tên loại, mọi nhãn sinh học vẫn khớp. Tuy nhiên, phép dựng KNN của release tính khoảng cách từ ma trận có chứa chính các số mã. Chạy hàm của release với 13 thành viên mỗi siêu cạnh cho kết quả sau; mỗi khoảng là nhỏ nhất–lớn nhất qua năm fold.

| View | Số tâm | Tâm có ít nhất một thành viên KNN đổi khi chỉ đổi ưu tiên | Tâm có ít nhất một thành viên KNN đổi khi chỉ đổi số mã |
|---|---:|---:|---:|
| miRNA 1 | 495 | 30–37 | 173–187 |
| miRNA 2 | 495 | 32–57 | 210–224 |
| Bệnh 1 | 383 | 10–108 | 64–166 |
| Bệnh 2 | 383 | 11–132 | 65–185 |

Cả 20 ma trận truyền thông tin suy ra từ KNN cũng thay đổi khi chỉ đổi số mã. Phép đo dừng ở đồ thị đầu vào, nên chưa ước lượng hiệu lên F1 sau huấn luyện. Giữ nguyên nhãn và mã của release cho nhánh tái hiện v2.0. Không có căn cứ từ CSV, loss hoặc đầu vào của các checkpoint hiện có để ưu tiên huấn luyện lại với thứ tự đảo.

Lệnh chấm là `python -B paper_repro/check_v20_training_label_order.py`, với `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS` và `OMP_NUM_THREADS` bằng 1. [Số đếm, thứ tự, hash và thay đổi KNN từng fold](../paper_repro/evidence/table4-v20/training-label-order.json)

## Bảng 4 v3.2 · Kiểm nhãn huấn luyện trên phân hoạch 42 và tác động trực tiếp ở cặp đổi nhãn

**Phạm vi của tên loại.** Kết quả v2.0 xác định ưu tiên mã CSV 1 → 2 → 3 → 4. Tên target cho mã 3 và genetics cho mã 4 là tên ghi trong release. Trong các bản HMDD cũ có tên loại, 194 dòng mã 3 chỉ khớp genetics và 433 dòng mã 4 chỉ khớp target. Khi truy v3.2, dùng tên từ hồ sơ HMDD đã căn ID và ánh xạ rõ sang kênh của bản chuyển. [Đối chiếu ngữ nghĩa kênh 3–4](#doi-chieu-kenh-v20)

**Nhánh đã chạy.** Trên phân hoạch seed 42, dùng lại hai bản ghi HMDD có hash đã lưu, giữ lần xuất hiện đầu hoặc cuối của mỗi bộ ba lặp, lọc theo ID fit rồi chạy bộ nạp. Cả bốn cách đọc cho đúng hash ma trận nhãn của cả năm checkpoint. Trong 120 thứ tự ưu tiên, chỉ **circulation → epigenetics → genetics → target → tissue** khớp số đếm nhãn đã gộp ở từng fold. Hai bản HMDD có thể cùng nguồn. Số đếm theo loại của hàm loss trên nhánh này dùng toàn bộ bộ ba fit trước khi gộp. Chẳng hạn ở fold 0, theo thứ tự kênh circulation / epigenetics / target / genetics / tissue, số nhãn giữ lại là 1.059 / 134 / 2.278 / 478 / 2.798, còn số dùng để tính trọng số loss là 1.658 / 293 / 2.883 / 826 / 2.798. Số sau giữ nguyên khi chỉ đảo thứ tự các dòng CSV. [Truy nguồn tên và thứ tự bản ghi](../paper_repro/evidence/table4-v32/scalar-label-order-lineage.json)

**Nếu gộp trước khi chia.** Dựng nhãn thắng trên toàn tập rồi giữ ma trận này ở những cặp có ít nhất một bộ ba fit. Thao tác đó thay đổi nhãn của 472 / 475 / 470 / 496 / 462 cặp lần lượt ở năm fold. Định danh được chính xác nguồn của cả 2.375 lượt thay đổi: 1.695 nhãn thuộc test và 680 thuộc validation. Đây là số lượt cặp–fold trong phương án giả định. Các checkpoint đã chấm khớp với cách lọc theo fit trước.

| Phương án xác định cặp đổi nhãn | Số cặp fit đổi mỗi fold | F1 nếu sửa đúng toàn bộ truy vấn trên các cặp đó, TDRC | Cùng phép sửa, R4 | Cận khi còn được chọn ngưỡng test và lượt âm tốt nhất mỗi fold |
|---|---:|---:|---:|---:|
| Thứ tự trong `triplets.csv` của fork | 56–63 | 0,81391 | 0,81359 | 0,82432 |
| Thứ tự trong CSV đầu vào pipeline của fork | 362–409 | 0,81467 | 0,81439 | 0,82505 |
| Gộp toàn HMDD trước rồi giữ các cặp fit | 462–496 | 0,81711 | 0,81681 | 0,82718 |

Hai cột giữa giữ ngưỡng validation và lấy trung bình mười lượt âm mỗi fold. Mốc trước khi sửa là 0,81378 trên TDRC và 0,81346 trên R4. Hai CSV của fork đã được đọc lại từ cùng commit và lọc theo đúng bộ ba fit. Với mỗi phương án, cho phép trả lời đúng mọi bộ ba test trên cặp đổi nhãn. Ở các cặp khác, giữ điểm tích của checkpoint đang xét. Cột cuối tối ưu thêm một ngưỡng chung trong từng lượt và chọn một trong 20 lượt âm của mỗi fold. Cả 11.748 bộ ba dương xuất hiện đúng một lần ngoài fold. Đã kiểm cách tìm ngưỡng bằng vét cạn trên 64 ví dụ nhỏ có điểm hòa.

**Kết luận.** Thứ tự nhãn của nhánh tái lập v3.2 truy được tới dữ liệu nguồn và năm ma trận fit. Ngay cả phương án sửa cục bộ thuận lợi nhất đã xét cũng chỉ đạt F1 0,82718, còn cách 0,8674 của Bảng 4 là 0,04022. Cận này chỉ áp dụng khi giới hạn thay đổi vào các cặp đã xác định cùng phép đổi ngưỡng nêu trên. Huấn luyện lại với nhãn khác có thể thay điểm của các cặp khác qua đồ thị. Chưa có hiện vật gắn với lần công bố để xác nhận tác giả đã dùng nguồn và thứ tự nào.

Lệnh chấm là `python -B paper_repro/check_v32_split_label_order.py`. [Hash nhãn, nguồn nhãn lộ và số đếm từng lượt trên v3.2](../paper_repro/evidence/table4-v32/split42-training-label-order.json)

## Bảng 4 v3.2 · Huấn luyện lại để đo ảnh hưởng ngoài các cặp bị đổi nhãn

Ở fold 0 của phân hoạch 42, lọc `triplets.csv` của fork theo đúng 8.458 bộ ba fit rồi giữ nhãn cuối trên mỗi cặp. So với thứ tự từ bản ghi HMDD, 60 trong 6.747 cặp fit đổi nhãn, trải trên 49 miRNA và 36 bệnh. Huấn luyện lại bản chuyển năm loại với seed khởi tạo 1234, 67.470 cặp âm fit, bốn ma trận tương đồng, lịch dựng đồ thị và trọng số loss từ toàn bộ bộ ba fit như lượt gốc. Cả hai dùng epoch 40 đã được validation của lượt gốc chọn trước phép so. Chạy lại nhánh HMDD khôi phục từng phần tử của sáu kênh điểm tại checkpoint. Đối chiếu hai nhánh trên cùng 2.350 bộ ba dương và mười lượt âm mỗi bộ.

| Bộ âm | Thứ tự nhãn | AUC | AUPR | F1 ở ngưỡng validation của HMDD | F1 ở ngưỡng validation riêng |
|---|---|---:|---:|---:|---:|
| TDRC | Bản ghi HMDD | 0,89274 | 0,88907 | 0,81665 | 0,81665 |
| TDRC | CSV của fork | 0,89266 | 0,88871 | 0,81699 | 0,81570 |
| R4 | Bản ghi HMDD | 0,89434 | 0,89150 | 0,81813 | 0,81813 |
| R4 | CSV của fork | 0,89408 | 0,89095 | 0,81806 | 0,81644 |

**Các dự đoán đổi ở đâu?** Giữ ngưỡng của nhánh HMDD (0,0451733) để hai mô hình dùng cùng quy tắc quyết định. Có 23 bộ ba dương test trên chính các cặp bị đổi nhãn fit. Điểm của cả 23 thay đổi nhưng mọi quyết định dương/âm trên các cặp đó đều được giữ nguyên ở cả hai bộ âm. Có 772 bộ ba dương test không chung miRNA lẫn bệnh với bất kỳ cặp nào trong 60 cặp đổi nhãn. Trong nhóm này, 39 quyết định đổi chiều, số TP ròng tăng một. Trên TDRC còn có trung bình 65,7 quyết định đổi chiều ở các bộ ba âm cùng nhóm, số FP ròng tăng 18,5 mỗi lượt. Nhóm còn lại có 1.555 dương test; 25 quyết định đổi chiều và số TP tăng 13. Các hiệu ròng nhỏ do có cả hai chiều đổi dự đoán. Khi nhánh CSV tự chọn ngưỡng trên validation, ngưỡng tăng lên 0,0490547.

**Đối chiếu với R4 ở phân hoạch 1234.** Dùng các mô hình đã huấn luyện ở fold 0, epoch 30. Chuyển từ ưu tiên theo mã release sang thứ tự CSV làm đổi 213 nhãn. Khi giữ trọng số lớp cố định, AUC trên TDRC tăng 0,00713, trong đó +0,00699 đến từ so sánh giữa dương và âm đều nằm ngoài 213 cặp. Khi tính lại trọng số từ nhãn giữ lại trong từng nhánh, hiệu AUC của cùng phép đổi thứ tự là −0,00069. Nếu so trực tiếp thứ tự bản ghi HMDD với CSV và tính lại trọng số, có 65 cặp đổi nhãn và hiệu AUC là −0,00011. Các phép so này dùng R4 và phân hoạch khác với bảng trên.

**Quyết định.** Đổi thứ tự nhãn khi huấn luyện thực sự thay đổi phân loại ngoài các cặp bị tác động trực tiếp, kể cả trên cặp không chung cả hai đầu mút. Vì vậy cận sửa cục bộ ở mục trước chỉ dùng cho phép sửa đầu ra trên mô hình cố định. Ở fold đã chạy của nhánh chính, thứ tự CSV cho AUC, AUPR và F1 ở ngưỡng validation riêng đều thấp hơn nhẹ trên cả hai bộ âm. Giữ thứ tự có bằng chứng từ bản ghi HMDD làm mốc. Mười lượt âm cùng dùng một mô hình và tập dương, nên chưa thể kết luận về trung bình năm fold hoặc xác định thứ tự của tác giả từ các chênh lệch này.

Chạy `python -B paper_repro/check_v32_split42_order_refit.py --train` để huấn luyện và chấm, bỏ `--train` để chấm từ kho điểm. Nhánh đối chứng dùng `python -B paper_repro/check_v32_triplet_outer_refit.py --fold 0 --control`. Phép so R4 dùng `python -B paper_repro/check_v32_order_nonlocal.py`. Ba biến luồng OPENBLAS_NUM_THREADS, MKL_NUM_THREADS, OMP_NUM_THREADS bằng 1. [Đối chứng seed 42 theo lượt và nhóm cặp](../paper_repro/evidence/table4-v32/split42-local-csv-refit-effects.json) · [Điểm sáu kênh](../paper_repro/evidence/table4-v32/split42-local-csv-refit-fold0.npz) · [So sánh từ các lượt R4](../paper_repro/evidence/table4-v32/order-nonlocal-r4-fold0.json)

## Bảng 4 v3.2 · Đổi ưu tiên nhãn lúc huấn luyện trên đủ năm fold

Giữ kết quả fold 0, huấn luyện thêm fold 1–4 với thứ tự trong `triplets.csv` của fork. Lượt HMDD và CSV trong cùng fold dùng chung bộ ba fit, mẫu âm huấn luyện, bốn ma trận tương đồng, số đếm dùng để tính trọng số loss và seed khởi tạo. Dùng các epoch 40/40/30/30/40 mà nhánh HMDD đã chọn bằng validation. Số cặp fit đổi nhãn là 60/63/56/63/63. Đã khớp từng ID và thứ tự hàng với kho điểm gốc, xác nhận tất cả 11.748 bộ ba dương xuất hiện đúng một lần ngoài fold. Bảng lấy trung bình mười lượt âm rồi trung bình đều năm fold.

| Bộ âm | Thứ tự nhãn | AUC | AUPR | F1 theo ngưỡng validation riêng | F1 theo ngưỡng HMDD cố định | F1 tối đa nếu dùng nhãn test chọn ngưỡng từng lượt |
|---|---|---:|---:|---:|---:|---:|
| TDRC | Bản ghi HMDD | 0,89042 | 0,88777 | 0,81378 | 0,81378 | 0,81721 |
| TDRC | CSV của fork | 0,89134 | 0,88848 | 0,81346 | 0,81429 | 0,81848 |
| R4 | Bản ghi HMDD | 0,89059 | 0,88885 | 0,81346 | 0,81346 | 0,81671 |
| R4 | CSV của fork | 0,89147 | 0,88943 | 0,81299 | 0,81388 | 0,81806 |

**Độ nhất quán giữa các fold.** Trên cả hai bộ âm, AUC và AUPR tăng ở fold 1–4 và giảm ở fold 0. F1 theo ngưỡng validation riêng tăng ở fold 2 và 3, giảm ở fold 0, 1 và 4. Trên TDRC, hiệu F1 từng fold của CSV trừ HMDD lần lượt là −0,00095 / −0,00417 / +0,00498 / +0,00358 / −0,00504. Dùng cùng ngưỡng HMDD cho cả hai nhánh thì F1 trung bình TDRC tăng 0,00052. Chọn ngưỡng validation riêng thì F1 trung bình giảm 0,00032. Cột cuối dùng nhãn test để chẩn đoán ảnh hưởng của ngưỡng cho đúng điểm tích đã lưu.

**Vị trí thay đổi quyết định.** Với cùng ngưỡng HMDD trong từng fold, 341 trong 11.748 bộ ba dương đổi quyết định sau khi huấn luyện lại. Có 1/124 bộ ba đổi quyết định ở chính cặp đã đổi nhãn, 140/7.403 ở cặp khác có chung đầu mút, và 200/4.221 ở cặp không chung miRNA lẫn bệnh với cặp đổi nhãn trong fold. Số TP ròng tăng tương ứng 1, 8 và 32. Phép đếm đã đối chiếu giữa hai bộ âm vì cả hai dùng chung các bộ ba dương.

**Kết luận.** Trên phân hoạch 42, thứ tự CSV làm AUC tăng khoảng 0,0009 và F1 theo ngưỡng validation riêng giảm dưới 0,0005 ở cả hai bộ âm. Ngay cả khi chọn ngưỡng bằng nhãn test cho từng lượt, F1 của nhánh CSV còn cách 0,8674 công bố ít nhất 0,04892 khi lấy trung bình đủ mười lượt của mỗi bộ âm. Giữ thứ tự từ hồ sơ HMDD làm cấu hình chính, lưu CSV như đối chứng độ nhạy. Hai nhánh chỉ dùng một phân hoạch và cùng các epoch của nhánh HMDD. Kết quả chưa xác định tác giả đã sử dụng thứ tự nào hoặc kết quả sẽ ra sao nếu chọn lại epoch cho CSV.

Từ môi trường dự án, chạy `python -B paper_repro/check_v32_split42_order_refit.py --fold N --train` cho fold cần dựng. Lệnh `python -B paper_repro/check_v32_split42_order_refit.py --summarize` chấm đủ năm fold từ kho điểm. [Kết quả từng fold, trung bình và số quyết định đổi theo nhóm](../paper_repro/evidence/table4-v32/split42-local-csv-refit-cv.json)

## Bảng 4 v3.2 · Cho từng thứ tự nhãn tự chọn epoch bằng validation

Ở đối chứng trước, nhánh CSV dùng epoch mà validation đã chọn cho HMDD. Lần này áp dụng cùng quy tắc chọn epoch cho từng nhánh trên phân hoạch 42. Cứ mười epoch chấm AUPR validation, giữ epoch đầu tiên đạt cực đại và dừng sau 100 epoch liên tiếp chưa vượt cực đại, với giới hạn 650. Mỗi checkpoint chọn ngưỡng F1 trên validation của chính nó. Trong cả năm lượt huấn luyện CSV, sáu kênh dự đoán ở mốc epoch cũ khớp từng phần tử với kho điểm của đối chứng trước. Mẫu âm fit, bốn ma trận tương đồng, bộ ba fit, trọng số loss, mã mô hình và seed trong từng fold cũng đã được đối chiếu. Đủ 11.748 bộ ba dương ngoài fold, mỗi bộ ba xuất hiện một lần trước khi ghép với các lượt âm.

| Bộ âm | Nhãn huấn luyện | Epoch chọn từ | AUC | AUPR | F1 theo ngưỡng validation riêng |
|---|---|---|---:|---:|---:|
| TDRC | Bản ghi HMDD | HMDD | 0,89042 | 0,88777 | 0,81378 |
| TDRC | CSV của fork | HMDD | 0,89134 | 0,88848 | 0,81346 |
| TDRC | CSV của fork | CSV | 0,89158 | 0,88867 | 0,81463 |
| R4 | Bản ghi HMDD | HMDD | 0,89059 | 0,88885 | 0,81346 |
| R4 | CSV của fork | HMDD | 0,89147 | 0,88943 | 0,81299 |
| R4 | CSV của fork | CSV | 0,89160 | 0,88949 | 0,81409 |

**Hai fold quyết định mức thay đổi.** Epoch CSV chuyển từ 40 sang 50 ở fold 0 và từ 40 về 30 ở fold 4. Ba fold 1–3 giữ nguyên 40/30/30, với điểm dự đoán trùng từng phần tử. Ở fold 4, AUPR validation tăng từ 0,88805 lên 0,88887, trong khi AUPR test trên TDRC giảm 0,00039 và F1 test tăng 0,00479. Mỗi ô trong bảng lấy trung bình mười lượt của bộ âm trong fold rồi trung bình đều năm fold.

**Vai trò của ngưỡng.** Nếu mang ngưỡng của checkpoint CSV cũ sang checkpoint CSV mới, F1 trung bình là 0,81206 trên TDRC và 0,81149 trên R4. Chọn ngưỡng validation lại đưa F1 lên 0,81463 và 0,81409. Nếu dùng nhãn test hồi cứu để chọn ngưỡng tốt nhất riêng trong từng lượt trên đúng điểm tích này, trung bình đạt 0,81785 và 0,81714. Các số sau cùng chỉ đo giới hạn của thay ngưỡng cho các checkpoint đã chọn.

**Quyết định.** Khi hai nhánh tự chọn epoch, hiệu F1 trung bình của CSV trừ HMDD chuyển thành +0,00086 trên TDRC và +0,00063 trên R4. Nhánh CSV vẫn cách F1 công bố 0,8674 lần lượt 0,05277 và 0,05331. Kết quả năm fold thu hẹp giả thuyết chọn epoch trên phân hoạch 42. Thứ tự từ bản ghi HMDD tiếp tục là mốc có nguồn truy được, còn ưu thế nhỏ của CSV trên một phân hoạch chưa xác định quy trình tác giả.

Chạy `python -B paper_repro/check_v32_csv_epoch_selection.py --fold N` cho fold cần huấn luyện. Bỏ đối số để kiểm đường validation và chấm lại đủ năm fold từ kho điểm. Ba biến luồng OPENBLAS_NUM_THREADS, MKL_NUM_THREADS và OMP_NUM_THREADS bằng 1. [Đối chứng chọn epoch và kết quả từng fold](../paper_repro/evidence/table4-v32/split42-local-csv-selected-cv.json)

## Bảng 4 · Cận AUPR của hai điểm dự đoán trên các bộ ba đã chấm

Trở lại đúng các checkpoint, mẫu dương và bộ âm của phép kiểm cận AUC. Với mỗi lượt, cho phép dùng nhãn test để chọn một hàm không giảm theo điểm tồn tại và điểm loại liên kết, kể cả cho nhiều bộ ba hòa điểm. Một quy tắc có thể áp dụng chung hoặc riêng cho từng loại. Cả hai trường hợp đều xếp hạng chung toàn bộ bộ ba trong lượt. Chấm diện tích hình thang của đường precision–recall, với precision bằng 1 ở điểm khởi đầu. Mỗi ô dưới đây là cực đại đạt được theo điều kiện ở đầu hàng, sau đó lấy trung bình đều theo fold. Cận áp dụng cho các checkpoint đã dùng dựng đường ROC, chưa kiểm các checkpoint tái huấn luyện theo thứ tự CSV.

| HMDD | Bộ âm | AUPR tối đa, quy tắc chung | AUPR tối đa, riêng từng loại |
|---|---|---:|---:|
| v2.0 | Đủ 10 lượt TDRC mỗi fold | 0,954437 | 0,975805 |
| v2.0 | Đủ 10 lượt R4 mỗi fold | 0,949799 | 0,973439 |
| v2.0 | Chọn lượt tốt nhất trong 20 ở từng fold | 0,960343 | 0,979687 |
| v3.2 | Đủ 10 lượt TDRC mỗi fold | 0,914704 | 0,926619 |
| v3.2 | Đủ 10 lượt R4 mỗi fold | 0,915375 | 0,927104 |
| v3.2 | Chọn lượt tốt nhất trong 20 ở từng fold | 0,920925 | 0,932843 |

**Vì sao đạt được cận.** Các đỉnh của đường ROC đã kiểm ở phép trước là các ngưỡng lồng nhau của một thứ hạng đơn điệu cụ thể. Với số dương đúng là t, mọi ngưỡng khả thi có ít nhất số dương giả trên biên ROC đó. Trên mỗi đoạn của biên, số dương giả có dạng m·t + b với b ≤ 0. Do đó cận precision t / ((1+m)·t+b) là hàm lồi trên đoạn có t > 0 và nằm dưới dây cung nối hai đầu. Ở cùng recall, giữ đỉnh có ít dương giả nhất. Đường bao lõm trên của các điểm (recall, precision) thu được nằm trên mọi đoạn hình thang khả thi. Để đạt đúng diện tích đó, giữ các ngưỡng tại đỉnh của đường bao và gán đồng điểm cho các khối ROC liên tiếp nằm giữa chúng. Nếu còn mẫu âm sau dương cuối cùng thì xếp chúng ở hạng cuối. Lập luận dùng đúng quy ước nội suy hình thang, nên cần kiểm riêng khi dùng average precision.

**Đối chiếu.** Quy tắc chung vẫn dưới cả hai cách đọc AUPR v2.0 (0,9669 hoặc 0,9738) và dưới AUPR v3.2 (0,9271), ngay cả khi chọn lượt âm tốt nhất từng fold. Với quy tắc riêng từng loại, ở v2.0 cận TDRC vượt cả hai mốc, còn cận R4 thấp hơn mốc 0,9738. Ở v3.2, cận TDRC thấp hơn mép dưới 0,92705 của khoảng làm tròn. Trên R4, thứ hạng dựng được đạt 0,92710407, làm tròn đúng 0,9271. Cùng thứ hạng đó cho AUC 0,923654 và F1 tối đa theo ngưỡng từng lượt 0,840379, so với 0,9181 và 0,8674 trong Bảng 4. Phép kiểm F1 trước đó còn cho cận 0,84723 ngay cả khi chọn lượt tốt nhất từng fold. Như vậy có thể khớp riêng ô AUPR trên R4 bằng hiệu chỉnh hồi cứu, trong khi F1 vẫn loại trừ khả năng khớp cả hàng bằng họ hàm này trên dữ liệu đã khóa.

**Kiểm chứng.** Đã đối chiếu cực đại với vét cạn thứ hạng có hòa trên 24 trường hợp năm điểm. Trên dữ liệu nghiên cứu, cả 400 thứ hạng đạt cận đều cho diện tích khớp scikit-learn trong phạm vi 10⁻¹². Hai tệp lưu các đỉnh ROC được giữ, diện tích dạng phân số và AUC/F1 đi kèm để có thể kiểm lại từng lượt. Lệnh chạy là `python -B paper_repro/check_table4_monotone_aupr.py`. [Kết quả v2.0](../paper_repro/evidence/table4-v20/monotone-head-aupr.json) · [Kết quả v3.2](../paper_repro/evidence/table4-v32/monotone-head-aupr.json)

### Kiểm tra F1 trên năm checkpoint CSV đã tự chọn epoch

Ở v3.2, dùng năm checkpoint được chọn bằng AUPR validation sau khi huấn luyện với thứ tự nhãn CSV trên phân hoạch 42. Trên đủ 11.748 bộ ba dương ngoài fold, từng lượt được phép dùng nhãn test để chọn vùng dự đoán dương tốt nhất riêng từng loại, miễn vùng đó đơn điệu theo cả hai điểm. Cận trên F1 trung bình là **0,841144 trên TDRC** và **0,841035 trên R4**. Nếu lấy lượt thuận lợi nhất trong cả 20 lượt của từng fold, cận tăng lên **0,847390**, còn cách F1 công bố 0,8674 một khoảng 0,020010. Con số tương ứng trên checkpoint huấn luyện theo thứ tự HMDD là 0,84723. Hai cách chọn nhãn và epoch đã thử đều để lại khoảng cách F1 trong cùng họ quy tắc và trên cùng các lượt âm.

Đã kiểm hash điểm và phân hoạch từng fold, đối chiếu F1 tối đa của điểm tích với kết quả trước và kiểm độc lập cận riêng từng loại bằng quy hoạch động cho đủ 100 lượt. Lệnh chạy là `python -B paper_repro/check_v32_csv_monotone_f1.py`. [Cận F1 từng lượt trên checkpoint CSV](../paper_repro/evidence/table4-v32/split42-local-csv-selected-monotone-f1.json)

## Bảng 4 · Mỗi âm có thể được tạo bằng cách thay một thành phần của một bộ ba dương?

Trang 14 của bản xuất bản mô tả rút ngẫu nhiên các bộ ba chưa ghi nhận, với số âm bằng số dương trong fold. Để phân biệt rút từ toàn tensor với cách tạo một âm cho từng dương, xét ba phép thay thế miRNA, bệnh hoặc loại liên kết. Mỗi phép giữ hai thành phần kia. Ứng viên âm là ô chưa ghi nhận trên tensor của đúng phiên bản HMDD. Trong một lượt, các ID âm phải khác nhau. Giữ điểm tích hai đầu dự đoán và ngưỡng validation của checkpoint đã khóa. Năm fold phủ đủ 1.679 bộ ba dương v2.0 và 11.748 bộ ba dương v3.2. [Bản xuất bản, trang 14](../paper_repro/evidence/public-artifacts/PMC13169815.1.pdf#page=14)

**Có thể nhận ra cách lấy âm từ ID.** Với mỗi lượt đã lưu, nối một dương với tất cả âm khác đúng một thành phần. Tìm ghép cặp tối đa, cho phép mỗi dương tự chọn thành phần thay. Một phủ đỉnh có cùng kích thước với ghép cặp xác nhận số dương còn thiếu là nhỏ nhất. Bảng dưới cho khoảng số dương thiếu đối tác trên 50 lượt của từng bộ âm.

| HMDD | Dương mỗi fold | TDRC | R4 |
|---|---:|---:|---:|
| v2.0 | 335–336 | 258–286 | 258–288 |
| v3.2 | 2.349–2.350 | 1.030–1.107 | 1.030–1.129 |

Như vậy không lượt nào trong 200 lượt đã lưu có thể được sinh hoàn toàn bằng ghép một âm với từng dương theo cách trên. Khi tự dựng lượt mới chỉ thay loại liên kết, v2.0 thiếu 0, 0, 2, 4, 2 âm theo thứ tự fold 0–4; v3.2 thiếu lần lượt 71, 61, 74, 57, 63. Các số này dùng toàn bộ ứng viên hợp lệ trước khi xem điểm.

**Nếu thực sự lấy âm bằng cách thay miRNA hoặc bệnh.** Cả hai cách đều đủ ứng viên trên mọi fold. Trong từng nhóm có cùng hai thành phần giữ lại, rút đều không hoàn lại số bộ ba âm bằng số dương trong nhóm. Chấm chung toàn fold, lấy kỳ vọng AUC từ số cặp thắng và hòa, và kỳ vọng F1 từ phân phối số dương giả khi cộng các nhóm. Kiểm công thức bằng vét cạn trên ví dụ có đồng điểm, rồi đối chiếu cách rút toàn tensor với kết quả đã lưu trên đủ mười fold.

| Nguồn âm | AUC v2.0 | F1 v2.0 | AUC v3.2 | F1 v3.2 |
|---|---:|---:|---:|---:|
| Rút đều từ toàn tensor chưa ghi nhận | 0,92438 | 0,85589 | 0,89125 | 0,81415 |
| Thay miRNA, giữ bệnh và loại | 0,70762 | 0,70619 | 0,63336 | 0,66569 |
| Thay bệnh, giữ miRNA và loại | 0,85236 | 0,76745 | 0,79544 | 0,73569 |

Cả hai cách ghép đều làm giảm điểm kỳ vọng trên cả hai phiên bản. Đây là kỳ vọng theo quy tắc lấy mẫu đã định. Riêng kết luận về 200 lượt lưu dựa trên ID và đúng cho từng lượt. Danh sách âm của lần công bố vẫn chưa xác định. Lệnh chạy là `python -B paper_repro/check_table4_single_coordinate_negatives.py`. [Bằng chứng v2.0](../paper_repro/evidence/table4-v20/single-coordinate-negatives.json) · [Bằng chứng v3.2](../paper_repro/evidence/table4-v32/single-coordinate-negatives.json)

### Thành phần loại của dương test có làm đổi số trung bình năm fold?

Số dương của từng loại giữa fold nhiều nhất và ít nhất chênh 9–23 bộ ba ở v2.0 và 15–66 ở v3.2. Vì vậy các fold đã lưu không thỏa quy tắc chia từng loại đều tới sai số một bộ ba. Để đo ảnh hưởng riêng của tỷ lệ loại tại lúc chấm, cho dương mỗi loại trong từng fold trọng số để thu lại đúng tỷ lệ loại của toàn bộ dương HMDD tương ứng. Giữ tổng trọng số dương mỗi fold bằng số dương gốc, giữ nguyên mọi âm, checkpoint và ngưỡng validation. Kiểm cách tính trọng số đơn vị với bộ chấm gốc trên từng lượt.

| HMDD | Bộ âm | F1 gốc | F1 sau chuẩn hóa tỷ lệ loại |
|---|---|---:|---:|
| v2.0 | TDRC | 0,857644 | 0,857067 |
| v2.0 | R4 | 0,855705 | 0,855128 |
| v3.2 | TDRC | 0,813775 | 0,813796 |
| v3.2 | R4 | 0,813463 | 0,813483 |

Trị tuyệt đối của thay đổi AUC, AUPR và F1 đều dưới 0,0006. Điều này thu hẹp vai trò của việc trộn tỷ lệ loại khi **chấm** các checkpoint hiện có. Phép tính giữ nguyên nhãn fit và điểm của từng ID nên không đo tác động khi chia lại fold rồi huấn luyện từ đầu. Lệnh chạy là `python -B paper_repro/check_table4_positive_fold_mix.py`. [Số đếm và ba chỉ số v2.0](../paper_repro/evidence/table4-v20/positive-fold-type-mix.json) · [Số đếm và ba chỉ số v3.2](../paper_repro/evidence/table4-v32/positive-fold-type-mix.json)

## Bảng 4 v3.2 · Đổi dữ liệu huấn luyện làm đổi quyết định trên những ID nào?

**Chia lại cùng số dương để fit.** Hai phân hoạch 1234 và 42 đã được huấn luyện độc lập trước đây. Ghép cùng chỉ số fold để giữ nguyên seed mô hình, dùng epoch 30 ở cả hai phía và chỉ xét 2.309 bộ ba dương có mặt trong test của cả hai mô hình tương ứng. Mỗi fold thay 2.336–2.407 trong 8.458–8.459 ID dương dùng fit. Dương truy vấn đều nằm ngoài fit. Một loại khác trên cùng cặp vẫn có thể đi vào fit. Mười lượt âm TDRC của từng fold trùng ID giữa hai phân hoạch. Với âm, chỉ giữ các cặp vắng trong dương fit, âm fit, dương validation và âm validation của cả hai mô hình. Còn 12.693 lượt chấm âm qua năm fold, có lặp ID. Hai mô hình dùng cùng họ kiến trúc và cùng chính sách lấy âm theo mặt nạ R4. Chia lại fold làm thay đổi cả mẫu âm huấn luyện, ma trận GIP và trọng số lớp.

| Ngưỡng áp cho hai mô hình trong fold | Dương đi từ dưới lên trên ngưỡng | Dương đi từ trên xuống dưới | Âm đổi quyết định / 12.693 lượt |
|---|---:|---:|---:|
| Cùng dùng ngưỡng validation của phân hoạch 1234 | 64 | 68 | 1.177 |
| Cùng dùng ngưỡng validation của phân hoạch 42 | 65 | 66 | 1.132 |
| Mỗi mô hình dùng ngưỡng validation riêng | 84 | 65 | 1.239 |

Ở hai cách cố định ngưỡng, 131–132 trong 2.309 dương đổi quyết định, khoảng 5,7%. Số dương nhận đúng chỉ thay đổi ròng từ −4 đến −1. Kiểm này chỉ đo độ nhạy của dự đoán trên phần giao của hai tập test. [Điểm cắt, số chuyển theo fold và mã băm checkpoint](../paper_repro/evidence/table4-v32/same-fold-partition-decisions.json)

**Thêm dương khi đã khóa các ID âm huấn luyện.** Dùng lại hai mô hình B và C của đối chứng fit mở rộng trên phân hoạch 42. C học thêm 940 bộ ba dương validation trong mỗi fold. Hai nhánh dùng cùng danh sách âm theo cùng thứ tự, cùng seed, epoch và ngưỡng từ mô hình A. Đã dựng lại mã của cả mười mô hình từ cùng mã phát hành và đối chiếu SHA-256. Ba tệp mã sinh ra có nhúng số đếm lớp của tập fit, nên hash của chúng khác giữa B và C. Việc thêm dương còn làm đổi đồ thị và trọng số lớp. B dùng thông tin về ID validation để cố định danh sách âm chung.

| ID test | Bỏ sót ở B, nhận đúng ở C | Nhận đúng ở B, bỏ sót ở C | Tổng dương |
|---|---:|---:|---:|
| Cặp vắng trong 940 dương thêm vào | 382 | 183 | 11.121 |
| Cặp có trong phần thêm, đã từng dương ở fit B | 0 | 1 | 325 |
| Cặp có trong phần thêm, mới trở thành dương ở fit C | 4 | 2 | 302 |
| **Tổng** | **386** | **186** | **11.748** |

565 trong 572 dương đổi quyết định thuộc các cặp vắng trong phần thêm. Nhóm này cũng chiếm 11.121 trong 11.748 dương test. Trên bộ âm TDRC, có thêm 5.803 lượt dương giả và sửa được 2.521 lượt dương giả. Trên R4, các số tương ứng là 5.776 và 2.600. Mỗi bộ âm có 117.480 lượt chấm. Đếm dương test một lần mỗi ID và ghép lại theo đúng mười lượt âm ở từng fold khôi phục F1 trung bình đã lưu trong dung sai 10⁻¹².

| Bộ âm | F1 mô hình B | F1 mô hình C | Cận F1 nếu biết nhãn để chọn quyết định tốt hơn của B hoặc C cho từng ID |
|---|---:|---:|---:|
| TDRC | 0,81371 | 0,81267 | 0,84087 |
| R4 | 0,81358 | 0,81287 | 0,84102 |

Cận cuối giữ hai quyết định nhị phân tại ngưỡng đã khóa. Với dương, chỉ cần một trong hai mô hình nhận đúng. Với âm, chỉ tính dương giả nếu cả hai cùng gọi dương. Lấy F1 trong từng lượt rồi trung bình theo lượt và fold. Cả hai cận còn cách 0,8674 hơn 0,026. Kết quả xác nhận phân hoạch và thành phần fit ảnh hưởng từng dự đoán, đồng thời giới hạn phần khoảng cách có thể khép bằng cách chọn giữa đúng hai quyết định B/C. Cận chưa bao phủ checkpoint, ngưỡng hoặc phân hoạch khác. [Số đếm từng lượt và cận F1](../paper_repro/evidence/table4-v32/split42-refit-decision-transitions.json)

Chạy `python -B paper_repro/check_v32_same_fold_decisions.py` và `python -B paper_repro/check_v32_refit_decisions.py` để chấm lại từ kho điểm.

## Bảng 4 v3.2 · Các bộ ba mà hai mô hình cùng bỏ sót

Trên phân hoạch 42, hai mô hình B và C ở đối chứng trên cùng bỏ sót 1.506 trong 11.748 bộ ba dương. Giữ ngưỡng validation đã khóa theo fold, kiểm riêng xác suất tồn tại cặp và cả năm điểm bộ ba ở từng mô hình. Mỗi điểm bộ ba là tích xác suất tồn tại với xác suất loại tương ứng. Trong bảng, “đạt” nghĩa là lớn hơn hoặc bằng ngưỡng. Ba cột cuối phân hoạch các trường hợp bỏ sót, mỗi ID được đếm một lần.

| Loại truy vấn | Tổng dương | B và C cùng bỏ sót | Cả hai điểm tồn tại dưới ngưỡng | Có điểm tồn tại đạt, cả năm tích đều dưới ngưỡng ở cả B và C | Ít nhất một loại khác đạt |
|---|---:|---:|---:|---:|---:|
| genetics | 1.155 | 175 | 3 | 51 | 121 |
| epigenetics | 403 | 79 | 0 | 12 | 67 |
| circulation | 2.293 | 465 | 16 | 308 | 141 |
| target | 3.997 | 442 | 3 | 255 | 184 |
| tissue | 3.900 | 345 | 8 | 333 | 4 |
| **Tổng** | **11.748** | **1.506** | **30** | **959** | **517** |

Trong 517 bộ ba có loại khác đạt ngưỡng, xét hợp các loại được B hoặc C gọi dương trên cùng cặp. Có 17 trường hợp chỉ gọi loại khác đã được HMDD ghi nhận, 467 trường hợp chỉ gọi loại khác chưa ghi nhận và 33 trường hợp có cả hai. Sự khác nhau theo loại khá rõ: 333/345 trường hợp tissue thuộc nhóm có điểm tồn tại đạt nhưng mọi tích đều thấp, còn 67/79 trường hợp epigenetics có loại khác đạt. Các số đếm mô tả vị trí lỗi ở đầu ra khi áp ngưỡng, chưa xác định nguyên nhân trong quá trình huấn luyện.

**Giá phải trả khi hạ ngưỡng.** Trong từng fold và mô hình, tìm ngưỡng cao nhất nhận lại ít nhất một nửa số dương bị cả hai bỏ sót. Cách này thu lại 754 ID ở cả hai mô hình. Mỗi lượt chấm giữ tỷ lệ 1:1 ban đầu. Số FP tăng thêm trong bảng là trung bình mười lượt trong từng fold rồi cộng năm fold. F1 là trung bình đều theo lượt rồi theo fold. Cột cuối là số dương trong 1.506 ID có thể thu lại nhiều nhất khi hạ ngưỡng riêng từng lượt nhưng giữ F1 của lượt ít nhất bằng F1 tại ngưỡng cũ, cùng quy tắc cộng số đếm. Phép dò dùng nhãn test.

| Mô hình và bộ âm | F1 gốc | FP tăng khi thu lại 754 dương | F1 khi đó | Dương thu lại khi giữ được F1 gốc từng lượt |
|---|---:|---:|---:|---:|
| B, TDRC | 0,81371 | 2.388,3 | 0,79210 | 321,6 |
| C, TDRC | 0,81267 | 2.052,4 | 0,79238 | 329,5 |
| B, R4 | 0,81358 | 2.412,8 | 0,79131 | 316,8 |
| C, R4 | 0,81287 | 2.076,1 | 0,79190 | 292,4 |

**Cận từ thứ hạng.** Lấy hai điểm tích B và C làm hai tọa độ của mỗi bộ ba. Trong từng lượt test, cho phép chọn bằng nhãn thật mọi quy tắc quyết định riêng theo loại thỏa điều kiện đơn điệu: một bộ ba đã được gọi dương thì bộ ba cùng loại có cả hai điểm lớn hơn hoặc bằng cũng phải được gọi dương. Cực đại F1 trung bình là **0,83536 trên TDRC** và **0,83567 trên R4**, so với 0,8674 trong bài. Hai thuật toán độc lập kiểm cận ở cả 100 lượt. Phép chọn B/C cho từng ID theo nhãn thật ở mục trước có thể vi phạm thứ tự này, nên có thể đạt F1 cao hơn. Kết luận chỉ áp dụng cho hai điểm đã khóa và hai bộ âm đã chấm.

Đã kiểm danh tính checkpoint, độ phủ ngoài fold, số dương bỏ sót và quy tắc đồng điểm. Lệnh chạy là `python -B paper_repro/check_v32_refit_missed_positives.py`. [Kết quả từng fold và lượt âm](../paper_repro/evidence/table4-v32/split42-refit-common-misses.json)

## Bảng 4 v3.2 · Học đủ nhãn có nhận lại những ID mà B và C cùng bỏ sót?

Khôi phục 1.506 ID dương bị cả B và C bỏ sót trên phân hoạch 42. Ghép theo đủ ba thành phần với điểm ngoài fold trên phân hoạch 1234 của cùng dữ liệu. Trên phân hoạch 1234 đã có năm cặp mô hình huấn luyện ở cùng seed, chấm tại epoch 30. Một nhánh đưa một nhãn của mỗi cặp vào loss loại, nhánh kia đưa đủ các nhãn dương fit của cặp vào loss. Hai nhánh có cùng phân hoạch, nhãn scalar dùng dựng đồ thị ban đầu, bốn view đầu vào, danh sách âm huấn luyện, số đếm tính trọng số lớp và vector trọng số lớp. Đã kiểm mặt nạ đủ nhãn theo ID và khôi phục F1 trên cả hai bộ âm từ checkpoint. Nhóm 1.506 ID được chọn hồi cứu theo kết quả của phân hoạch 42. Trong từng so sánh trên phân hoạch 1234, cả hai mô hình đều gặp đúng các ID test như nhau và bộ ba truy vấn nằm ngoài fit.

| Loại truy vấn | ID đã chọn | Nhận đúng khi học một nhãn | Nhận đúng khi học đủ nhãn | Hiệu số nhận đúng trong nhóm | Hiệu số trên các ID còn lại cùng loại |
|---|---:|---:|---:|---:|---:|
| genetics | 175 | 51 | 61 | +10 | +11 |
| epigenetics | 79 | 18 | 28 | +10 | +11 |
| circulation | 465 | 82 | 109 | +27 | +35 |
| target | 442 | 95 | 53 | −42 | −113 |
| tissue | 345 | 81 | 30 | −51 | −196 |

Trong bảng, hai mô hình dùng chung ngưỡng validation của nhánh một nhãn trong từng fold. Riêng tissue có 3 ID từ bỏ sót sang đúng và 54 từ đúng sang bỏ sót. Với epigenetics các số là 10 và 0. Chiều thay đổi ở cả hai loại cũng xuất hiện trên các ID ngoài nhóm 1.506. Khi mỗi mô hình tự đặt ngưỡng trên validation, số nhận đúng trong nhóm chuyển từ 18 lên 31 cho epigenetics và từ 81 xuống 36 cho tissue.

**Đối chiếu không dùng ngưỡng.** Với từng ID trong nhóm, so điểm loại dương với từng loại chưa ghi nhận trên cùng cặp, hòa tính nửa điểm. Mỗi phép so có trọng số bằng nhau. Trên 302 phép so epigenetics, tín chỉ thắng tăng từ 0 lên 40, tức từ 0% lên 13,25%. Trên 1.367 phép so tissue, tỷ lệ thắng giảm từ 96,85% xuống 76,96%. Một loại có thể đứng đầu trên cặp trong khi điểm tích của nó vẫn dưới ngưỡng gọi dương toàn fold.

**Điều gì thay đổi trong loss?** Trọng số áp cho một nhãn của mỗi loại giống nhau giữa hai nhánh. Tỷ phần của một loại trong tổng trọng số của loss bằng số nhãn fit của loại đó nhân trọng số lớp rồi chia tổng trên năm loại. Trung bình năm fold, số nhãn epigenetics đưa vào loss tăng từ 138,8 lên 297,2, tương ứng tỷ phần từ 13,33% lên 19,86%. Với tissue, cả hai nhánh đều có trung bình 2.794,8 nhãn, nhưng tỷ phần giảm từ 28,89% xuống 20,11% do có thêm nhãn ở các loại khác. Đây là hệ quả tính được từ hàm loss; tỷ phần chưa đo độ lớn gradient và thí nghiệm chưa tách riêng ảnh hưởng của mẫu số khỏi ảnh hưởng của các nhãn thêm vào.

**Kết quả toàn bộ 11.748 dương.** Khi dùng ngưỡng validation riêng, F1 trung bình của nhánh học một nhãn và đủ nhãn lần lượt là 0,81295 và 0,80483 trên TDRC, 0,81230 và 0,80406 trên R4. Học đủ nhãn giúp một số loại nhưng làm khoảng cách F1 tới 0,8674 lớn hơn trong đối chứng này. Phép ghép cùng ID cho biết kết quả của hai cách huấn luyện trên phân hoạch 1234. Nó chưa xác lập nguyên nhân riêng cho các lỗi của B/C trên phân hoạch 42 hoặc cách tác giả tạo hàng số công bố.

Chạy `python -B paper_repro/check_v32_refit_miss_supervision.py` để đối chiếu từ điểm đã lưu. [Chuyển quyết định, số nhãn fit, thứ hạng và điểm từng fold](../paper_repro/evidence/table4-v32/refit-misses-label-supervision.json)

## Bảng 4 v3.2 · Học đủ nhãn khi giữ nguyên tổng trọng số của từng loại

Ở phép trước, khi giữ nguyên trọng số trên mỗi nhãn và thêm nhãn từ các cặp đa loại, tỷ phần lớp trong loss cũng thay đổi. Để tách hai bước, huấn luyện thêm một nhánh trên cả năm fold phân hoạch 1234. Gọi s và n là số nhãn của cùng một loại ở tập fit sau khi gộp về một nhãn và khi giữ đủ nhãn, w là trọng số mỗi nhãn của nhánh một nhãn (tính theo phương trình 34 từ số đếm đủ). Trong nhánh mới, mỗi nhãn thuộc loại đó nhận trọng số w × s/n. Tổng trọng số từng loại vẫn là w × s, kể cả trước khi chuẩn hóa. Mọi đại lượng trong công thức lấy từ fit. Riêng tissue, mọi nhãn của loại này đã được giữ trong nhánh một nhãn, nên bước phân bổ lại không chuyển trọng số tissue sang ID mới.

So sánh ba nhánh tại epoch 30, cùng seed mô hình theo fold, cùng dương và âm fit, đồ thị ban đầu, bốn view, lịch cập nhật HGT/KNN và ID test. Nhánh mới và nhánh học đủ nhãn thông thường dùng cùng mã mô hình và mặt nạ nhãn. Đối chiếu tổng trọng số bằng số thực 64 bit cho từng lớp sau khi chuyển trọng số huấn luyện sang float32, dung sai tương đối 10⁻⁷. F1 toàn tập dùng ngưỡng riêng chọn trên validation của từng mô hình. Đếm số dương nhận đúng trong nhóm B/C bỏ sót dùng chung ngưỡng của nhánh một nhãn.

| Nhãn học và cách phân bổ trọng số | AUC TDRC | AUPR TDRC | F1 TDRC | AUC R4 | AUPR R4 | F1 R4 |
|---|---:|---:|---:|---:|---:|---:|
| Một nhãn mỗi cặp | 0,89043 | 0,88828 | 0,81295 | 0,89050 | 0,88974 | 0,81230 |
| Đủ nhãn, giữ tổng trọng số của từng loại như hàng đầu | 0,89242 | 0,88992 | 0,81583 | 0,89251 | 0,89168 | 0,81517 |
| Đủ nhãn, giữ trọng số ban đầu trên mỗi nhãn | 0,87751 | 0,86252 | 0,80483 | 0,87738 | 0,86400 | 0,80406 |

Từ hàng đầu sang hàng giữa, 25,35–25,68% tổng trọng số của loss loại chuyển tới những nhãn fit trước đó bị bỏ khi gộp cặp. F1 TDRC thay đổi theo fold lần lượt +0,01247, +0,00178, −0,00172, +0,00087 và +0,00099, trung bình +0,00288. Từ hàng giữa sang hàng cuối, cùng tập nhãn fit nhưng đổi trọng số, F1 TDRC giảm ở cả năm fold, trung bình −0,01100. Khi áp cùng ngưỡng validation của nhánh một nhãn cho cả ba nhánh, F1 TDRC lần lượt là 0,81295, 0,81432 và 0,80203.

| Loại trong nhóm B/C đã bỏ sót | Số ID | Một nhãn | Đủ nhãn, giữ tổng theo loại | Đủ nhãn, giữ trọng số trên mỗi nhãn |
|---|---:|---:|---:|---:|
| genetics | 175 | 51 | 38 | 61 |
| epigenetics | 79 | 18 | 17 | 28 |
| circulation | 465 | 82 | 76 | 109 |
| target | 442 | 95 | 104 | 53 |
| tissue | 345 | 81 | 115 | 30 |

**Diễn giải theo loại.** Khi giữ tỷ phần từng lớp, số tissue nhận đúng tăng 34 dù nhãn tissue dùng fit vẫn như cũ. Trong cùng bước đó, trên toàn test với cùng ngưỡng, số tissue dương nhận đúng tăng từ 3.459 lên 3.549 và số lượt âm tissue bị gọi dương trên TDRC tăng từ 8.595 lên 10.052 (gộp năm fold, mười lượt âm mỗi fold). Khi giữ đủ nhãn và đổi trọng số, số tissue nhận đúng trong nhóm đã chọn giảm 85, còn epigenetics tăng 11. Trên 302 phép so epigenetics với loại chưa ghi nhận của chính cặp, tín chỉ thắng lần lượt là 0, 0 và 40 qua ba nhánh. Trên 1.367 phép so tissue, số tương ứng là 1.324, 1.367 và 1.052, hòa tính nửa điểm.

**Kết luận.** Dọc theo hai bước đối chứng đã thực hiện, phần giảm F1 xuất hiện ở bước đổi tỷ phần lớp sau khi giữ đủ nhãn. Kết quả làm rõ giới hạn của nhận xét “học đủ nhãn làm giảm F1” ở mục trước. Các hiệu ứng riêng được đo theo thứ tự can thiệp này, trên một phân hoạch và ở epoch 30. Nhánh giữ tổng trọng số từng loại là đối chứng cơ chế do nhóm tái lập đặt ra. F1 của nhánh này vẫn thấp hơn số Bảng 4 v3.2 khoảng 0,052 ở cả hai bộ âm.

Đặt OPENBLAS_NUM_THREADS, MKL_NUM_THREADS và OMP_NUM_THREADS bằng 1, chạy `python -B paper_repro/check_v32_preserved_class_mass.py --fold N` riêng cho N từ 0 đến 4. Bỏ đối số để chấm từ các tệp điểm đã lưu. [Số liệu từng fold, mã băm và kết quả trên hai bộ âm](../paper_repro/evidence/table4-v32/preserved-class-mass-cv.json)

## Bảng 4 v3.2 · Đổi số nhãn học ở cả hai cách phân bổ tổng trọng số

Ba cấu hình ở mục trước chỉ đo được tác động của thêm nhãn khi tổng trọng số theo loại giống nhánh một nhãn. Để kiểm tra theo chiều còn lại, huấn luyện một cấu hình thứ tư. Với mỗi loại, giữ một nhãn mỗi cặp và nhân trọng số w của mỗi nhãn đó với n/s, trong đó n là số nhãn fit của loại trước khi gộp, s là số nhãn còn lại. Cả năm fold đều có s > 0 ở đủ năm loại. Khi đó s × (w × n/s) bằng tổng trọng số n × w của nhánh đủ nhãn thông thường. Kết hợp với phép trước tạo thành bốn ô, cho phép so thêm nhãn ở hai cách phân bổ và so đổi tỷ phần khi giữ nguyên tập nhãn.

Mốc chính là epoch 30. Mỗi mô hình dùng ngưỡng riêng chọn từ validation, với phép kiểm phụ dùng chung ngưỡng của nhánh một nhãn ban đầu. Mốc epoch 10 dùng để kiểm độ nhạy theo thời điểm huấn luyện. Chỉ số tương tác là chênh giữa hai tác động của thêm nhãn, lấy tác động ở tỷ phần đủ nhãn trừ tác động ở tỷ phần một nhãn. Phép tính ghép trong cùng fold và cùng lượt âm trước khi diễn giải trung bình. Năm fold thuộc một phân hoạch 1234 của HMDD v3.2.

| Nhãn trong loss | Tổng trọng số từng loại lấy theo | AUC TDRC | AUPR TDRC | F1 TDRC | AUC R4 | AUPR R4 | F1 R4 |
|---|---|---:|---:|---:|---:|---:|---:|
| Một nhãn | Một nhãn | 0,89043 | 0,88828 | 0,81295 | 0,89050 | 0,88974 | 0,81230 |
| Đủ nhãn | Một nhãn | 0,89242 | 0,88992 | 0,81583 | 0,89251 | 0,89168 | 0,81517 |
| Một nhãn | Đủ nhãn | 0,87126 | 0,87095 | 0,79823 | 0,87112 | 0,87229 | 0,79725 |
| Đủ nhãn | Đủ nhãn | 0,87751 | 0,86252 | 0,80483 | 0,87738 | 0,86400 | 0,80406 |

**F1.** Trên TDRC, thêm nhãn làm F1 trung bình tăng 0,00288 khi giữ tỷ phần một nhãn (4/5 fold tăng) và tăng 0,00660 khi giữ tỷ phần đủ nhãn (5/5 fold tăng). Trên R4, hai mức tăng là 0,00287 và 0,00681. Khi cùng dùng ngưỡng của nhánh một nhãn ban đầu, hai mức tăng trên TDRC vẫn dương, lần lượt 0,00137 và 0,00698. Khi chỉ đổi tỷ phần từ một nhãn sang đủ nhãn trên TDRC, F1 giảm 0,01472 ở nhánh học một nhãn và 0,01100 ở nhánh học đủ nhãn.

Tương tác F1 trung bình tại epoch 30 là +0,00372 trên TDRC và +0,00394 trên R4. Tương tác trên TDRC theo thứ tự fold 0–4 là −0,00833, +0,00321, +0,00837, +0,00725 và +0,00809. Trên R4 cũng chỉ fold 0 mang dấu âm. Tại epoch 10, thêm nhãn vẫn làm F1 trung bình tăng ở cả hai cách phân bổ, song tương tác khi đó chỉ là +0,00073 trên TDRC và +0,00088 trên R4. Dữ liệu cho thấy tác động trung bình phụ thuộc cả mốc huấn luyện và tỷ phần lớp, với độ lớn khác nhau giữa các fold.

**AUPR.** Khi giữ tỷ phần một nhãn, thêm nhãn làm AUPR tăng 0,00164 trên TDRC. Khi giữ tỷ phần đủ nhãn thì AUC tăng 0,00625 nhưng AUPR giảm 0,00843. Tách diện tích theo bốn khoảng recall rộng 0,25 từ thấp tới cao, thay đổi lần lượt −0,01178, −0,00139, +0,00098 và +0,00376. Trên R4, bốn phần tương ứng là −0,01162, −0,00143, +0,00106 và +0,00371. Phần hụt lớn nhất nằm ở đoạn recall 0–0,25. Tổng bốn diện tích khôi phục AUPR của mỗi nhánh trong từng fold với sai số dưới 10⁻¹².

**Quyết định.** Khép đối chứng số nhãn và tỷ phần lớp ở epoch 30 trên phân hoạch này. Thêm nhãn giúp F1 trung bình ở cả hai cách phân bổ đã kiểm. Tác động lên thứ hạng đầu danh sách phụ thuộc vào cách phân bổ. Cấu hình đạt F1 cao nhất trong bốn ô vẫn cách 0,8674 của Bảng 4 khoảng 0,052. Hai cấu hình điều chỉnh trọng số là đối chứng cơ chế của bản tái lập. Thiếu fold và mã chấm của tác giả, mức độ tái hiện vẫn là một phần.

Đặt OPENBLAS_NUM_THREADS, MKL_NUM_THREADS và OMP_NUM_THREADS bằng 1. Chạy `python -B paper_repro/check_v32_preserved_class_mass.py --factorial --fold N` cho N từ 0 đến 4 để dựng ô thứ tư, rồi bỏ `--fold N` để chấm cả bốn ô. Đã đối chiếu tổng trọng số từng loại, mã mô hình, seed, mặt nạ fit, ID âm, đồ thị ban đầu và điểm validation. Kết quả của ba ô cũ khớp kết quả đã lưu ở từng fold. [Số liệu bốn ô, tương tác từng fold và AUPR theo khoảng recall](../paper_repro/evidence/table4-v32/class-mass-factorial-cv.json)

## Bảng 4 · Áp hai hàm chấm công khai lên cùng điểm bộ ba

Hàm nhị phân của DHGCMDA trả ba phần tử đầu theo thứ tự AUC, AUPR, F1. Mã in kết quả theo fold cũng đặt tên ba vị trí theo thứ tự đó. TDRC trả AUPR, AUC, F1; vòng CV bộ ba gốc cộng 50 lượt và làm tròn ở cuối. Thí nghiệm đọc theo tên chỉ số trong từng nguồn. Giữ nguyên danh sách ID và điểm tích của hai đầu dự đoán, rồi chạy chính hai hàm chấm. Đây là phép thử trên điểm bộ ba của các lần tái lập. Tệp điểm hoặc mã nối các điểm với hàng DHGCMDA công bố vẫn chưa được xác minh. [Hàm nhị phân DHGCMDA](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/Calculate_Metrics.py) · [Mã in kết quả DHGCMDA](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/main_experiments_hetero1.py) · [Hàm chấm và vòng CV bộ ba TDRC](https://github.com/BioMedicalBigDataMiningLab/TDRC/blob/1de1a878f5d79d3676ecf66f3b2329c3c90e5796/experiments.py)

DHGCMDA tính AUC và AUPR từ đường cong thực nghiệm. TDRC lấy 999 ngưỡng theo chỉ số trong dãy giá trị điểm phân biệt đã sắp tăng, sau đó sắp các điểm đường cong và đặt lại các đầu mút. Cả hai đều dùng nhãn test để chọn ngưỡng F1 trong từng lượt. Giữ thêm kết quả F1 tại ngưỡng đã chọn từ validation để đo ảnh hưởng riêng của quyết định này. Kiểm độc lập số TP, FP từng ngưỡng bằng tìm kiếm nhị phân trên điểm dương và âm, kể cả ví dụ có điểm hòa. Dùng ánh xạ kênh của từng phiên bản và kiểm F1 validation, AUC và AUPR trở lại các giá trị đã lưu.

| Checkpoint và bộ âm | F1 ngưỡng validation | F1 hàm DHGCMDA | F1 hàm TDRC | F1 Bảng 4 |
|---|---:|---:|---:|---:|
| v2.0, mô hình phát hành, TDRC | 0,857644 | 0,865128 | 0,865128 | 0,9278 |
| v2.0, mô hình phát hành, R4 | 0,855705 | 0,863559 | 0,863559 | 0,9278 |
| v3.2, mốc phân hoạch 42, TDRC | 0,813775 | 0,817211 | 0,817056 | 0,8674 |
| v3.2, mốc phân hoạch 42, R4 | 0,813463 | 0,816708 | 0,816550 | 0,8674 |
| v3.2, đủ nhãn giữ tỷ phần một nhãn, epoch 30, TDRC | 0,815834 | 0,819715 | 0,819558 | 0,8674 |
| v3.2, cùng checkpoint epoch 30, R4 | 0,815172 | 0,819072 | 0,818888 | 0,8674 |

**Mức thay đổi tối đa.** Đã chấm hai hàm trên 100 lượt v2.0 và 500 lượt v3.2 (mốc phân hoạch 42 cùng bốn cấu hình epoch 30 của phân hoạch 1234). Mỗi trung bình ghép cố định phiên bản, cấu hình và bộ âm, gồm mười lượt mỗi fold × năm fold. Trên cả 12 trung bình, chênh tuyệt đối giữa hai hàm nhỏ hơn 0,000001 cho AUC, 0,000075 cho AUPR và 0,000184 cho F1. Riêng v2.0 có tối đa 672 điểm phân biệt mỗi lượt, nên lưới 999 ngưỡng phủ mọi mức điểm. Với AUPR, thay điểm đầu/cuối theo mã TDRC vẫn có thể đổi kết quả; chênh tuyệt đối lớn nhất trong một lượt v2.0 là 0,00074405. Ở v3.2, hai hàm có thể chênh tới 0,00049383 F1 trên một lượt.

**Đối chiếu số công bố.** Cho phép chọn ngưỡng trên test bằng cả hai hàm, F1 trung bình cao nhất trong các cấu hình và bộ âm đã chấm là 0,865128 ở v2.0 và 0,819715 ở v3.2. Hai khoảng cách tới ô F1 là 0,06267 và 0,04769. Đảo hai cột AUC và AUPR vẫn giữ nguyên ô F1. Có thể khép việc đổi qua lại giữa hai hàm nhị phân này trên các điểm tích đã kiểm. Kết quả chưa xác định cách sinh điểm, fold, mẫu âm hoặc mã chấm của lần công bố. Các lượt sử dụng lại ID và checkpoint nên 600 lượt chỉ là số lần đối chiếu ghép, không dùng làm số mẫu độc lập.

Chạy `python -B paper_repro/check_table4_public_scorers.py` với OPENBLAS_NUM_THREADS, MKL_NUM_THREADS và OMP_NUM_THREADS bằng 1. Hai tệp kết quả ghi điểm theo từng bộ chấm, từng lượt âm, mà chỉ dùng lại một mảng điểm đầu vào cho mỗi phép so. [Kết quả v2.0](../paper_repro/evidence/table4-v20/public-binary-scorers.json) · [Kết quả v3.2](../paper_repro/evidence/table4-v32/public-binary-scorers.json)

## Bảng 5–6 có thể xuất hiện khi chỉ lọc theo miRNA không?

Trang 18 của bản xuất bản mô tả xếp các cặp (miRNA, loại) theo điểm trong từng bệnh rồi lấy 15 cặp. Trang 19 có 15 miRNA khác nhau trong mỗi bảng và chỉ in ba cột miRNA, loại liên kết và PMID. Đã đối chiếu cả ba trường của 30 dòng, theo đúng thứ tự, với sổ đối chiếu. Trên trục 495 miRNA của ba tensor lưu ở `fcf3dbd`, Bảng 5 ánh xạ được 14/15 dòng (thiếu `hsa-mir-4521`), Bảng 6 ánh xạ được 15/15. [Bản xuất bản, trang 18–19](https://doi.org/10.1186/s12859-026-06436-w)

**Nếu giữ cả bốn loại khi chọn một miRNA.** Với từng bệnh, xét 1.980 ứng viên ban đầu và cho phép mỗi loại dùng một hàm điểm riêng tăng nghiêm ngặt theo điểm tồn tại và điểm loại. Trong cùng loại, ứng viên có cả hai tọa độ ít nhất bằng dòng đích và ít nhất một tọa độ lớn hơn bắt buộc đứng trước dòng đó. Đếm hợp các dòng đích và các ứng viên bắt buộc đứng trước, sau đó chỉ giữ các miRNA có tên trong bảng. Đây là mặt nạ thuận lợi nhất trong mọi cách lọc nguyên miRNA mà vẫn giữ đủ các dòng đích. Nếu hợp này còn hơn 15 bộ ba thì thêm miRNA nào khác cũng không thể khôi phục danh sách.

| Tensor | Số vị trí tối thiểu phải có nếu lọc nguyên miRNA, Bảng 5 / Bảng 6 | Số bộ ba tối thiểu phải loại nếu được lọc riêng từng loại, Bảng 5 / Bảng 6 | Số dòng đúng loại tốt nhất khi lấy loại có điểm thô cao nhất trên từng miRNA đã biết, Bảng 5 / Bảng 6 |
|---|---:|---:|---:|
| Tensor chính | 28 / 24 | 546 / 467 | 7/14 · 7/15 |
| Snapshot Phase BC | 30 / 24 | 599 / 477 | 6/14 · 8/15 |
| Snapshot Plan C | 29 / 29 | 610 / 504 | 6/14 · 8/15 |

Mỗi ô lấy trường hợp thuận lợi nhất cho riêng bảng đó trong đủ 24 hoán vị tên loại. Mọi cấu hình ở cột thứ hai đều vượt 15. Ở cột thứ ba, số phải loại bằng kích thước hợp trên toàn bộ 495 miRNA trừ 15. Đã dựng mặt nạ đạt từng cận và chấm lại top 15, cho các dòng đích hưởng ưu tiên khi hòa. Các cận này áp dụng cho những tên ánh xạ được. Chúng đo mức sàng lọc cần thiết trên tensor lưu, chưa cho biết tác giả đã loại những bộ ba nào.

**Nếu chỉ giữ một loại cho mỗi miRNA trước khi lập danh sách.** Cột cuối đã cho trước danh tính các miRNA. Nếu còn được dựng riêng bốn hàm tăng theo từng bệnh sau khi biết loại cần trúng, cả ba tensor đều cho phép khớp 14/14 và 15/15 loại đã ánh xạ với mọi hoán vị. Đã kiểm trực tiếp loại có điểm cao nhất trên các hàm dựng được. Điều này cho thấy riêng sự tồn tại của một phép biến đổi khớp bảng có giá trị nhận diện rất thấp. Muốn kiểm giả thuyết này như một quy tắc dự đoán, cần bằng chứng về cách chọn ứng viên và loại độc lập với chính 30 dòng đích.

**Thứ tự in.** Nếu coi thứ tự in là ràng buộc bổ sung, dù được loại tùy ý từng bộ ba, số dòng nhiều nhất có thể giữ đúng thứ tự đồng thời là 14/14 ở Bảng 5 và 14/15 ở Bảng 6 trên tensor chính. Hai snapshot lần lượt đạt tối đa 14/14 và 13/15 cho hai bảng. Đây là số dòng của một dãy con, tính riêng khỏi phép kiểm đủ thành viên ở trên. Bản xuất bản nói rõ cách chọn top 15 và không ghi điểm hay số hạng cho từng dòng, nên kết luận về lọc nguyên miRNA chỉ dựa trên thành viên.

Chạy `python -B paper_repro/check_case_list_feasibility.py`. Tệp kết quả ghi riêng theo tensor, hoán vị và bảng các cặp dòng đảo thứ tự, dãy con đạt cận, số ứng viên bắt buộc và phép chọn một loại. [Mã kiểm tra](../paper_repro/check_case_list_feasibility.py) · [Kết quả đầy đủ](../paper_repro/evidence/case-list-feasibility.json)

## Quy tắc lấy một loại và xuất top 15 trong mã lưu

Ở commit phát hành `06f9ba3`, `Calculate_Metrics.py` dòng 334 lấy argmax của bốn kênh loại khi chấm cặp dương. Dòng 497 của `main_experiments_hetero1.py` cũng lấy argmax để thống kê loại dự đoán trên các cặp đã ghi nhận. Cây nguồn có CSV riêng cho ca bệnh. Trong các tệp Python và README của commit này chưa tìm thấy lệnh dùng CSV đó để xuất top 15 theo bệnh. Trong fork, `case_study.py` xuất hiện ở `1cf27bd`, chọn một loại bằng argmax cho từng miRNA rồi lấy 15 miRNA có điểm loại cực đại cao nhất. Ở `d9efee5`, `rerank_case_study.py` giữ nguyên quyết định loại và thêm ba cách xếp miRNA. Cả bốn cách xét đủ 495 miRNA của mỗi bệnh. Xóa toàn bộ tên và loại công bố khỏi đối số dùng để đối chiếu vẫn cho đúng cùng ID, thứ tự, điểm và loại dự đoán ở cả 24 danh sách. Kiểm tra này xác nhận đường thực thi của fork trên tensor đã lưu. [Mã đánh giá gốc](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3/Calculate_Metrics.py#L334) · [Mã xếp hạng của fork](../rerank_case_study.py)

**Độ trùng với hai bảng.** Mỗi ô là số dòng đúng cả tên lẫn loại trong top 15, ghi theo thứ tự Bảng 5 / Bảng 6. Cột cuối ghi khoảng đạt được nếu chọn tùy ý giữa các miRNA bằng điểm ở ranh giới trên chính tensor float32 đã lưu. Ba quy tắc còn lại đều có đúng 14 điểm cao hơn và một điểm ở ranh giới cho từng bệnh, nên tập 15 tên của chúng đã xác định.

| Tensor | Điểm loại lớn nhất | Điểm tồn tại | Điểm lớn nhất sau softmax thêm lần nữa | Tổng bốn điểm loại, mọi cách xử lý hòa |
|---|---:|---:|---:|---:|
| Phase BC | 0 / 0 | 0 / 1 | 0 / 0 | 0 / 0–1 |
| Plan C | 0 / 0 | 0 / 0 | 0 / 0 | 0–2 / 0 |
| Tensor chính | 0 / 0 | 0 / 0 | 0 / 0 | 0–1 / 0 |

Dòng trùng của cách xếp theo điểm tồn tại là *hsa-mir-429*, loại epigenetics, hạng 9 ở danh sách Phase BC cho ung thư biểu mô tế bào gan. Tại `fcf3dbd` chỉ Plan C và tensor chính có tệp JSON lưu cả bốn cách xếp. Trong 16 danh sách lưu, chạy lại khớp toàn bộ tên, điểm, thứ tự và loại ở cả 12 danh sách của ba quy tắc có ranh giới duy nhất.

**Vì sao danh sách dùng tổng thay đổi.** Hai lượt đầu xuất loại qua softmax. Tensor chính xuất xác suất loại sau khi chia cho tổng bốn xác suất loại cộng một hằng số nhỏ. Trên sáu lát tensor theo bệnh, tổng lưu bằng float32 chỉ có 4–6 giá trị, nằm cách 1 dưới 0,0000003. Ở vị trí 15 có 26–71 miRNA bằng điểm. Với bốn danh sách dùng tổng đã lưu trong JSON, các lần chạy lại chỉ giữ chung lần lượt 2, 4, 7 và 8 tên trên 15, dù cả hai phiên bản đều xếp hợp lệ trên cùng điểm. Riêng Bảng 5 của tensor chính, JSON cũ trúng một tên kèm đúng loại, lượt chạy hiện tại trúng 0; cả hai nằm trong khoảng 0–1 do hòa. Vì vậy không thể dùng riêng lần trùng này làm bằng chứng rằng cộng xác suất khôi phục cách xếp công bố. Dữ liệu hiện có đủ để khép việc đổi qua lại bốn quy tắc này trên ba tensor của fork. Để phân biệt cách tác giả chọn ứng viên cần một nguồn điểm, danh sách ứng viên trước xếp hạng hoặc mã xuất bảng gắn với lượt công bố.

Chạy `python -B paper_repro/check_case_fork_exports.py`. [Mã kiểm tra](../paper_repro/check_case_fork_exports.py) · [Kết quả từng tensor, bệnh và quy tắc](../paper_repro/evidence/case-fork-exports.json)

## Bảng 5–6 · Còn bao nhiêu dòng có nguồn khác ngoài PMID đã dẫn?

Sau khi bỏ cả 25 PMID được dẫn khỏi ba danh mục HMDD/CUILab, 5/15 dòng Bảng 5 và 5/15 dòng Bảng 6 còn ít nhất một PMID khác cho đúng tên miRNA, bệnh và loại liên kết. Có 17 PMID khác nhau cho 10 dòng này. Với 13 dòng, các danh mục chỉ lặp lại PMID trong bài; 7 dòng còn lại thiếu bản ghi khớp cả ba trường. Đọc một bài bổ sung cho mỗi dòng cho thấy ý nghĩa cụ thể phụ thuộc vào loại phép đo. Chẳng hạn, với miR-148b có phép đo trong huyết tương; với let-7d, tệp target ghi nhận yếu tố phiên mã điều hòa cụm miRNA. Phép kiểm này bổ sung bằng chứng cho nội dung của từng dòng. Nguồn điểm và mặt nạ tạo ra thứ hạng vẫn chưa xác định. [Đối chiếu 10 dòng, nguồn gốc và giới hạn](../paper_repro/evidence/case-pmid-review.md#bằng-chứng-còn-lại-sau-khi-bỏ-cả-25-pmid-được-dẫn) · [Kết quả trên đủ 30 dòng](../paper_repro/evidence/case-other-pmids.json)

## Bảng 4 v3.2 · Test và tập huấn luyện có dùng những bộ ba từ cùng bài báo?

Dùng năm fold bộ ba seed 42, checkpoint đã chọn bằng validation và điểm tồn tại nhân điểm loại. Đối chiếu 11.748 bộ ba dương của tensor SPLD với năm tệp HMDD/CUILab không tiền tố tại `18d165e` theo tên miRNA, bệnh và loại. Mỗi bộ ba có ít nhất một PMID; toàn bộ có 8.792 PMID phân biệt. Loại một bộ ba dư trong tệp tissue do không có trên tensor chấm. Một bộ ba test được xếp vào nhóm “chung PMID” nếu ít nhất một trong các bài ghi nhận nó cũng ghi nhận một bộ ba dương khác ở tập fit của chính fold đó. Validation nằm ngoài tập fit. Mô hình nhận đầu vào từ các liên kết; PMID được nối sau khi dự đoán để thực hiện phép kiểm.

| Nhóm dương ngoài fold | Số bộ ba | Gọi đúng ở ngưỡng validation | Recall gộp |
|---|---:|---:|---:|
| Có ít nhất một PMID chung với fit | 7.662 | 6.413 | 0,83699 |
| Không có PMID chung với fit | 4.086 | 3.427 | 0,83872 |

Mỗi bộ ba dương test đóng góp một lần. Cả 7.662 dòng có bài chung đều nối được tới ít nhất một cặp miRNA–bệnh *khác* trong fit. Có 6.631 dòng mà mọi PMID của dòng đó đều có mặt trong fit. Nếu chỉ tính nguồn của nhãn scalar cuối cùng được giữ trên từng cặp fit, số dòng có PMID chung là 7.021. Chênh recall gộp (có chung trừ không chung) là −0,17 điểm phần trăm. Riêng loại circulation chênh −5,81 điểm phần trăm; loại target chênh +2,58. So trong các nhóm cùng fold, loại, trạng thái cặp đã gặp trong fit và số PMID (một hoặc nhiều), rồi lấy trung bình chênh theo số dòng của mỗi nhóm có đủ hai phía, cho −0,72 điểm phần trăm trên 11.731 dòng. Đây là so sánh quan sát trên checkpoint hiện có. Tập âm chưa ghi nhận không có PMID nguồn tương đương để tính precision và F1 cho hai nhóm theo cách này.

**Khả năng chia fold tách nguồn bài báo.** Nối mỗi bộ ba với tất cả PMID của nó rồi giữ nguyên từng thành phần liên thông khi chia fold. Trên danh mục đã dùng có 4.863 thành phần. Thành phần lớn nhất chứa 1.843 bộ ba và 1.290 PMID. Đã dựng được năm tập test có kích thước 2.350 / 2.350 / 2.350 / 2.349 / 2.349, giữ đủ năm loại và mọi bộ ba. Đọc lại qua tệp tổng `alldata.txt` cho số PMID riêng mỗi fold là 1.906 / 1.783 / 1.746 / 1.717 / 1.640. Kiểm cả mười cặp fold cho giao PMID bằng 0. Số lượng từng loại vẫn lệch, chẳng hạn fold đầu có 1.141 bộ ba tissue, trong khi bốn fold còn lại có 589–797.

Nếu giữ nguyên ID test ở từng fold cũ, muốn tách PMID khỏi fit trong khi giữ mọi trích dẫn của một bộ ba sẽ phải bỏ 3.756–3.878 bộ ba fit mỗi fold (44,4–45,9%). Chỉ chấm lại checkpoint cũ trên các fold mới không cho kết quả ngoài mẫu hợp lệ. Tệp phân hoạch mới là bằng chứng về tính khả thi của đối chứng theo bài báo. Chưa có lượt huấn luyện theo phân hoạch này hay hiện vật cho thấy tác giả đã dùng nó cho Bảng 4.

Chạy `python -B paper_repro/check_v32_publication_overlap.py` với OMP_NUM_THREADS, OPENBLAS_NUM_THREADS và MKL_NUM_THREADS bằng 1. Tệp NPZ chứa tọa độ (miRNA, bệnh, loại) từ 0, thứ tự tên loại và số fold test từ 0 đến 4. [Số đếm, nhóm so sánh và hash nguồn](../paper_repro/evidence/table4-v32/publication-overlap.json) · [Phân hoạch theo PMID](../paper_repro/evidence/table4-v32/publication-disjoint-outer-folds.npz) · [Mã kiểm](../paper_repro/check_v32_publication_overlap.py)

## Bảng 4 v2.0 · Nếu ứng viên âm đã được HMDD v3.2 ghi nhận

Giữ nguyên năm fold v2.0, điểm tồn tại nhân điểm loại và ngưỡng validation của từng checkpoint. Dùng các tệp theo loại có tiền tố trong HMDD v3.2 tại `18d165e` để đối chiếu theo tên miRNA, tên bệnh chuẩn hóa và loại bằng chứng. Trên 756.661 bộ ba chưa ghi nhận của tensor v2.0, có 4.306 bộ ba khớp theo cách đọc lịch sử của hai mã cuối (3 là genetics, 4 là target). Trong đó 4.304 bộ ba cũng vắng trong các tệp theo loại CUILab cũ đã kiểm. Chênh giữa danh mục có thể đến từ thời điểm thu thập, phạm vi dữ liệu hoặc cách phân loại. Phép nối này chưa xác định thời điểm phát hiện sinh học.

Ở phép chính, bỏ qua các khớp tiềm năng tại ba tên bệnh có hai ID trong v2.0, giữ ứng viên tương ứng trong quần thể âm. Đó là glioblastoma (145, 146), osteosarcoma (302, 303) và stomach neoplasms (364, 365). Nếu cho phép một tên khớp cả hai ID thì có 4.831 bộ ba khớp. Nếu đọc kênh theo tên release và chỉ nhận ID bệnh duy nhất thì có 4.595 bộ ba khớp.

| Xử lý bộ ba khớp theo cách đọc lịch sử | F1 · bộ âm TDRC | F1 · bộ âm R4 |
|---|---:|---:|
| Giữ nhãn gốc v2.0 | 0,857644 | 0,855705 |
| Loại khỏi lượt test đã lưu | 0,858655 | 0,857356 |
| Đổi nhãn sang dương trong cùng lượt test | 0,858547 | 0,857018 |

Mỗi cột là trung bình 10 lượt mỗi fold, năm fold. Trong 16.790 lần lấy âm ở mỗi cột, TDRC gặp 60 lượt khớp (11 bộ ba phân biệt) và R4 gặp 104 lượt (103 bộ ba phân biệt). Tương ứng 42 và 68 lượt có điểm vượt hoặc bằng ngưỡng validation. Loại khỏi lượt test làm thay đổi tỷ lệ dương/âm; đổi nhãn còn đưa những dòng được mô hình gọi âm vào số dương bị bỏ sót. Đã kiểm lại F1 của hai phép xử lý từ số đếm trên từng lượt trước khi lấy trung bình.

**Giữ tỷ lệ 1:1.** Để loại tác động của tỷ lệ lớp, tính kỳ vọng của chỉ số khi rút đều cùng số âm với số dương, không hoàn lại, từ toàn bộ quần thể âm còn đủ điều kiện của từng fold. Sau lọc đúng loại theo tên lịch sử, AUC tăng từ 0,924376 lên 0,925609, AUPR từ 0,916585 lên 0,918345 và F1 từ 0,855887 lên 0,856993. Đọc tên kênh theo release cho F1 0,857154. Ngay cả phép lọc rộng bỏ cả bốn kênh tại mọi cặp có trong tệp v3.2 alldata, kể cả các ánh xạ bệnh mơ hồ, chỉ nâng F1 kỳ vọng lên 0,862645. Phép lọc rộng loại 26.884 ứng viên và có thể bỏ cả loại chưa được ghi nhận trên cặp đó.

**Kết luận.** Các khớp với HMDD v3.2 giải thích được một phần nhỏ của khoảng cách F1 trên các checkpoint và quần thể âm đã kiểm. Trong phép cân bằng đúng loại theo tên lịch sử, khoảng cách đến 0,9278 công bố còn 0,07081. Nhãn của các ứng viên thiếu bản ghi ở cả hai nguồn vẫn chưa biết. Kết quả đủ để khép giả thuyết riêng về tác động của các khớp truy được khi chấm test; tác động của việc thay âm lúc huấn luyện cần phép kiểm khác.

Chạy `python -B paper_repro/check_v20_catalog_negatives.py` với OPENBLAS_NUM_THREADS, MKL_NUM_THREADS và OMP_NUM_THREADS bằng 1. [Kết quả từng fold và tập âm](../paper_repro/evidence/table4-v20/release-triplet-cv/catalog-negative-sensitivity.json) · [Mã kiểm tra](../paper_repro/check_v20_catalog_negatives.py)

## Bảng 4 v2.0 · Liên kết đã ghi nhận trong mẫu âm huấn luyện

Đối chiếu ID của các cặp âm tại đầu vào loss với hash của năm lượt CV bộ ba dùng mô hình phát hành. Mỗi fold có 10 âm cho một cặp dương fit. Không cặp âm nào trong mẫu có nhãn loại ở tensor v2.0. Ba tệp nhị phân của release lại thống nhất về 5.430 cặp có liên kết, kể cả cặp thiếu nhãn loại. Đối chiếu thêm theo tên với tệp `v3_alldata.txt` trong lịch sử Git tại `18d165e`. Việc tra tên ở đây chỉ cần liên kết có tồn tại, nên không phụ thuộc vào cách đọc hai mã loại 3–4.

| Trạng thái cặp trong mẫu âm fit | Lượt qua năm fold | Cặp phân biệt | Tỷ trọng trong tổng hạng tử focal âm |
|---|---:|---:|---:|
| Có liên kết ngay trong v2.0 | 1.093 | 951 | 22,23% |
| Chỉ khớp v3.2 với tên bệnh duy nhất | 1.017 | 889 | 11,52% |
| Chỉ khớp v3.2 qua tên bệnh có hai ID | 126 | 111 | 1,03% |
| Thiếu bản ghi khớp ở cả hai nguồn | 53.264 | 46.344 | 65,22% |

Số lượt là số phần tử trong năm tensor âm fit (tổng 55.500); mỗi tensor được dùng lại qua nhiều epoch. Tỷ trọng loss được tính từ tổng hạng tử âm trước chuẩn hóa, chấm lại trên điểm tồn tại ở checkpoint do validation chọn cho từng fold (epoch 100, 100, 30, 30 và 50). Đã chạy hàm loss của release và kiểm bằng autograd: với mọi cặp trong mẫu âm, đạo hàm theo điểm tồn tại dương, đạo hàm trực tiếp theo cả bốn điểm loại bằng 0. Tỷ trọng này mô tả mức phạt tại điểm đã lưu; nó chưa đo thay đổi F1 khi học lại.

**Đối chứng trên fold 0.** Giữ nguyên 11.080 âm, kiến trúc, seed khởi tạo 1234, đồ thị đầu vào và số bước AdamW. Dùng epoch 100 mà validation đã chọn cho lượt gốc. Ba điều kiện gồm (1) giữ nguyên ID, (2) thay đúng 235 cặp đã ghi nhận ở v2.0 và (3) giữ 235 cặp đó, thay cùng số cặp rút đều trong số âm còn lại. Hai điều kiện thay mẫu dùng cùng danh sách 235 cặp mới, rút từ phần còn đủ điều kiện, ngoài mẫu cũ và chưa ghi nhận ở v2.0. Tệp v3.2 chỉ dùng cho thống kê hồi cứu ở trên. Lượt gốc đã tái tạo từng phần tử của ma trận điểm trên các cặp đánh giá đã lưu.

Ngưỡng chính của từng lượt được chọn bằng validation theo cùng quy tắc. Các bộ ba dương test, âm R4 và validation đều không chứa cặp nào trong hợp các ID thay đổi. Bộ âm TDRC có giao với các ID này, nên báo cáo thêm điểm TDRC sau khi bỏ cùng các cặp giao khỏi từng lượt của cả ba điều kiện. Mỗi ô là trung bình mười lượt lấy âm trên cùng fold.

| Âm dùng để fit trên fold 0 | AUC, bộ âm R4 | AUPR, bộ âm R4 | F1, bộ âm R4 | F1, bộ âm TDRC sau khi bỏ giao |
|---|---:|---:|---:|---:|
| Giữ nguyên ID | 0,92327 | 0,91042 | 0,86356 | 0,86694 |
| Thay 235 cặp có liên kết trong v2.0 | 0,92474 | 0,91287 | 0,86410 | 0,86672 |
| Thay 235 cặp ngẫu nhiên chưa có liên kết trong v2.0 | 0,92394 | 0,91053 | 0,86306 | 0,86619 |

So với lượt gốc, thay các cặp đã biết tăng F1 R4 0,00054 và giảm F1 TDRC sau khi bỏ giao 0,00022. So với đối chứng thay ngẫu nhiên cùng số lượng, F1 tăng lần lượt 0,00104 và 0,00054. AUC và AUPR của nhánh thay cặp đã biết đều cao hơn hai nhánh còn lại trên cả hai bộ âm. Nếu chấm cả ba ở đúng ngưỡng của lượt gốc, F1 R4 lần lượt là 0,86356 / 0,86455 / 0,86191. Có 9/3.360 lượt âm TDRC bị bỏ do giao với hợp 705 cặp thay đổi. Trong 235 cặp mới dùng chung, 4 cặp có khớp v3.2 khi tra hồi cứu.

**Quyết định sau pilot.** Căn cứ để gọi 1.093 lượt là âm mâu thuẫn đến từ chính dữ liệu nhị phân v2.0. Căn cứ đó vững hơn việc lấy ghi nhận v3.2 để sửa ngược dữ liệu fit. Lượt học lại cho thấy tác động lên F1 nhỏ ở fold 0 dù các cặp mâu thuẫn đóng góp gần một phần tư tổng hạng tử âm của fold. Giữ phát hiện này để giải thích giao thức và ưu tiên truy nguồn điểm, fold và cách chấm của lần công bố trước khi mở rộng huấn luyện. Một fold, một seed, một danh sách thay và epoch cố định chưa đủ ước lượng tác động trên năm fold.

Chạy `python -B paper_repro/check_v20_fit_pair_catalogs.py`. Với pilot, chạy `python -B paper_repro/check_v20_fit_pair_pilot.py ARM` lần lượt với ARM là `baseline`, `known`, `control`, rồi `compare`. [Số đếm và loss từng fold](../paper_repro/evidence/table4-v20/release-triplet-cv/fit-negative-catalogs.json) · [Đối chứng trên cùng ID test](../paper_repro/evidence/table4-v20/release-triplet-cv/fit-negative-pilot-comparison.json)

### Bảng 4 — đối chiếu số công bố và hiện vật của các phương pháp đối chứng (13/12/2026)

**Thứ tự cột v2.0.** Lấy chênh giữa hai hàng DHGCMDA và KBLTDARD, chia cho KBLTDARD, rồi làm tròn phần trăm đến hai chữ số. Theo thứ tự AUPR, AUC, F1, kết quả là 2,18%, 2,21%, 3,93%, khớp cả ba số trong lời văn. Đây là căn cứ để đọc cột khi so với bài. Thứ tự xuất điểm của chương trình dùng trong lần công bố vẫn cần kiểm riêng. [Bảng 4 và lời bình của tác giả](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

**Thứ hạng v3.2.** Trong bảy hàng, DHGCMDA đứng đầu AUPR (0,9271), đứng thứ hai AUC (0,9181, sau KBLTDARD 0,9263) và thứ hai F1 (0,8674, sau MRFGMDA 0,8694). Lời bình ghi DHGCMDA dẫn đầu cả AUPR lẫn F1. Khoảng cách F1 là 0,0020, lớn hơn sai số làm tròn khi in bốn chữ số thập phân. Đây là thứ hạng của điểm in trong bảng. Ý nghĩa thống kê của chênh lệch cần điểm ghép theo fold. [Bảng 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

**Nguồn của bốn hàng trùng tên.** So KBLTDARD, TDRC, SPLDHyperAWNTF và TFLP theo tên tập và tên chỉ số. Cả 24 trung bình của Bảng 2 trong Ma và cộng sự đều khớp phụ lục S4 của chính bài đó. Sang Bảng 4 DHGCMDA, có 0/24 ô bằng nhau ở độ chính xác công bố. Dù hoán đổi hai phiên bản và thử sáu thứ tự chỉ số chung, cả 12 cách ghép đều cho 0 ô trùng khi giữ nguyên tên phương pháp. Hai bài cũng mô tả tập v3.2 khác quy mô: Ma ghi 713 miRNA, 447 bệnh và 16.341 liên kết; DHGCMDA ghi 411, 271 và 11.748. Có thể loại trừ giả thuyết chép nguyên các số đã in rồi đảo cột. Các phép so này chưa định danh tập con, fold hay scorer đã tạo Bảng 4. [Ma và cộng sự, Bảng 2](https://doi.org/10.1371/journal.pcbi.1012287.t002) · [Phụ lục S4](https://pmc-oa-opendata.s3.amazonaws.com/PMC11257412.1/pcbi.1012287.s006.docx) · [DHGCMDA, Bảng 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab1)

**Năm tệp fold của MRFGMDA.** Ở commit `9736e5e`, thư mục `paper_fig/5cv` lấy một ma trận nhị phân 292 × 36 chứa 438 ô dương. Năm tệp `out/result_cv=*.csv` lưu ma trận huấn luyện sau khi bỏ lần lượt 6, 6, 6, 7 và 8 ô dương. Tổng cộng 33 ô phân biệt bị bỏ, 405 ô dương hiện diện trong cả năm ma trận. Mã chọn dương từ tam giác trên của ma trận chữ nhật, xóa cả tọa độ chuyển vị và chỉ ghi ma trận train. Ở thư mục riêng `data/HMDD3`, ba tệp train/valid/test có 21.311/6.088/3.044 dòng với nhãn upregulation, downregulation và dysregulation. Các hiện vật này làm rõ phép chia của phương pháp đối chứng. Để dùng chúng quy kết một fold của DHGCMDA vẫn thiếu liên kết giữa ID, loại bằng chứng và lần chấm Bảng 4. [Mã và ma trận năm fold](https://github.com/sdwuysp/MRFGMDA/tree/9736e5eaef4d08cfcd50c950dd55350394c1bad9/paper_fig/5cv) · [Các bộ ba và từ điển nhãn](https://github.com/sdwuysp/MRFGMDA/tree/9736e5eaef4d08cfcd50c950dd55350394c1bad9/data/HMDD3)

Chạy `python -B paper_repro/check_table4_benchmark_sources.py` để lấy các phiên bản nguồn đã đối chiếu và tạo lại số đếm. [Kết quả từng ô, thứ hạng và dấu vân tay nguồn](../paper_repro/evidence/table4-benchmark-sources.json)

### Bảng 4 — tỷ trọng loại trong mẫu âm có giải thích được thứ hạng của hai mô hình?

So R4 (bản tái lập độc lập của DHGCMDA) và TDRC đã fit trên cùng các bộ ba dương của từng fold. Giữ điểm, ID dương, ID âm, thứ tự trong từng loại và trọng số đều của năm fold × mười lượt. Trong mỗi lượt, tính AUC riêng khi tất cả âm thuộc một loại, vẫn dùng toàn bộ dương. AUC sau tái phân bổ bằng trung bình có trọng số của các AUC này. Hai mô hình luôn nhận cùng trọng số âm. Tính lại bằng trọng số quan sát khôi phục AUC đã lưu của cả hai mô hình ở cả mười fold. [Mục tiêu của Bảng 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

| Tập | AUC công bố, DHGCMDA / TDRC | AUC trên mẫu âm đã lưu, R4 / TDRC | AUC khi tỷ lệ các loại âm bằng tỷ lệ các loại dương test trong fold |
|---|---:|---:|---:|
| v2.0 | 0,9669 / 0,8973 | 0,92475 / 0,86184 | 0,92306 / 0,85881 |
| v3.2 | 0,9181 / 0,8962 | 0,88167 / 0,88813 | 0,88048 / 0,86883 |

**Thứ hạng.** Trên v3.2, cân bằng loại âm theo dương làm R4 chuyển từ thấp hơn TDRC 0,00646 sang cao hơn 0,01165. Hiệu công bố là +0,0219. Nếu yêu cầu một bộ tỷ trọng chung cho mọi lượt, để khớp đúng hiệu này cần ít nhất 80,56% âm thuộc hai loại target và tissue. Tỷ lệ quan sát là 39,40%. Cận lấy từ hiệu AUC lớn nhất ở mỗi phía của hai nhóm loại. Có nghiệm đạt đúng cận bằng cách dồn 80,56% vào target và phần còn lại vào circulation. Đây là nghiệm suy ngược từ hai số in, không cung cấp bằng chứng tác giả đã chọn âm như vậy.

**Hai trị số tuyệt đối.** Tối thiểu hóa sai số tuyệt đối lớn hơn trong hai AUC so với hai số in. Nếu cùng một bộ tỷ trọng cho cả 50 lượt, sai số tối thiểu là 0,02972 ở v2.0 và 0,02671 ở v3.2. Kể cả khi cho phép chọn hồi cứu một bộ tỷ trọng riêng cho từng lượt, sai số tối thiểu vẫn là **0,02126 và 0,02068**. Mỗi cực tiểu được kiểm từ hai phía bằng trọng số đạt được và một tổ hợp tuyến tính của hai AUC cho cùng cận dưới. Các cận lớn hơn bước làm tròn 0,0001 nhưng nằm trong dung sai thực nghiệm 0,1. Chúng chỉ áp dụng cho các điểm và ID đã lưu, với trọng số bằng nhau giữa các âm cùng loại trong mỗi lượt. ID mới hoặc cách chọn theo độ khó ngay trong một loại là giả thuyết khác.

Chạy `python -B paper_repro/check_table4_paired_negative_types.py`. [AUC theo loại, các nghiệm và cận kiểm độc lập](../paper_repro/evidence/table4-paired-negative-types.json)

### Bảng 4 — đổi ID âm trong từng loại trên cùng điểm R4 và TDRC

Giữ tất cả dương test, năm fold, điểm và ngưỡng validation của từng mô hình. Trong mỗi fold, lấy hợp ID âm của mười lượt đã lưu và khử trùng theo bộ ba. Mỗi fold còn 3.346–3.356 ứng viên ở v2.0 và 23.022–23.058 ở v3.2. Với từng lượt, mọi cách chọn đều lấy số âm bằng số dương, giữ đúng số âm của từng loại như lượt gốc, mỗi ID chỉ xuất hiện một lần trong lượt. Hai mô hình nhận đúng cùng ID. Các lượt có thể dùng lại ID. Số bên dưới là trung bình đều của năm fold và mười lượt.

**Hai cách chọn bằng thông tin fit.** Với ứng viên (miRNA, bệnh, loại), đếm số bệnh của miRNA và số miRNA của bệnh mang loại đó trong các bộ ba dương fit. Cộng một vào mỗi số đếm rồi nhân chúng. Trong từng loại, lấy các ID có tích thấp nhất hoặc cao nhất cho đủ số lượng, dùng seed cố định để phá hòa. Đây là hai tình huống biên để đo độ nhạy. Cột cuối dùng phép tìm hồi cứu riêng, đổi ID cùng loại để khớp hai AUC in trong bài.

| AUC, R4 / TDRC | ID gốc | Bậc thấp | Bậc cao | Chọn ID bằng điểm test |
|---|---:|---:|---:|---:|
| v2.0 | 0,92475 / 0,86184 | 0,96737 / 0,88643 | 0,74081 / 0,72723 | 0,96690 / 0,89729 |
| v3.2 | 0,88167 / 0,88813 | 0,97709 / 0,95604 | 0,57359 / 0,64851 | 0,91807 / 0,89623 |

Chọn bậc thấp ở v2.0 đưa AUC R4 đến cách số in khoảng 0,00047, trong khi AUC TDRC còn cách 0,01087. Cùng quy tắc trên v3.2 đưa cả hai AUC vượt mốc bài báo. Khi cho phép dùng điểm test để chọn ID, **cả hai AUC cùng làm tròn đúng Bảng 4 trong 10/10 lượt của mỗi phiên bản**, sau khi lấy trung bình năm fold từng lượt. Từng ví dụ thay 277–318 trong 1.679 ID âm ở v2.0 và 1.102–1.274 trong 11.748 ở v3.2, cộng theo fold. Đây là số thay trong nghiệm tìm được, chưa phải số tối thiểu. Đã tính lại AUC từ thứ hạng cho dương và âm bằng scikit-learn, đối chiếu cách đếm các cặp dương–âm, và lưu hash của các ID. Số AUC công bố riêng lẻ vì thế chưa định danh được mẫu âm. [Bảng 4 và trị số đích](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

**Các ô còn lại khi chấm đúng các ID vừa khớp AUC.** AUPR của R4 đạt 0,97338 ở v2.0 và 0,92863 ở v3.2 (đích 0,9738 và 0,9271). F1 tại ngưỡng validation đạt 0,89877 và 0,83378 (đích 0,9278 và 0,8674). Ngay cả khi cho chọn ngưỡng F1 riêng bằng nhãn test ở từng lượt và fold, trung bình các cực đại trên những bộ ID này cũng chỉ là 0,91475 và 0,83902. Hai số sau chỉ giới hạn các bộ ID vừa dựng.

**Cận áp dụng với mọi cách chọn ID âm ở v2.0.** Nếu giữ ngưỡng validation của R4 thì số dương nhận đúng trong năm fold cố định ở 276/336, 307/336, 278/336, 283/336 và 305/335. Cho số dương giả bằng 0 ở cả năm fold, F1 trung bình tối đa theo công thức 2TP/(số dương + TP) là **0,925980**, dưới cả mép làm tròn 0,92775 của ô công bố. Vì vậy chỉ thay ID âm, kể cả lấy ngoài các ứng viên đã lưu, vẫn thiếu để khớp F1 v2.0 với chính các dương, checkpoint, ngưỡng và phép trung bình này. Ở v3.2 cận tương ứng là 0,924802, cao hơn 0,8674 nên phép kiểm này để mở khả năng đạt đích. Đây là hai kết luận khác nhau theo phiên bản.

Chạy `python -B paper_repro/check_table4_negative_ids.py`. [Điểm của cả hai mô hình, số ID đổi, hash từng lượt và số dương nhận đúng từng fold](../paper_repro/evidence/table4-negative-ids.json)

### Bảng 4 — mọi ngưỡng cùng tối ưu trên validation và khả năng khớp F1 theo checkpoint

Kiểm bốn cấu hình, mỗi cấu hình có năm fold. Hai cấu hình R4 dùng phân hoạch 1234. Mô hình dùng mã phát hành với bộ chia bộ ba v2.0 dùng cùng các fold v2.0 của R4. Bản chuyển năm loại v3.2 dùng phân hoạch 42. Đối với từng checkpoint, duyệt các mức điểm validation phân biệt và xác định mức tối ưu bằng cách so chéo tử và mẫu F1 nguyên. Trong cả 20 trường hợp chỉ một cách gán dương/âm trên validation đạt cực đại, nhưng mọi ngưỡng nằm giữa hai mức điểm kế tiếp vẫn cho cùng cách gán. Với quy tắc điểm ≥ ngưỡng, khoảng này mở ở mép dưới và đóng ở mép trên. Khi xét tác động trên test, dùng một ngưỡng chung cho cả mười lượt của mỗi fold.

| Cấu hình | F1 trên ID gốc, ngưỡng đã lưu | F1 cao nhất trên cùng ID trong khoảng ngưỡng tối ưu | Cận trên F1 với mọi ID âm và mọi ngưỡng cùng tối ưu | F1 công bố |
|---|---:|---:|---:|---:|
| v2.0 R4 | 0,848235 | 0,849075 | **0,92773270** | 0,9278 |
| v2.0 mã phát hành, CV bộ ba | 0,855705 | 0,856083 | 0,95149121 | 0,9278 |
| v3.2 R4 | 0,806652 | 0,806792 | 0,92495744 | 0,8674 |
| v3.2 bản chuyển năm loại, CV bộ ba | 0,813463 | 0,813629 | 0,91165104 | 0,8674 |

Ở R4 v2.0, ngưỡng dễ nhận dương nhất còn tối ưu cho validation nhận đúng tối đa 280, 307, 278, 283 và 306 dương trong năm fold. Cho số dương giả bằng 0 rồi tính trung bình đều F1 năm fold bằng phân số. Kết quả thấp hơn mép làm tròn 0,927750 đúng khoảng 0,00001730. Vì vậy việc mở rộng từ ngưỡng đã lưu sang toàn khoảng không đổi kết luận cho R4 v2.0. Khoảng cách này chỉ phân biệt khả năng khớp đến bốn chữ số trên đúng checkpoint và dương đang xét, nhỏ hơn nhiều so với dung sai thực nghiệm.

**Kiểm tra khả năng đạt đích ở ba cấu hình còn lại.** Giữ đúng ngưỡng validation đã lưu. Trong từng fold, lấy hợp có khử trùng của mười danh sách âm, giữ số lượng âm của từng loại như lượt đầu và tỷ lệ dương–âm 1:1. Sau khi xem nhãn và điểm test, chọn số dương giả khả thi theo fold để F1 trung bình làm tròn đúng ô đích. Trong từng loại, lấy ID theo thứ tự tăng dần ở mỗi phía của ngưỡng. Chấm lại cả ba chỉ số trực tiếp trên đúng những ID đó. Mỗi hàng là một ví dụ riêng cho một cấu hình, gồm một lượt mỗi fold.

| Cấu hình | AUPR | AUC | F1 |
|---|---:|---:|---:|
| v2.0 mã phát hành | 0,965196 | 0,953684 | 0,927827 |
| v3.2 R4 | 0,901292 | 0,902957 | 0,867416 |
| v3.2 bản chuyển năm loại | 0,927399 | 0,906914 | 0,867396 |

Như vậy, ngay trên cùng fold v2.0, khả năng tạo F1 công bố bằng thay ID âm phụ thuộc vào checkpoint. Ở v3.2, bản chuyển năm loại có thể cho F1 khớp và AUPR gần, còn AUC của ví dụ đó thấp hơn 0,9181 khoảng 0,01119. Các ví dụ dùng nhãn test để chọn ID chỉ chứng minh tính khả thi cho ô F1. Câu hỏi tái hiện ba chỉ số vẫn đòi hỏi dùng cùng mô hình, cùng ID và quy tắc chấm cho cả hàng.

Chạy `python -B paper_repro/check_table4_validation_intervals.py`. [Khoảng ngưỡng, cận dưới dạng phân số và ID đã băm theo fold](../paper_repro/evidence/table4-validation-intervals.json)

### Bảng 4 — lấy mẫu theo mã TDRC, kiểm seed 10–19 và sự phụ thuộc giữa các fold

Bài DHGCMDA mô tả ghép mỗi tập bộ ba dương test với số lượng bằng nhau các bộ ba chưa ghi nhận được chọn ngẫu nhiên. TDRC cung cấp một cách triển khai cụ thể: tại mỗi fold, liệt kê các ô 0 của tensor toàn tập, đặt lại seed, xáo thứ tự rồi lấy số ID đầu tiên bằng số dương test. Vì cùng seed tạo cùng hoán vị, fold ngắn dùng phần đầu của danh sách ở fold dài. Với các checkpoint đã khóa, đã tái tạo đúng từng ID và thứ tự ở đủ 50 danh sách seed 0–9 của mỗi phiên bản. Phép này dùng bộ lấy mẫu của TDRC, điểm tích hai đầu của mô hình dùng mã phát hành v2.0 hoặc bản chuyển năm loại v3.2, PR-AUC hình thang và ngưỡng F1 chọn trên validation. [DHGCMDA, Evaluation settings](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/) · [TDRC, vòng CV và hàm xáo ID](https://github.com/BioMedicalBigDataMiningLab/TDRC/blob/1de1a878f5d79d3676ecf66f3b2329c3c90e5796/experiments.py#L94-L110)

Chốt dãy seed kế tiếp 10–19 trước khi chấm. Trong mỗi fold giữ nguyên dương, checkpoint và ngưỡng, dùng cùng ID âm cho cả ba chỉ số. Số báo cáo là trung bình đều các fold và các seed.

| Tập | AUPR / AUC / F1, seed 0–9 | AUPR / AUC / F1, seed 10–19 | Bảng 4 |
|---|---|---|---|
| v2.0 | 0,92188 / 0,92710 / 0,85764 | 0,92403 / 0,92968 / 0,86146 | 0,9738 / 0,9669 / 0,9278 |
| v3.2 | 0,88777 / 0,89042 / 0,81378 | 0,89004 / 0,89173 / 0,81495 | 0,9271 / 0,9181 / 0,8674 |

**Dao động do dùng chung ID.** Với checkpoint và dương cố định, mỗi ID âm có một đóng góp AUC ở mỗi fold, bằng tỷ lệ dương có điểm cao hơn nó, tính nửa điểm khi hòa. Gọi N là số ứng viên và Sᵢⱼ là hiệp phương sai hai dãy đóng góp trên cùng N ID (mẫu số N−1). Nếu dùng chung một hoán vị đều, hiệp phương sai AUC của hai fold có cỡ mẫu nᵢ, nⱼ bằng Sᵢⱼ × (1/max(nᵢ,nⱼ) − 1/N). Đã kiểm công thức bằng duyệt toàn bộ hoán vị trên ví dụ nhỏ có điểm hòa và cỡ fold khác nhau, rồi kiểm các phần tử đường chéo với kết quả lấy mẫu hữu hạn trước đó. Độ lệch chuẩn của **một lượt trung bình năm fold** là 0,006862 ở v2.0 và 0,003100 ở v3.2. Nếu rút riêng từng fold thì lần lượt là 0,003404 và 0,001441. Dùng chung hoán vị làm tăng độ lệch chuẩn 2,02 và 2,15 lần. Kỳ vọng AUC trên mọi hoán vị vẫn là 0,924376 và 0,891251.

**Quyết định.** Dãy seed kế tiếp giữ cả sáu ô trong dung sai tuyệt đối 0,1. F1 còn cách số in 0,06634 và 0,05245. Khép phép thử đổi seed của bộ lấy mẫu này trên hai bộ checkpoint hiện tại. Độ lệch chuẩn ở trên chỉ đo ngẫu nhiên lấy âm khi giữ nguyên checkpoint và dương, chưa bao gồm biến thiên do chọn fold hoặc huấn luyện. Ở v2.0 checkpoint đã có trước phép chấm, và bộ lấy âm fit từng tránh các ID test âm R4 đã biết; kết quả này không đánh giá lại bước fit. Nguồn DHGCMDA chưa xác nhận lượt công bố dùng lại seed giữa các fold như TDRC.

Chạy `python -B paper_repro/check_table4_shared_permutation.py`. [Kết quả từng seed, hash tensor và ma trận hiệp phương sai năm fold](../paper_repro/evidence/table4-shared-permutation.json)

### Bảng 4 — có thể đọc nhầm F1 nhị phân thành F1 phân loại của mã phát hành không?

Ở commit `06f9ba3`, dòng in F1 nhị phân lấy phần tử thứ ba của `binary_metrics`. Hàm phụ `get_multiclass_metrics` bỏ nhãn 0, lấy argmax các cột loại và tính hai F1: trung bình đều các loại (macro) và trung bình theo số nhãn thật của từng loại (weighted). Vòng CV có cộng các trường phụ nhưng lệnh trả kết quả cuối chỉ giữ ba nhóm binary, cv_type và top1. Để kiểm tra cả khả năng tác giả từng lấy trường phụ bằng một đường xuất khác, đã chạy trực tiếp hàm này trên các dương test của năm checkpoint CV bộ ba mỗi phiên bản. Mỗi bộ ba đóng góp một lần, nên một cặp có hai loại test xuất hiện hai lần với hai nhãn thật riêng. Việc thêm nguyên lượt âm đầu tiên với nhãn 0 giữ nguyên cả hai F1 trên đủ mười fold. [Mã tính chỉ số](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/Calculate_Metrics.py) · [Mã tổng hợp và in](https://github.com/CDMBlab/DHGCMDA/blob/06f9ba3eed92e334d9a2b8003fc06d83596e5614/main_experiments_hetero1.py)

| Mô hình dùng để kiểm | Macro / weighted của hàm phụ gốc | Macro / weighted khi giải mã đủ số loại | Cận macro / weighted khi mỗi fold được tự chọn cách gán mã | F1 Bảng 4 |
|---|---:|---:|---:|---:|
| Mã phát hành v2.0, CV bộ ba | 0,14821 / 0,11192 | 0,14821 / 0,11192 | 0,23408 / 0,31846 | 0,9278 |
| Bản chuyển năm loại v3.2, phân hoạch 42 | 0,06531 / 0,06383 | 0,12824 / 0,19287 | 0,13144 / 0,20762 | 0,8674 |

Ở v3.2, *tissue* thắng trên 11.164/11.748 bộ ba dương và *circulation* thắng trên 584 bộ còn lại. Hàm phụ bốn loại đưa kênh thắng thứ năm về mã 1 nên gọi *circulation* cho cả 11.748 dòng. Giữ mã thứ năm riêng nâng weighted-F1 lên 0,19287. Ở v2.0, kênh *epigenetics* thắng trên 1.329/1.679 bộ ba, trong khi chỉ có 199 nhãn thật thuộc loại này. Không có hòa điểm ở vị trí đầu trong cả hai phiên bản.

Cận được tính bằng duyệt mọi hàm gán từ mã kênh thắng sang loại dự đoán, kể cả gán nhiều kênh về cùng loại. Có 256 hàm trên v2.0 và 3.125 trên v3.2. Nếu buộc một hàm chung trên năm fold, weighted-F1 tối đa là 0,31458 và 0,20141. Cột cận trong bảng cho phép dùng nhãn test chọn hàm riêng theo fold, tối ưu riêng từng chỉ số. Đã đối chiếu nghiệm tốt nhất với hàm F1 của scikit-learn. Kết luận giới hạn ở việc giải mã **kênh thắng** trên các checkpoint này. Có thể loại cách giải thích chỉ đổi mã loại rồi đọc F1 phụ để thu được số in. Điểm F1 đánh giá một bộ ba dương so với bộ ba chưa ghi nhận vẫn là đại lượng khác, cần fold và quy tắc chấm gốc để xác nhận hàng công bố. [Bảng 4](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab4)

Chạy `python -B paper_repro/check_table4_auxiliary_f1.py`. [Ma trận nhầm lẫn, mã thắng và cận theo phiên bản](../paper_repro/evidence/table4-auxiliary-f1.json)

### V3.2 · Các kênh hiếm khi đứng đầu có phân biệt được loại bằng chứng trong cùng bệnh?

Giữ nguyên năm checkpoint của bản chuyển năm loại, phân hoạch 42. Xét đủ 6.625 cặp có đúng một loại bằng chứng trong tensor v3.2, mỗi cặp xuất hiện ở test đúng một lần. Với từng loại, so điểm của kênh trên hai cặp cùng bệnh trong cùng fold: một cặp mang loại đang xét và một cặp mang loại khác. AUC là tỷ lệ so sánh mà cặp thứ nhất có điểm cao hơn, tính nửa điểm khi hòa. Chỉ các nhóm có cả hai phía mới đóng góp. Đối chứng xếp hạng theo tần suất loại của miRNA trên nhãn scalar dùng để fit, cộng một vào số đếm mỗi loại. Cả hai cách xếp dùng đúng cùng ID. Đây là phép chẩn đoán đầu dự đoán loại, có tập đối chứng khác CV bộ ba của Bảng 4.

| Kênh | Cặp mang loại có đối chứng / tổng | Số bệnh đóng góp | AUC kênh, theo số phép so | AUC tần suất, theo số phép so | AUC kênh khi mỗi bệnh có trọng số bằng nhau |
|---|---:|---:|---:|---:|---:|
| circulation | 1.043 / 1.311 | 147 | 0,5431 | 0,5609 | 0,5007 |
| epigenetics | 138 / 140 | 50 | 0,5732 | 0,7712 | 0,5573 |
| target | 2.067 / 2.297 | 176 | 0,4965 | 0,5680 | 0,5292 |
| genetics | 447 / 484 | 112 | 0,4891 | 0,6603 | 0,5333 |
| tissue | 1.789 / 2.393 | 160 | 0,5095 | 0,5344 | 0,4865 |

Kênh epigenetics chưa từng đứng đầu trong 11.748 bộ ba dương, nhưng xếp cặp mang đúng loại cao hơn đối chứng trong 57,32% số phép so có tính nửa điểm cho hòa. Bỏ lần lượt từng bệnh khỏi cả năm fold cho AUC từ 0,5626 đến 0,5980. Với target và genetics, thứ tự so với mốc 0,5 đổi khi cho mỗi bệnh trọng số bằng nhau. Đối chứng tần suất cao hơn điểm kênh ở cả năm loại, kể cả khi bỏ từng bệnh một. Các khoảng bỏ một bệnh đo độ nhạy của phép tổng hợp trên những checkpoint đã lưu. Các phép so có dùng lại ID và bệnh.

Trong 6.625 cặp test, 4.199 cặp từng được lấy làm âm cho loss tồn tại của fold tương ứng, dù không cặp nào có nhãn loại dương trong fit hay trong tập dương validation của fold đó. Đã khôi phục mẫu âm và đối chiếu hash ở cả năm fold. Khi loại 4.199 cặp khỏi cả hai phía, epigenetics chỉ còn 53 dương có đối chứng và 199 phép so, AUC kênh 0,5477 so với tần suất 0,7714. Chênh giữa hai tập đo còn phụ thuộc vào thành phần bệnh và miRNA. Số liệu chưa tách tác động nhân quả của việc một cặp từng được dùng làm âm. Kết luận cho các checkpoint hiện tại là có thông tin thứ hạng trong ít nhất một kênh không từng thắng Top-1, song khả năng phân biệt loại trong cùng bệnh còn hạn chế so với đối chứng tần suất.

Chạy `python -B paper_repro/check_v32_singleton_channel_ranks.py`. [Số đếm từng fold, đối chứng cùng miRNA và độ nhạy khi bỏ từng bệnh](../paper_repro/evidence/table4-v32/singleton-channel-ranks.json)

### V3.2 · So hai miRNA có tần suất loại bằng nhau hoặc gần nhau trong cùng bệnh

Giữ nguyên 6.625 cặp đơn nhãn, các điểm và nhãn scalar fit của năm fold ở phép kiểm trước. Trong mỗi so sánh, hai miRNA thuộc cùng fold, cùng bệnh, một mang loại đang xét và một mang loại khác. Tần suất loại trên mỗi miRNA là (số cặp fit mang loại + 1) / (tổng số cặp fit có nhãn scalar + 5). Ghép chính xác bằng cách nhân chéo hai phân số nguyên. Kiểm độ nhạy ở chênh lệch tuyệt đối tối đa 1 hoặc 5 điểm phần trăm, gồm cả các trường hợp bằng nhau. Số trong mỗi ô là số phép so, một cặp test có thể góp nhiều lần. AUC được tính theo số phép so với nửa điểm cho trường hợp hòa.

| Loại | Khi tần suất bằng nhau, số lần kênh xếp đúng / tổng | Chênh ≤ 1 điểm %, AUC kênh / tần suất (số so sánh) | Chênh ≤ 5 điểm %, AUC kênh / tần suất (số so sánh) |
|---|---:|---:|---:|
| circulation | 47/93 | 0,4803 / 0,5332 (558) | 0,5238 / 0,5085 (2.587) |
| epigenetics | 5/18 | 0,5302 / 0,5705 (149) | 0,4947 / 0,6408 (657) |
| target | 88/212 | 0,4571 / 0,4878 (781) | 0,4897 / 0,5174 (3.941) |
| genetics | 35/74 | 0,4903 / 0,5184 (463) | 0,4751 / 0,5493 (1.968) |
| tissue | 83/167 | 0,4793 / 0,4933 (676) | 0,4832 / 0,5084 (3.270) |

**Epigenetics.** Trên toàn bộ 1.565 phép so, có 113 lần kênh sửa được thứ tự mà tần suất đã xếp sai, đồng thời có 419 lần kênh đảo sai thứ tự mà tần suất đã xếp đúng. Trong 18 lần tần suất hòa, kênh xếp đúng 5 lần và sai 13 lần. Ba số đếm này giải thích chính xác hiệu AUC kênh trừ tần suất: (113 − 419 + 5 − 18/2) / 1.565 ≈ −0,1981. Chỉ 14 bệnh có phép ghép bằng nhau. Nếu đòi cả tử số và mẫu số bằng nhau, chỉ còn 6 phép so, kênh thắng 4. Nếu loại khỏi hai phía các cặp từng làm âm cho loss tồn tại, còn 3 phép so bằng tần suất, kênh thắng 0. Mẫu ghép chính xác quá thưa để kết luận về một hiệu ứng ổn định.

**Diễn giải.** AUC epigenetics 0,5732 của lượt trước vẫn mô tả đúng toàn bộ các phép so trong cùng bệnh. Khi chỉ xét hai miRNA có tần suất fit gần nhau, kết quả chưa cho thấy kênh có lợi thế ổn định so với tần suất. Circulation có lợi thế nhỏ ở dải 5 điểm phần trăm nhưng đổi chiều ở dải 1 điểm. Các tập ghép khác nhau về thành phần và độ phủ. Đây là đối chiếu mô tả trên một phân hoạch và những điểm đã lưu, chưa xác định cơ chế học hay giao thức Bảng 4 của tác giả. Số đếm đối chiếu độc lập khôi phục đúng cả AUC kênh và AUC tần suất của lượt trước trong từng fold và từng loại.

Chạy `python -B paper_repro/check_v32_singleton_channel_ranks.py`. [Bảng thắng, hòa, thua và độ phủ của từng điều kiện ghép](../paper_repro/evidence/table4-v32/singleton-channel-ranks.json)

### Bảng 3 v3.2 · Hai hàng SPLD cần bao nhiêu dự đoán khác nhau?

Ouyang và cộng sự in 0,621637 / 0,462275 / 0,506836 cho SPLD trên MDAv3.2-3, CV năm fold. DHGCMDA in 0,6219 / 0,4624 / 0,5304 cho cùng tên phương pháp. Trên tensor phục hồi có 8.735 cặp và 11.748 nhãn, seed 0 của evaluator SPLD chia đúng 1.747 cặp mỗi fold. Nếu mỗi cặp nhận một dự đoán Top-1 và tính trung bình đều năm fold, hai khoảng làm tròn precision buộc số cặp trúng lần lượt là **5.430 và 5.432**. Đây là điều kiện khi dùng cùng tập cặp, chưa xác nhận hai bài dùng cùng ID. [Bảng 3 của Ouyang và cộng sự](https://academic.oup.com/view-large/400964239) · [Bảng 3 DHGCMDA](https://pmc.ncbi.nlm.nih.gov/articles/PMC13169815/#Tab3)

**Nếu cả hai lấy đầu ra thứ ba của mã SPLD.** Với cặp có k loại thật, đầu ra này cho 1/k điểm khi trúng và 0 khi sai, rồi lấy trung bình theo cặp. Gọi L là số cặp đổi từ trúng sang sai. Để giữ chênh lệch tổng số trúng bằng hai, phải có L+2 cặp đổi từ sai sang trúng. Mỗi cặp mới trúng tăng tối đa 1 điểm. Để giảm ít nhất ở nhóm mất điểm, ưu tiên mất các cặp có k lớn nhất. Cả 24 cặp có năm loại luôn trúng, kế đến chỉ có 179 cặp có bốn loại và 473 cặp có ba loại. Dùng hai mép làm tròn có lợi nhất vẫn cần L ít nhất 283, tức **ít nhất 568 cặp đổi trạng thái trúng/sai**. Đây là cận dưới, chưa xác định mức tối thiểu đạt được.

**Nếu cách gộp cột thứ ba thay đổi.** Giữ precision và micro-recall theo fold cho cả hai bảng. Cho bảng Ouyang dùng trung bình theo cặp của hit/k như mã phục hồi và bảng DHGCMDA dùng F1 điều hòa precision với micro-recall trong từng fold rồi mới lấy trung bình. Đã dựng dự đoán nguyên trên đúng các ID sao cho chỉ **hai cặp đơn nhãn** đổi từ sai sang trúng. Cả sáu số sau đó làm tròn đúng cả hai hàng. Lượt đầu có 1.074, 1.100, 1.093, 1.072 và 1.091 cặp trúng theo fold. Đã chấm lại trực tiếp từng nhãn dự đoán và kiểm số lần đổi ID. Các dự đoán này được dựng từ nhãn thật để kiểm tính khả thi, không đo hiệu năng của mô hình.

**Một định nghĩa có thể loại trừ trực tiếp.** Nếu tính F1 riêng từng cặp Top-1 thì cặp trúng đóng góp 2/(1+k). Với 1–5 loại, F1 trung bình phải nằm trên lưới bước 1/(30 × 8.735). Hai giá trị lưới kề 0,506836 là 0,506834574 và 0,506838390. Cả hai đều ngoài khoảng làm tròn sáu chữ số. Kết luận áp dụng cho một lượt đủ 8.735 cặp được tính đồng trọng số.

Chênh lệch cột F1 giữa hai bài chưa đủ để kết luận mô hình dự đoán rất khác nhau. Để phân biệt hai cách đọc cần số cặp trúng phân theo fold và số loại thật của cặp, hoặc điểm Top-1 có ID từ lần công bố. Chạy `python -B paper_repro/check_spld_cross_paper_counts.py`. [Số đếm nguyên và nghiệm kiểm tra](../paper_repro/evidence/table3-v32/spld-cross-paper-counts.json)
