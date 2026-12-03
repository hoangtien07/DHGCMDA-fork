# Hiện vật v2.0 dùng để quyết định chạy

| Nguồn | Phân hoạch và ID | Mô hình, nhãn và điểm | Vai trò |
|---|---|---|---|
| C1 CPU, release 06f9ba3 | 5 × 268 ID dương. Loader dựng lại đúng ID theo thứ tự và cả pool test âm ở từng fold | 650 bước, tám head, graph đầy đủ chứa loại scalar của cặp test. Điểm có cột tồn tại và bốn cột loại. Scorer native dùng P theo cặp, R macro, F1 điều hòa trong fold | Đối chứng ghép trên 1.340 cặp |
| SPLD, gói post-review | Mỗi seed 1234/42/2025 phủ đủ 1.498 ID đúng một lần. Đã xác minh SHA-256 của cả 15 tệp. Trên 25 tổ hợp fold mới × fold SPLD của mỗi seed, số ID chung lớn nhất lần lượt 75/72/72. Đổi số thứ tự fold cũng không làm hai bộ chia trùng nhau | Bốn điểm loại từ SPLD, nhãn đa loại, có tập validation riêng. Scorer đa nhãn có mẫu số riêng | Xác nhận đủ ID, không thay cho lượt C1 |
| R4 type seed 1234 | JSON ghi kích thước 300/300/300/299/299. JSON này lưu số đếm và kết quả từng fold, không lưu danh sách ID hoặc điểm theo cặp | Bốn head, graph train-only, GIP tính theo fold, loss đa nhãn, early stopping. Trung bình P/R/F1 trong JSON là 0,40918 / 0,40984 / 0,40911 | Có kết quả đủ kích thước nhưng nhiều yếu tố cùng thay đổi |

Các lần v2.0 masked, fold-GIP, trainweights và trainfunc thay đổi thông tin đầu vào hoặc loss. Kiểm kê này dựa trên hiện vật cục bộ. Chưa có bằng chứng từ việc trùng số lượng mẫu để quy một lượt chạy cho bộ chia công bố.

[Điểm C1](../cpu-plan/c1-cpu) · [Gói SPLD và manifest](../post-review/manifest.json) · [R4 theo fold](../../../faithful_repro/results_r4/v2.0_type_none_s1234.json) · [Kiểm kê release](../../../faithful_repro/independent_v20_release_20261116/INVENTORY.md)
