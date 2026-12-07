# Kiểm điều kiện cần ở fold 2 của K* v3.2

Khóa trước khi huấn luyện fold 2, sau khi đã biết fold 1. Giữ phương pháp dựng MISIM, scorer scalar và toàn bộ cấu hình K* CPU của [fold 1](../v32-misim-fold1/protocol.md). Fold 2 dùng 1.399 ID test đã xác nhận, tương ứng 1.391 liên kết miRNA–đề mục phân biệt. SHA-256 của danh sách theo ID chuẩn hóa LF là `b9d31be0e3ee69c7cb6481a99940ab3bc476fa9401b9e2a0d826f24a3926803f`.

Tái chạy đối chứng fold 1 để lưu trạng thái Python, NumPy và Torch ở ranh giới trước khi chấm. Hai nhánh fold 2 tiếp tục từ cùng trạng thái, chấm điểm release fold 1 như bộ chạy gốc rồi khởi tạo fold 2. Mỗi nhánh phải đủ 650 bước. Kiểm dự đoán đối chứng khớp kho K* từng byte, hai nhánh cùng khởi tạo và dữ liệu vào chỉ khác ở MISIM cùng ma trận dẫn xuất. Báo recall và cả P/F1, độ phủ ánh xạ, số dự đoán đổi theo ID. Đây là đối chứng ghép khởi tạo của từng fold.

Chỉ tiêu quyết định là trung bình đều năm macro-recall. Nếu (R1 + R2 + 3)/5 dưới 0,84205 thì dừng nhánh giải thích Bảng 3 bằng loại phần trùng MISIM. R1 và R2 là phân số TP/support của từng lớp; 0,84205 đã tính cả biên làm tròn. Nếu còn khả thi, chỉ báo phạm vi còn mở và review trước khi dùng fold khác. Không dùng điểm test để chọn cấu hình.
