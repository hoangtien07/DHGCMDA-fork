# Đối chứng HGCN trên cả năm fold C1 của v2.0

Khóa sau khi biết kết quả fold 1 ở `8991906`, trước khi xem điểm mới của fold 2–5. Giữ phép can thiệp, đơn vị cặp dương và scorer của [giao thức fold 1](protocol.md). Chọn trước cả bốn fold còn lại trong kho C1 `c4f0a3c`, seed 1234. Đối chiếu kết quả bất kể dấu hay độ lớn.

Lượt fold 1 trước đây thiếu trạng thái bộ sinh số ngẫu nhiên ở cuối huấn luyện. Chạy lại đối chứng release của fold 1 để lấy trạng thái đó và kiểm sáu mảng đầu ra. Dùng lại điểm đã kiểm của nhánh view riêng ở fold 1. Khi vào mỗi fold tiếp theo, hai nhánh dùng cùng trạng thái Python, NumPy và Torch cuối huấn luyện của đối chứng liền trước, đi qua bước chấm release trên cùng điểm lưu rồi khởi tạo mô hình mới. Kiểm cùng ID, trạng thái khởi tạo, dữ liệu fold và bốn ma trận đồ thị đầu vào. Mỗi nhánh mới chạy 650 bước tối ưu và một lần suy luận, đối chứng phải tái sinh từng byte của kho C1. Chỉ diễn giải các fold vượt qua phép kiểm.

Chỉ tiêu chính là chênh lệch Top-1 F1 trung bình đều của năm fold. Báo riêng P, macro-R, F1 và hiệu số theo fold, số fold F1 tăng hoặc giảm, số cặp đổi loại, các chuyển đúng/sai và số đúng theo mã lớp. Kiểm các ID dương rời nhau và so ba trung bình release với completion C1. Tách trung bình riêng fold 2–5 vì fold 1 đã biết trước. Dùng ngôn ngữ mô tả trên một phân hoạch và một seed. Giữ nguyên đồ thị chứa nhãn test của C1.
