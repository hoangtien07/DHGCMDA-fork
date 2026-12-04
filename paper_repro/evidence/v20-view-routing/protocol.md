# Đối chứng cách đưa đặc trưng vào HGCN trên HMDD v2.0

Khóa trước khi huấn luyện. Dùng release `06f9ba3`, cấu hình CPU C1 và fold 1 ở `c4f0a3c`, seed 1234, 650 bước AdamW, hai luồng OMP/MKL. Fold có 268 cặp dương và 33.854 cặp chưa ghi nhận. SHA-256 của NPZ đối chiếu là `7efb61a45f7d015ff648572a62416c5e8702ad3766ce09d3eab7007433e33edb`.

Chạy hai tiến trình độc lập qua cùng điểm vào C1. Đối chứng dùng đặc trưng view 1 cho cả hai nhánh HGCN như release. Nhánh thử thay riêng đối số đặc trưng thứ hai bằng phép nối ma trận liên kết và ma trận tương đồng view 2 tương ứng cho miRNA và bệnh, trong cả huấn luyện lẫn dự đoán. Giữ bốn ma trận đồ thị đầu vào, quy tắc cập nhật đồ thị HGT, hàm loss, bộ tối ưu và cách chấm như cũ. Đồ thị HGT cập nhật theo biểu diễn nên có thể khác sau can thiệp.

Trước khi diễn giải, yêu cầu ID test khớp bản lưu, khởi tạo mô hình và dữ liệu fold khớp giữa hai nhánh, đối chứng cho cùng byte ở cả sáu mảng, hai nhánh đều đủ 650 bước. Nếu kiểm chứng thất bại thì ghi nhận chỗ lệch và hoãn diễn giải hiệu ứng.

Phân tích chính trên tất cả 268 cặp dương, lấy argmax bốn cột loại, bỏ cột tồn tại, xử lý hòa như NumPy. Báo số cặp đổi loại, sai thành đúng, đúng thành sai, sai thành sai khác, ma trận nhầm lẫn và số đúng/support theo ID loại. P là tỷ lệ đúng theo cặp, R là trung bình đều recall của lớp hiện diện, F1 là trung bình điều hòa của P và R trong fold. Báo hiệu số nhánh dùng view riêng trừ đối chứng. Không chọn epoch hay cấu hình theo điểm test. Thí nghiệm chỉ kết luận trên fold đã khóa, bất kể chiều chênh lệch. Xác nhận trung bình năm fold là một câu hỏi khác.
