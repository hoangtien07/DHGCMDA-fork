# Bảng 3 v3.2 · Dùng cùng mã ở đồ thị và loss loại

Quy tắc CSV giữ nhãn ở dòng cuối của mỗi cặp trong `v3.2_spld_paper/triplets.csv` sau khi quy tên loại về kênh K*. So với thứ tự K*, 287/8.735 ô dương đổi giá trị, vị trí các ô dương giữ nguyên. Đây là thí nghiệm trên bản port năm loại và ID của K*. Tệp triplet được dựng cục bộ từ dữ liệu SPLD. Thứ tự này chưa được xác nhận trong quy trình DHGCMDA của tác giả.

## Hai phép so sánh

1. Trên cả năm checkpoint K*, dựng lại các đầu vào gốc và kiểm điểm dương, điểm âm khớp với kho kết quả. Thay hai ma trận đặc trưng ghép với mã liên kết, thay riêng bốn ma trận lan truyền KNN, rồi thay cả hai. Kiểm riêng giá trị thuộc tính cạnh liên kết bằng cách giữ cùng đầu vào mới và so điểm với hai phiên bản thuộc tính. Giữ trọng số và các cạnh tương đồng HGT ở trạng thái cuối của từng checkpoint.
2. Chọn lại đúng fold 1 và 2 của lượt thay riêng nhãn loss. Thay ma trận liên kết trước khi bộ chạy tạo đồ thị, bốn đầu vào KNN và nhãn fit. Chạy 650 bước/fold, kể cả việc cập nhật đồ thị HGT theo bộ chạy. Giữ ID, khởi tạo, trạng thái ngẫu nhiên ban đầu, trọng số lớp và các view tương đồng của K*. Mã liên kết vẫn hiện diện ở vị trí cặp test theo giao thức K*. Nhãn test lưu trong tệp điểm là nhãn K* gốc, quy tắc CSV được chấm lại trên đúng ID.

Chỉ số quyết định là macro-recall năm loại với các fold có trọng số bằng nhau. Nếu lấy tổng hai recall quan sát cộng 3 rồi chia 5 vẫn dưới 0,84205, ba fold còn lại không thể đưa cấu hình vào dung sai 0,1 quanh số công bố 0,9421. Dùng đúng hai fold đã chọn cho phép đối chiếu với [lượt thay riêng loss](../v32-source-order-fit/README.md).

```powershell
1..5 | ForEach-Object { .venv/Scripts/python -B paper_repro/score_type_graph.py source-order --fold $_ }
.venv/Scripts/python -B paper_repro/check_v32_source_order_fit.py 1 --graph
.venv/Scripts/python -B paper_repro/check_v32_source_order_fit.py 2 --graph
.venv/Scripts/python -B paper_repro/check_v32_source_order_fit.py summary --graph
.venv/Scripts/python -B paper_repro/check_v32_source_order_loader.py
```

Phép kiểm bổ sung chạy bộ nạp phát hành hai lần trong hai thư mục cache mới. So sánh các tensor của cách nạp gốc với hash K* theo từng fold. Ghi trạng thái bộ sinh số ngẫu nhiên ngay trước khi xáo danh sách cặp dương, đối chiếu từng ID và tính cận chỉ số trên cả hai cách chia. Các dự đoán dựng để kiểm cận là nghiệm toán học. Các tệp `fold1.npz` và `fold2.npz` lưu dự đoán mô hình thật trên fold K* cố định.
