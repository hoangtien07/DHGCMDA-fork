# Bảng 3 HMDD v3.2 · Huấn luyện với fold sinh lại theo thứ tự CSV

Lượt trước dùng ID của K* để đo riêng việc đưa mã loại mới vào loss và đồ thị. Lần này giữ cấu hình K* đã khóa trên CPU, cho bộ nạp sinh lại toàn bộ fold từ CSV và cho bộ chuyển năm loại sinh lại tham số từ số đếm lớp. Chọn dòng cuối của từng cặp trong tệp triplet cục bộ. Quy tắc tác giả dùng để giữ một nhãn trên cặp đa nhãn vẫn chưa xác định được.

Số cặp theo thứ tự circulation, epigenetics, target, genetics, tissue là 1.372, 149, 2.830, 484, 3.900. Sử dụng cả 8.735 cặp để tính số đếm theo bộ chuyển K*. Số đếm đi vào trọng số lớp ở tham số dòng lệnh, phân bố đăng ký trong mô hình và trọng số thực của cross-entropy. Ma trận đầu vào đồ thị vẫn chứa loại của cả cặp test theo cách chạy K*. Vì vậy kết quả đánh giá giao thức tái hiện này, chưa đo khả năng dự đoán trên các cặp có nhãn được che hoàn toàn.

Chạy tuần tự theo thứ tự fold của bộ nạp, seed mô hình 1234, seed chia fold 0, AdamW, 650 bước/fold. Trước huấn luyện, kiểm hash các ID fit và test theo [lượt truy bộ nạp](../v32-source-order-graph/native-loader.json). Sau mỗi fold, chấm Top-1 giữa năm kênh loại trên các cặp dương. P là tỷ lệ đúng, R lấy trung bình recall năm loại và F1 là điều hòa P/R trong fold. Cả ba chỉ số được lấy trung bình đều qua năm fold. Nếu một chỉ số nằm ngoài dung sai 0,1 quanh số in với mọi giá trị từ 0 đến 1 của các fold còn lại, dừng huấn luyện. Tính thêm 0,00005 cho biên làm tròn.

```powershell
.venv/Scripts/python -B paper_repro/run_v32_source_order_native.py
.venv/Scripts/python -B paper_repro/run_v32_source_order_native.py --score-only
.venv/Scripts/python -B paper_repro/run_v32_source_order_native.py --profile T_star
.venv/Scripts/python -B paper_repro/run_v32_source_order_native.py --profile T_star --score-only
```

Phép chấm bổ sung so hai mô hình trên giao của các ID test cùng số fold, với cùng nhãn CSV. Phép chấm thuận lợi nhất cho mỗi cặp dùng bất kỳ nhãn thật nào sau khi xem dự đoán. Giữ mọi lượt trúng có thể, rồi xét đủ 120 thứ tự ưu tiên khi phân bổ các dự đoán sai vào lớp thật. Với TP cố định, tổng TP/(TP+FN) là hàm lồi theo vector FN. Miền phân bổ là tổng các đơn hình ứng với các tập nhãn thật của cặp sai. Mỗi đỉnh có thể đạt bằng cách chọn lớp đứng đầu trong cùng một thứ tự ưu tiên cho mỗi tập nhãn. Vì từng lớp đều có các cặp đơn nhãn, các mẫu số luôn dương. Cách tính này cho biết việc thay cách chấm sau huấn luyện có thể thay đổi quyết định dừng hay không.

Tệp hiệu chuẩn đã chọn T* cho Bảng 3 theo C2 v2.0. Trước khi có kết quả cuối fold 1 K*, bổ sung lượt T* với cùng ID, loader, seed mô hình, 650 bước/fold và quy tắc dừng. Trọng số loss tồn tại bằng 0,1 ở T* và 0,3 ở K*. Trọng số loss loại bằng 0,7 ở cả hai.
