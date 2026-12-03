# Kiểm cận cho trọng số theo fit trên hai fold

Khóa trước khi có điểm fold 1 của nhánh trọng số theo fit. Fold 2 của nhánh này đã biết. Dùng đúng đầu fold 1 của logits, cùng seed 1234, cùng nhãn scalar, 650 bước, ma trận graph đầy đủ và cùng phép chấm. Tính riêng bốn trọng số từ số đếm nhãn fit trong fold 1 theo beta 0,99999 và chuẩn hóa tổng bốn. Kiểm hash khởi tạo, trạng thái Torch, logits và dữ liệu với đối chứng fold 1. Không chọn epoch hoặc sửa cách chấm theo kết quả.

Hai fold thuộc phép đối chiếu có khởi tạo ghép trước cho từng fold. So từng trường của checkpoint RNG Python/NumPy/Torch sau fold 1 với checkpoint đã dùng khởi tạo fold 2. Kiểm hai bộ ID test rời nhau và kết quả ghép cặp của fold 2. Nếu RNG khác thì chỉ báo cận cho giao thức khởi tạo cố định từng fold. Ngay cả khi RNG khớp, chưa khẳng định đã phát lại tuần tự từng byte fold 2. Báo riêng hai phạm vi.

Với R2 = 0,5354291942728302, cần R1 ≥ 5×0,8421−3−R2 = 0,6750708057271698 để còn khả năng vào dung sai. Dùng số chưa làm tròn. Báo P/R/F1 của hai fold và cận của từng đại lượng. Nếu một cận loại cấu hình thì dừng. Nếu còn khả thi, review lại cách chia đủ các cặp theo trang 14 của bài trước khi đầu tư ba fold còn lại.
