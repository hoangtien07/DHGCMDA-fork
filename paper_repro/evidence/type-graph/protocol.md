# HMDD v3.2 · Đầu vào đồ thị và khả năng học loại liên kết

Mục tiêu chính là Bảng 3. Đơn vị chấm là cặp dương, nhãn scalar và thứ tự năm kênh giữ nguyên theo K*. Dùng CPU, seed 1234, 650 cập nhật, cùng ID, trọng số lớp và siêu tham số. Mốc đối chiếu là điểm K* lưu ở `1e5cb0a`. Báo độ gần với bài riêng với tác động trên lượt tái lập.

## Pilot

- A dùng ma trận gốc. B hoán vị các giá trị tại ID test bằng PCG64 seed 1234, giữ số lượng từng mã. C đặt các ô đó bằng 0. So fit với test ở cùng trạng thái cuối bằng cùng scorer. Kiểm các ID và nhãn đi vào loss loại ở mỗi cập nhật. Tách cặp đơn và đa nhãn theo tensor SPLD trước gộp. Báo TP, support và recall của từng lớp. Khi so hai nhóm, tính thêm macro-recall chỉ trên các lớp xuất hiện ở cả hai.
- Khi suy luận bằng trọng số A, dựng lại đặc trưng nút, bốn siêu đồ thị và thay cạnh liên kết theo ma trận đã sửa. Giữ các cạnh tương đồng HGT cuối huấn luyện. Đo thêm B ở các seed 1235–1253. Khi huấn luyện B/C từ đầu, dùng nguyên quy tắc cập nhật HGT và loss của K*. Nhãn scalar dùng chấm trong mọi điều kiện đều là nhãn gốc. C vẫn dùng các ma trận tương đồng đóng gói.
- Kiểm mã số loại riêng trên v2.0 (3 ↔ 4). Trên v3.2 dùng hai thứ tự loại đã có trong `prepare_v32.py`, `RELEASE_TYPES` và `SOURCE_TYPES`. Đổi biểu diễn số của đồ thị **sau khi** chọn nhãn scalar, giữ nhãn, mục tiêu loss, trọng số lớp, kênh ra và các cạnh liên kết dương. Đo trước thay đổi từng siêu cạnh, sau đó đo P/R/F1. Đổi tên hiển thị giữ nguyên mọi giá trị số. Kiểm khôi phục ma trận gốc cho lại từng điểm.
- Khoảng 0,1 quanh số công bố là dung sai làm việc. Với giả thiết cùng scorer scalar và trung bình đều năm fold, nếu cận (tổng recall đã đo + số fold chưa đo) / 5 thấp hơn 0,84205 thì nhánh này không thể đạt dung sai recall. Có thể tiếp tục nếu cần đo cơ chế ở các fold xác nhận.

## Thời điểm kiểm tra

Khi ghi giao thức này, đã biết v2.0 đổi mã ở riêng bước suy luận làm 76/268 cặp fold 1 đổi loại. Các lần huấn luyện v3.2 đang chạy và số lượng nhãn theo ID đã biết. Hướng xác nhận, chiều tác động và tiêu chí sẽ ghi sau pilot và trước khi đọc kết quả can thiệp trên fold 2–5. Không dùng điểm của các fold đó để chọn giữa B, C và đổi mã.
