# Điều gì thay đổi khi bỏ AVF trên HMDD v2.0?

Ở bản độc lập round 2, thay attention-guided adaptive view fusion (AVF) bằng phép nối làm F1 trung bình năm fold tăng từ **0,40911 lên 0,47589**. Trong Hình 4a, F1 giảm từ **0,5970 xuống 0,5821**. Bài mô tả phép nối nhưng không cung cấp kích thước và trọng số đầu vào của các tầng sau phép nối trong lượt vẽ hình. Phép kiểm dưới đây dùng hai lượt CV-type độc lập cùng seed 1234, K=13. [Hình 4 và mô tả ablation, trang 17–18](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=17)

## Điểm tăng đến từ những loại nào?

Dựng lại năm tập test rồi nhân recall từng loại với support thực của loại đó trong fold. Các tích cho số nguyên, tổng số trúng khôi phục đúng precision, recall và F1 đã lưu ở từng fold. Có 1.498 cặp, mỗi cặp được dự đoán một loại và có thể có nhiều loại đúng. Cột “chọn / trúng” đếm số lần chọn loại và số lần lựa chọn đó thuộc tập nhãn thật.

| Loại | Đầy đủ, chọn / trúng | Bỏ AVF, chọn / trúng | Chênh số trúng |
|---|---:|---:|---:|
| circulation | 547 / 257 | 544 / 267 | +10 |
| epigenetics | 438 / 106 | 298 / 96 | −10 |
| target | 299 / 124 | 318 / 164 | +40 |
| genetics | 214 / 126 | 338 / 207 | +81 |
| **Tổng** | **1.498 / 613** | **1.498 / 734** | **+121** |

Mức tăng ròng 121 lần trúng tập trung ở genetics và target. Các số đếm tổng hợp không xác định cặp cụ thể nào đã đổi dự đoán. Hai lượt chọn checkpoint bằng validation. Theo thứ tự fold 0–4, epoch được chọn của mô hình đầy đủ là 300 / 250 / 440 / 340 / 440; của phép nối là 290 / 320 / 380 / 120 / 380. [Kết quả đầy đủ](../../../faithful_repro/results/v2.0_type_none_s1234.json) · [Kết quả bỏ AVF](../../../faithful_repro/results/v2.0_type_no_avf_s1234.json)

## Kiến trúc và lần cập nhật đồ thị đầu tiên

Dùng đúng lớp model và hàm huấn luyện lưu trong `faithful_round2.py`. Với mỗi fold, chạy hai cấu hình từ seed lịch sử đến lần dựng lại danh sách cạnh HGT ở epoch 5. Trong mỗi cặp chạy cục bộ, đặc trưng đầu vào, bốn ma trận lan truyền HGCN, bốn embedding của hai bộ mã hóa trước hợp nhất và các cạnh HGT ban đầu đều khớp từng phần tử ở bước đầu. [Mã mô hình và vòng huấn luyện](../../../faithful_repro/code/faithful_round2.py)

| Hạng mục | Đầy đủ | Bỏ AVF |
|---|---:|---:|
| Số chiều sau hợp nhất | 256 | 512 |
| Số chiều embedding dùng tái dựng tương đồng | 128 | 256 |
| Tham số của hai mô-đun AVF | 66.180 | 0 |
| Tham số của hai bộ tái dựng | 197.376 | 787.968 |
| Tham số hai phép chiếu vào HGT | 131.584 | 262.656 |
| Tổng tham số mô hình | 2.745.257 | 3.400.741 |

Phép nối thêm ròng **655.484 tham số (23,88%)**. Kích thước HGT và predictor giữ ở mức cấu hình đầy đủ, nhưng trong cả năm fold mỗi khối này đều có trọng số khởi tạo khác giữa hai lượt. Việc khởi tạo các mô-đun trước đó tiêu thụ số lần rút ngẫu nhiên khác nhau. Cùng seed vẫn cho cùng trọng số ở hai bộ mã hóa được khởi tạo trước AVF.

Trong **log lịch sử**, loss tái dựng ở epoch 1 của phép nối bằng **2,49–2,90 lần** mô hình đầy đủ qua năm fold. Trong **phép chạy cục bộ**, lấy ma trận tương đồng tái dựng, chuẩn hóa min–max rồi áp ngưỡng 0,5 theo mã. Cột epoch 1 tính tập cạnh giả định trước bước optimizer đầu tiên và không đưa tập cạnh đó vào model. Cột epoch 5 đo tập cạnh do vòng huấn luyện thực sự tạo để cập nhật HGT. Jaccard là số cạnh có hướng cùng xuất hiện chia cho tổng số cạnh phân biệt của hai biến thể.

| Fold | Loss tái dựng lịch sử, đầy đủ / bỏ AVF | Jaccard cạnh bệnh, giả định epoch 1 | Jaccard cạnh bệnh, cập nhật epoch 5 |
|---|---:|---:|---:|
| 0 | 13.771,80 / 36.187,90 | 0,248447 | 0,338448 |
| 1 | 15.891,45 / 39.553,46 | 0,415635 | 0,008356 |
| 2 | 17.885,90 / 51.837,79 | 0,008352 | 0,013457 |
| 3 | 16.815,74 / 44.199,43 | 0,079294 | 0,009691 |
| 4 | 19.022,61 / 47.939,39 | 0,012937 | 0,240981 |

Tại epoch 5, fold 1 có 90.682 cạnh bệnh ở mô hình đầy đủ, 1.026 ở phép nối và 760 cạnh chung. Cạnh miRNA ở lần cập nhật này có Jaccard 0,898876–1,000000 qua năm fold. Như vậy, trên dữ liệu cục bộ, việc đổi phép hợp nhất đã ảnh hưởng tới đồ thị bệnh ngay lần cập nhật đầu tiên. Các kết quả test chỉ đo tác động tổng hợp của toàn bộ thay đổi trong triển khai. [Log đầy đủ](../../../faithful_repro/logs/data_v2.0_protocol_type_seed_1234.log) · [Log bỏ AVF](../../../faithful_repro/logs/data_v2.0_protocol_type_seed_1234_ablation_no_avf.log)

**Giới hạn tái hiện.** Ở fold 2, loss tái dựng đầu tiên của phép nối cục bộ là 53.668,21, cao hơn 3,53% so với 51.837,79 trong log lịch sử. Chưa xác định nguyên nhân chênh lệch. Vì thiếu danh sách cạnh lịch sử tại epoch 5, các số Jaccard ở đây chỉ mô tả phép chạy cục bộ. Việc tăng số trúng genetics và target được xác minh độc lập từ kết quả test lưu. Gán mức tăng F1 cho riêng attention, số tham số hay đồ thị bệnh đều vượt quá bằng chứng hiện có.

Chạy từ gốc repo với môi trường dự án. Lệnh thứ nhất đọc kết quả test đã lưu. Lệnh thứ hai dừng ở lần cập nhật cạnh đầu tiên, trước khi chấm validation hoặc test. Phép chạy ghi nhận ở đây dùng Python 3.12.14, PyTorch 2.5.1+cpu, PyG 2.6.1, NumPy 1.26.4 và một thread PyTorch. [Mã kiểm số trúng](check_v20_ablations.py) · [Mã kiểm khởi tạo và đồ thị](trace_v20_avf.py)

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
.venv/Scripts/python -B paper_repro/evidence/figure4/check_v20_ablations.py
.venv/Scripts/python -B paper_repro/evidence/figure4/trace_v20_avf.py
```
