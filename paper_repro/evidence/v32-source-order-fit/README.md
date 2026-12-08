# Bảng 3 v3.2 · Thứ tự gộp nhãn trước huấn luyện

Giả thuyết cần kiểm là thứ tự ghi đè nhãn của cặp có nhiều loại có thể giải thích khoảng cách recall giữa K* và Bảng 3. Bộ chuyển v3.2 sắp các dòng theo mã loại K* rồi bộ nạp giữ dòng cuối. Phép thử giữ dòng cuối trong chính tệp `v3.2_spld_paper/triplets.csv` của bản dựng cục bộ, sau khi ánh xạ tên loại về đúng kênh K*. Cả hai quy tắc giữ cùng 8.735 cặp. Trong 287 cặp đổi nhãn, 217 cặp chuyển từ genetics sang target, 46 từ genetics sang circulation, 9 từ genetics sang epigenetics và 15 từ epigenetics sang circulation.

Thứ tự tệp triplet là một lựa chọn có thể kiểm ngay trên dữ liệu. Bộ nạp SPLDHyperAWNTF phục hồi đọc riêng năm ma trận, lưu thành tensor ba chiều và giữ được nhiều nhãn. Chưa có bằng chứng tác giả DHGCMDA đã gộp nhãn theo thứ tự của tệp cục bộ. [Bộ nạp SPLD](../../../forensics/spld_recovered/SPLDHyperAWNTF/data/MDAv3_3_GetData.py) · [Bộ chuyển K*](../../prepare_v32.py)

## Thiết kế và điều kiện quyết định

Chọn fold 1 và 2 theo thứ tự có sẵn, seed 1234. Trên đúng ID fit của K*, thay ma trận đích ở lời gọi tính loss loại. Mỗi bước kiểm lại các ID mà hàm loss lấy ra. Đồ thị, đặc trưng chứa mã loại, trọng số lớp, loss tồn tại, khởi tạo và bộ tối ưu dùng cấu hình K*. Trên 6.284 ID fit, fold 1 đổi 192 nhãn, fold 2 đổi 205. Nhãn thay thế của các ID test chỉ dùng khi chấm chéo. Đồ thị đầu vào theo giao thức K* vẫn chứa mã loại gốc cho cả các cặp test.

Mỗi fold chạy đủ 650 bước. Giữ ID và điểm để chấm chéo hai lần huấn luyện với hai bộ nhãn test. P là tỷ lệ Top-1 đúng trên cặp dương, R là recall trung bình đều qua năm loại, F1 là điều hòa P/R trong fold. Mỗi fold có trọng số bằng nhau. Nếu ngay cả khi tặng điểm 1 cho cả ba fold còn lại mà trung bình của một chỉ số vẫn thấp hơn biên dung sai, hai fold đã đủ để loại cách làm đó. Biên dưới sau khi cho phép làm tròn là 0,69145 cho P, 0,84205 cho R và 0,75995 cho F1. Phạm vi kết luận là năm fold K* với cùng đồ thị và cách chấm.

```powershell
.venv/Scripts/python -B paper_repro/check_v32_source_order_fit.py 1
.venv/Scripts/python -B paper_repro/check_v32_source_order_fit.py 2
.venv/Scripts/python -B paper_repro/check_v32_source_order_fit.py summary
```

Để chấm lại điểm đã lưu, dùng `1 --score-only` hoặc `2 --score-only` ở lệnh tương ứng.
