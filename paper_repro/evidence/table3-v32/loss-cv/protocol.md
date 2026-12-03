# Đối chiếu logits sau pilot · HMDD v3.2

Khóa trước khi mở kết quả logits fold 2. Fold 1 đã xem ở commit 6eff5e4; fold 2 release đã xem. Cấu hình C1 bốn loại, seed 1234, 650 bước/fold và ma trận đầu vào đầy đủ theo release. Chỉ chuyển bốn kênh loại từ xác suất sang logits đã chia nhiệt độ khi train; khi test vẫn dùng softmax.

Phát lại fold 1 của mỗi nhánh để lấy trạng thái RNG trước fold 2 và đối chiếu từng byte ID, nhãn, điểm và số bước với kho cũ. Lưu RNG Python, NumPy và PyTorch sau evaluator cho mỗi fold. So hash tham số khởi tạo, RNG, dữ liệu fit và logits đầu fold 2. Nếu khác, dùng RNG sau fold 1 release cho một lượt logits fold 2 riêng, để phân biệt kiểm cơ chế với ước lượng CV tuần tự.

Chấm số lần gọi từng lớp, TP/support, P/R/F1, số thay đổi, số đúng mới và số trượt mới trên đúng 1.141 ID fold 2. Đối chiếu scorer release với ma trận nhầm lẫn. Với m fold đã có, tổng S của từng metric cho khoảng [S/5,(S+5−m)/5]. Dừng nếu bất kỳ khoảng nào nằm ngoài dung sai ±0,1 quanh P/R/F1 0,7915/0,9421/0,8600, hoặc khi đủ năm fold. Nếu dừng bởi cận, kiểm phương trình 33–34 trên tensor fit đã khóa trước khi quyết định có lý do huấn luyện thêm. Báo tiến độ mỗi 30 phút và khi hoàn thành.
