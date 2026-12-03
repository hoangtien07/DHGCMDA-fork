# Đối chiếu đầu vào của cross-entropy · HMDD v3.2 fold 1

Mốc đối chứng Git `4726158dc382ecddf510b965ed4b7eaa94723706` lưu dự đoán của release. Chốt phép thử trên fold 1 trước khi có điểm của nhánh logits. Đây là phép kiểm cơ chế trên fold đã xem.

Giữ C1 seed 1234, 4.564 cặp dương fit, nhãn scalar bốn loại, ma trận đầy đủ theo release, trọng số v2.0, smoothing 0,1, dropout, loss phụ, 650 bước AdamW và cách chấm. Đổi riêng bốn cột đưa vào type loss lúc train từ softmax(z) sang z, với z là logits đã chia cho nhiệt độ của decoder. Khi test, hai nhánh đều xuất softmax(z). Điểm tồn tại luôn lấy từ sigmoid gốc. Cách này cô lập đầu vào của loss; để nghiệm thu toàn bộ phương trình 33 còn cần xác minh smoothing, nhãn và nguồn trọng số.

Đối chiếu đầu vào bước đầu bằng hash trên cùng seed rồi ghi type loss và norm gradient. Dùng điểm đối chứng đã phát lại khớp từng byte. Ở bước 650, ghép cặp theo toàn bộ ID test, ghi số lần gọi từng loại, TP/support, số cặp chuyển từ đúng sang sai và ngược lại, P/R/F1 cùng điểm target trung bình. Tiêu chí diễn giải là liệu mô hình còn chỉ gọi target và recall của từng loại thay đổi theo hướng nào. Dừng sau một fold dù kết quả theo hướng nào. Phép thử không đủ để xác nhận Bảng 3 hoặc tổng quát hóa qua seed.
