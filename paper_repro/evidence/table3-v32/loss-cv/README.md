# Bảng 3 HMDD v3.2 · Đối chiếu fold 2

Đã kiểm từng ID cho 1141 cặp. Nhánh ghép cùng khởi tạo và RNG là `logits`. Macro-recall release 0.25730, logits 0.45554. Số dự đoán target chuyển từ 1130 sang 871. Có 170 cặp chuyển sai thành đúng và 62 cặp chuyển đúng thành sai.

CV logits tuần tự hoàn thành 2/5 fold. Cận trên macro-recall 0.780272. Trạng thái loại cấu hình theo khoảng P/R/F1: True. Ma trận graph vẫn chứa nhãn test theo release. Giao thức lần công bố chưa xác định.

[Kết quả từng loại, khoảng P/R/F1 và kiểm công thức nếu dừng bởi cận](verified.json) · [Giao thức](protocol.md)

Các dòng `eq33_34` trong verified.json dùng điểm test cuối fold và số đếm fit. Phép kiểm riêng trước cập nhật AdamW dùng logits và nhãn của 4.564 cặp fit. [Đối chiếu trên tập fit](fit-equations.json)
