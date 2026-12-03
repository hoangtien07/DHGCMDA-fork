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
