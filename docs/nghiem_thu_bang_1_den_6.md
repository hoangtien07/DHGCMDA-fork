# DHGCMDA · Kết quả kiểm lại Bảng 1–6 từ Git

**Tái hiện một phần trên HMDD v2.0 và v3.2.** Các tệp điểm cho phép tính lại kết quả của những lượt chạy độc lập. Thiếu liên kết từ các lượt chạy này đến đầu vào, phân hoạch và scorer thực tế của tác giả. Số đo bên dưới dùng thứ tự cột của bản xuất bản cuối. [Bài báo](https://doi.org/10.1186/s12859-026-06436-w)

| Bảng | HMDD v2.0 | HMDD v3.2 | Phạm vi kết luận |
|---|---|---|---|
| 1–2 · dữ liệu | 495 miRNA, 383 bệnh, 1.679 bộ ba trên 1.498 cặp. Số bộ ba genetics / epigenetics / circulation / target là 681 / 199 / 443 / 356. | 411 miRNA, 271 bệnh, 11.748 bộ ba trên 8.735 cặp. Cùng thứ tự và thêm tissue cuối cho 1.155 / 403 / 2.293 / 3.997 / 3.900. | Khớp thống kê công bố trên dữ liệu release v2.0 và tensor SPLD v3.2 đã căn thứ tự kênh. Nguồn và thứ tự ID của lượt công bố v3.2 vẫn chưa được xác minh. |
| 3 · loại liên kết theo cặp | C1 đủ 1.498 cặp đạt P/R/F1 0,51404 / 0,59609 / 0,55179, trong dung sai 0,1 của cả ba ô. | K* / T* trên 7.855 cặp cho macro-recall 0,43216 / 0,45530, dưới số công bố 0,9421. | Đã kiểm ảnh hưởng của scorer, thứ tự gộp và mẫu số. Riêng C1 dùng graph chứa nhãn test. [Chấm từng fold](../paper_repro/evidence/table3-v20-coverage/scorers.md) · [Chấm sau gộp](../paper_repro/evidence/table3-v20-coverage/pooled.md) |
| 4 · xếp hạng bộ ba | R4 đạt AUPR/AUC/F1 0,92053 / 0,92475 / 0,84823. Paper ghi 0,9738 / 0,9669 / 0,9278. | R4 đạt 0,87412 / 0,88167 / 0,80665. Paper ghi 0,9271 / 0,9181 / 0,8674. | Sáu ô trong dung sai 0,1 với R4 thích nghi, seed 1234, năm fold, mười lượt test 1:1 mỗi fold. F1 dùng ngưỡng chọn ở validation. Chưa xác định split, bốn view và ngưỡng tác giả. |
| 5–6 · xếp hạng theo bệnh trên v2.0 | Bảng 5 trùng 1/15 tên và 0/15 tổ hợp miRNA–loại. Bảng 6 trùng 0/15 tên. | Bài đánh giá hai ca bệnh trên v2.0. | Ba mặt nạ ứng viên × hai quy tắc xếp hạng cho cùng số trùng trên tensor lưu. Một tên của Bảng 5 thiếu trong từ điển v2.0. Cần checkpoint hoặc điểm và mặt nạ theo bệnh để nhận diện lượt công bố. [Sổ đối chiếu 30 dòng](../paper_repro/evidence/release-reproduction/case-ledger.csv) |

## Tái kiểm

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
