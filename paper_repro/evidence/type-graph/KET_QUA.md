# K* · HMDD v3.2 · Đầu vào đồ thị và dự đoán loại liên kết

Fold 1 gồm 6.284 cặp fit và 1.571 cặp test. Các nhánh dùng cùng nhãn scalar, khởi tạo, ID và 650 bước. P là tỷ lệ trúng loại, R là macro-recall và F1 là điều hòa hai số đó.

| Đầu vào từ đầu huấn luyện | R fit | P test | R test | F1 test | Cặp test đổi dự đoán so với gốc |
|---|---:|---:|---:|---:|---:|
| Mã gốc | 0,51372 | 0,32845 | 0,47487 | 0,38832 | 0 |
| Hoán vị mã test | 0,49516 | 0,27689 | 0,41860 | 0,33331 | 497 |
| Che cặp test | 0,48758 | 0,25971 | 0,39186 | 0,31238 | 571 |
| Đổi thứ tự mã đồ thị theo SPLD | 0,49335 | 0,30681 | 0,40493 | 0,34911 | 554 |

Dùng lại checkpoint gốc trong từng fold. So sánh A với 20 hoán vị cùng trọng số, cùng vị trí các cặp test và cùng support. Mỗi fold có 1.571 cặp test riêng. Các fold 2–5 dùng để xác nhận chiều tác động.

| Fold | R fit gốc | R test gốc | R test trung bình sau hoán vị | R gốc trừ R hoán vị | Lượt có R thấp hơn gốc |
|---|---:|---:|---:|---:|---:|
| 1 | 0,51372 | 0,47487 | 0,41237 | 0,06251 | 20 / 20 |
| 2 | 0,47870 | 0,39413 | 0,35085 | 0,04328 | 20 / 20 |
| 3 | 0,50483 | 0,43992 | 0,40990 | 0,03003 | 20 / 20 |
| 4 | 0,52892 | 0,42361 | 0,41155 | 0,01206 | 18 / 20 |
| 5 | 0,52694 | 0,42828 | 0,40116 | 0,02712 | 19 / 20 |

Độ giảm macro-recall trung bình trên bốn fold xác nhận là 0,02812. Số fold có độ giảm dương là 4/4. Quy tắc đã khóa yêu cầu cả bốn hiệu dương.

Bảng 3 công bố macro-recall 0,9421. Đây là phép kiểm trên bản port năm loại, một seed và các fold đã khôi phục. Dữ liệu của lượt công bố vẫn chưa xác định.

[Giao thức](confirmation.md) · [Số liệu xác nhận](confirmation.json) · [Ma trận nhầm lẫn pilot](v32-fit-test-1.json)
