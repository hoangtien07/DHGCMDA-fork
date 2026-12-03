# Bảng 3 HMDD v2.0 · C1 đủ 1.498 cặp

P/R/F1 trung bình đều năm fold là **0,51404 / 0,59609 / 0,55179**. C1 cũ đạt 0,50896 / 0,60245 / 0,55145, bài công bố 0,58420 / 0,63410 / 0,59700.
Trên 1.340 ID cũ, số đúng đổi từ 682 thành 685. Có 93 cặp sai thành đúng, 90 cặp đúng thành sai. Trên 158 ID bổ sung mô hình đoán đúng 85 cặp.

| Fold | Cặp test | P | Macro-R | F1 | Đúng trên 268 ID cũ | Đúng trên ID bổ sung |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 300 | 0.46667 | 0.57743 | 0.51617 | 125 | 15/32 |
| 2 | 300 | 0.54000 | 0.58620 | 0.56215 | 142 | 20/32 |
| 3 | 300 | 0.49667 | 0.58530 | 0.53735 | 134 | 15/32 |
| 4 | 299 | 0.53177 | 0.62106 | 0.57296 | 143 | 16/31 |
| 5 | 299 | 0.53512 | 0.61049 | 0.57032 | 141 | 19/31 |

## Đối chiếu trước quyết định v3.2

Trên riêng các ID cũ, P/R/F1 trước và sau là 0,50896 / 0,60245 / 0,55145 và 0,51119 / 0,59943 / 0,55143. Trên riêng các ID bổ sung đạt 0,53831 / 0,58444 / 0,55968. Mỗi bộ số lấy trung bình đều năm fold, recall của nhóm chỉ xét những lớp có mặt trong nhóm ở fold đó.
Chênh P chung 0,00509 bằng thay đổi trên các ID cũ 0,00224 cộng phần thay đổi do đưa nhóm mới vào trung bình 0,00285.
Chênh P/R/F1 so với Bảng 3 là -0,07016 / -0,03801 / -0,04521. Khớp bốn chữ số: không / không / không. Trong dung sai 0,1: có / có / có. Số chỉ số tiến gần số công bố hơn C1 cũ: 2/3 (precision, f1).
Kết quả trên các ID cũ bao gồm cả thay đổi số mẫu fit, mẫu âm được lấy theo tỷ lệ và quỹ đạo tối ưu. Việc chấm thêm ID mới cũng thay đổi thành phần test. Một seed v2.0 chưa đủ để suy ra độ lớn hiệu ứng ở v3.2.
Đồ thị chứa nhãn test theo mã phát hành. Fold được xây từ C1 cũ và các cặp bổ sung. Phép đối chiếu chưa xác định được scorer hoặc fold của lần công bố.

[Giao thức](protocol.md) · [Điểm từng nhóm, số đếm và ma trận nhầm lẫn](result.json) · [Quyết định sau review](decision.md)
