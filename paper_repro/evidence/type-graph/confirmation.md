# Xác nhận ảnh hưởng của mã loại test trên K*

Khóa trước khi đọc bất kỳ can thiệp nào tại fold 2–5. Tại thời điểm chọn đã biết fit/test, đủ 20 hoán vị khi suy luận ở fold 1 và kết quả v2.0. Các lượt huấn luyện lại trên fold 1 đang hoàn tất riêng.

**Giả thuyết chính.** Trên mỗi checkpoint gốc, giữ vị trí cặp và phân bố loại test, thay liên hệ giữa cặp và mã loại làm giảm macro-recall theo nhãn gốc. Dùng cùng các seed PCG64 1234–1253 đã định ở pilot. Chọn phép này vì nó có đối chứng ghép theo ID, cùng trọng số, không đổi vị trí cạnh và có phép lặp đo độ nhạy với cách hoán vị. Che cả cặp làm đổi thêm trạng thái tồn tại. Đổi cách đánh số toàn ma trận còn tác động cả đầu vào của cặp fit.

Lấy hiệu recall A trừ trung bình recall qua 20 hoán vị trong từng fold. Báo đủ bốn hiệu, trung bình đều và số dự đoán đổi. Gọi chiều tác động được xác nhận trên các fold còn lại nếu cả bốn hiệu đều dương. Nếu có fold hiệu âm hoặc bằng 0, ghi kết quả pha trộn. Báo cả P và F1, các TP/support và số hoán vị cho recall thấp hơn A. So sánh này chỉ mô tả bốn fold của một phân hoạch; 20 hoán vị dùng chung checkpoint và mẫu test.

Ghi riêng chênh lệch fit/test và TP/support từ mô hình gốc trên các fold xác nhận. Cận năm fold cho 0,9421 dùng cùng nhãn và scorer scalar. Các lượt huấn luyện lại B/C và đổi mã ở fold 1 cho thông tin về khả năng thích nghi và được báo riêng. Chạy xác nhận sau khi cả bốn nhánh pilot đã ghi điểm. Dừng sau fold 5.
