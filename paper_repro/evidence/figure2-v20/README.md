# Hình 2 HMDD v2.0 — tham số loss và Top-1 precision

**Xác minh được lát cắt λ₂ của fork và đường tính loss. Chưa có ô chạy lưu sẵn đủ điều kiện để xác nhận Top-1 precision của Hình 2.** Lát cắt fork dùng effective-number weighting. Hình 2(a) mô tả weighting đều. Hình 2(b) so ba chiến lược weighting trong một preset mà mã release và fork mặc định không chuyển được chỉ bằng cờ cấu hình.

## Đọc bản xuất bản cuối

- Trang 14–15 vẫn mô tả CV theo cặp, weighting đều ở (a), t ∈ {0,5; 1; 3} và λ₂ ∈ {0,1; 0,3; 0,5}. Chính ảnh 2(a) in thêm hai giá trị t **2 và 5**, cùng λ₂=0,7. Trục z chỉ ghi **Top-1 Precision**. Lát cắt t=0,5 ở cạnh trước cho cột λ₂=0,3 cao nhất, rồi giảm ở λ₂=0,5 và 0,7. Cột 3D che khuất các ô phía sau, nên chỉ dùng trật tự nhìn được và không điền số vào lưới.
- Hình 2(b) ghi t=0,5, λ₂=0,3. Từ tâm marker tại các pixel (764,195), (1066,252), (1368,231) trên ảnh nhúng 1418 × 541, nội suy giữa y=51 (0,60) và y=453 (0,50), được **0,5642 / 0,5500 / 0,5552** cho nghịch đảo, đều và căn nghịch đảo. Dùng ±0,002 làm độ bất định đọc hình. Ô đều ở (b) và ô t=0,5, λ₂=0,3 ở (a) là điểm nối danh nghĩa. Cần số gốc và manifest để xác nhận chúng dùng cùng lượt chạy. PDF trang 15, xref 1741, SHA-256 `da9ca17cbbd4659004adfdfd36f3a832a5abb2aad319107d13d1503f756ee42d`. [PDF bản cuối](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=15)

## Cùng điều kiện trong hiện vật fork

Ba ô dưới dùng CPU, seed 1, K=7, 650 epoch, bốn head, hai đầu dự đoán, trọng số tồn tại/loại 0,3/0,7, effective-number β=0,99999 và hai nhiệt độ đối sánh thực tế 0,5. Launcher chỉ đổi `--inter_view_weight` ở hai đầu mút. Ô 0,3 lấy từ log K=7. Các tệp trainer, model, scorer, tham số, loader và dữ liệu v2.0 không khác nhau giữa commit lưu lượt K `07fd964` và commit lưu λ₂ `7eb302a`. Đối chiếu được log cache split seed 1, cấu hình model, criterion và thông số first forward. Không có manifest từng ID của ba lượt để kiểm byte của split.

| λ₂ cấu hình | Top-1 precision trong log | Tổng loss, fold đầu epoch 1 | miRNA CL / Disease CL | `Inter-view (est)` |
|---:|---:|---:|---:|---:|
| 0,1 | 0,5567 | 17,8169 | 7,7198 / 7,2528 | 3,4552 |
| 0,3 | 0,5627 | 20,2349 | 8,9288 / 8,4618 | 4,0132 |
| 0,5 | 0,5433 | 22,6530 | 10,1378 / 9,6708 | 4,5712 |

Precision đạt đỉnh ở 0,3 trong lát cắt fork, tăng 0,0060 từ 0,1 rồi giảm 0,0194 đến 0,5. Đây là so sánh nội bộ cùng weighting. Ở fork, P là số cặp dương có argmax loại khớp nhãn scalar chia số cặp dương được chấm, tính trung bình năm fold. Không dùng cột F1 hoặc số nhị phân từ script tổng hợp để đối chiếu Hình 2. Lượt `paper_literal` thay đồng thời trọng số lớp và các hạng loss. Lượt độc lập trainweights thay nguồn đếm của effective-number và dùng đầu vào đã che theo fold. Cả hai thiếu đối chứng cần thiết cho ba điểm của (b). R5 B9c được ghi chưa chạy. [Sweep λ₂](../../../results/lambda2_sweep_summary.json) · [Đối chứng trainweights](../../../faithful_repro/independent_v20_trainweights_20261116/REPORT.md) · [Trạng thái R5](../../../faithful_repro/STATUS_R5.md)

## Tham số thực thi và đại lượng ghi log

| Tham số | Bài | Release `06f9ba3` và fork sweep `7eb302a` |
|---|---|---|
| t | Eq. 6–7 chia độ tương đồng nội mô thức cho t. Eq. 10 cũng dùng t cho độ tương đồng chéo mô thức. | `CL_HGCN` đặt `tau=0.5`, constructor `InterViewContrastiveLoss` được gọi với 0,5. `--cl_temperature` và `--inter_view_temperature` chỉ xuất hiện ở đường cấu hình, không nối vào hai loss này. Nhiệt độ predictor học được, khởi tạo 2,0 và kẹp [0,5; 5], là phép chia logits loại riêng. |
| λ₂ | Eq. 32 cộng λ₂ × Linter một lần. | Hai loss trả về đều chứa `args.inter_view_weight * inter_view_loss` rồi trainer cộng cả hai, hệ số hiệu dụng **2 × giá trị cờ**. Trong tổng loss mặc định, release nhân tổng hai MSE tái dựng với 0,15, fork sweep dùng 1,0. Cả hai có loss tồn tại và regularization riêng. |
| wₖ | Eq. 34 nêu effective-number. 2(a) mô tả đều, 2(b) đổi giữa ba chiến lược. | Criterion ghi đè bằng buffer effective-number β=0,99999, từ số lượng scalar cố định [367,157,293,681]. Mảng `args.class_weights` tính/hiển thị ở parser không đi vào criterion. Type loss dùng CE áp lên xác suất loại với label smoothing 0,1; tồn tại dùng focal. Chưa biết nguồn đếm và chuẩn hóa riêng của ba chiến lược khi vẽ hình. |

Đối chiếu sai phân trên log first forward cho cả ba lượt có recover **1,0855** và recon **1,4608** như nhau đến bốn chữ số. Mỗi nhánh CL tăng **6,045** trên một đơn vị cờ, tổng loss tăng **12,09025**. Điều này xác nhận λ₂ đã tới loss lịch sử, với hệ số gấp đôi. Cột log `Inter-view (est)` luôn dùng **0,3/1,3 nhân tổng hai CL**, kể cả khi cờ là 0,1 hay 0,5. Cột đó gồm cả phần intra và có độ dốc 2,790, nên không thể đọc nó như Linter chưa nhân hệ số hoặc phần Linter thực tế trong objective.

Fixture chạy đúng lớp criterion của hai Git commit trên hai cặp xác suất cố định. Đổi riêng `args.class_weights` giữa đều, nghịch đảo và căn nghịch đảo đều cho loss **1,376731**, cùng buffer **[0,780186; 1,821833; 0,976868; 0,421113]**. Khi đặt trực tiếp buffer trong fixture, ba loss lần lượt là **1,290316 / 1,376841 / 1,342980**. Đây là kiểm tra cờ cấu hình và đường tiêu thụ trọng số, không suy ra Top-1 precision hay thứ hạng chiến lược từ hai mẫu. [Mã kiểm](check_loss.py) · [Số liệu và SHA-256](loss.json)

Cần bảng precision từng fold dùng để vẽ 2(a,b), tập ô thực tế, ID split/seed, quy tắc trọng số và số lượng theo lớp, cùng mã hoặc preset xác định vị trí của t và số lần cộng Linter. Chỉ khi có bộ đó mới đối chiếu được ô đều nối hai panel và các chiến lược ở (b).

Tái chạy từ gốc repo, chỉ đọc log và chạy criterion trên fixture, không gọi trainer:

```powershell
.venv/Scripts/python -B paper_repro/evidence/figure2-v20/check_loss.py
```
