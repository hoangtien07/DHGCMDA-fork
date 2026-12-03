# Hình 3 HMDD v2.0 — K và Top-1

**Tái lập được đường từ log fork, còn thiếu bằng chứng để tái lập đường công bố.** K thực sự thay đổi bốn siêu đồ thị HGCN ở mã fork của lượt sweep. Trong bản phát hành, truyền K qua cấu hình vẫn cho K=13. Hai mã cùng dùng khoảng cách Euclid và tính nút trung tâm vào K. Phương pháp trong bài dùng cosine và thêm nút trung tâm vào K lân cận. Riêng bộ ba chỉ số ở K=11 của Hình 3(b) loại trừ công thức F1 của fork nếu áp dụng trên cùng P, R và cùng trọng số gộp fold.

## Điểm đọc từ bản cuối và từ log

Đọc tâm marker ở ảnh nhúng 1418 × 485, xref 1803 của trang 16 PDF PMC bản cuối. Trong ảnh lấy y=8 và y=443 làm biên, trục (a) 1,00 đến 0,90 và trục (b) 1,00 đến 0,45. Sai số đọc bảo thủ khoảng ±0,001 cho (a) và ±0,003 cho (b), đây là sai số số hóa. SHA-256 PDF `da9ca17cbbd4659004adfdfd36f3a832a5abb2aad319107d13d1503f756ee42d`. [PDF bản cuối](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=16)

| K | Hình (a) AUC / AUPR / F1 | Hình (b) Top-1 P / R / F1 | Fork Top-1 P / R / F1 |
|---:|---|---|---|
| 1 | .974 / .969 / .928 | .503 / .601 / .547 | — |
| 3 | .975 / .969 / .932 | .508 / .605 / .551 | .5701 / .6167 / .5924 |
| 5 | .976 / .971 / .934 | .521 / .601 / .558 | .5664 / .6199 / .5918 |
| 7 | .976 / .968 / .933 | .521 / .601 / .558 | .5627 / .6224 / .5909 |
| 9 | .975 / .968 / .934 | .532 / .616 / .571 | .5351 / .6057 / .5677 |
| 11 | .975 / .969 / .933 | .525 / .609 / .597 | .5269 / .6052 / .5633 |
| 13 | .976 / .969 / .937 | .585 / .634 / .614 | .5373 / .5969 / .5655 |
| 15 | .977 / .971 / .936 | .575 / .626 / .603 | .5194 / .5863 / .5506 |

Đọc lại bảy log bằng `parse_metrics.parse_log` cho đúng bảy JSON từng K và JSON tổng hợp. Đối chiếu riêng block `Average binary metrics across folds` cho đúng cả AUC/AUPR/F1 nhị phân ở độ chính xác ghi log. Fork có F1 Top-1 cao nhất tại K=3 trong bảy K đã chạy. Từ K=3 đến K=13, F1 Top-1 của hình tăng khoảng 0,063, của fork giảm 0,0269. Sweep thiếu K=1. Seed 42 và 7 chỉ có xác minh riêng tại K=7. Nhật ký R5 ghi B9b chưa chạy. [Tổng hợp sweep](../../../results/k_sweep_seed1_summary.json) · [Tổng hợp thêm seed](../../../results/multiseed_best_summary.json) · [Trạng thái R5](../../../faithful_repro/STATUS_R5.md)

## K đi vào phép tính nào

- **Bản phát hành `06f9ba3`.** `main_experiments_hetero1.py:704–721` truyền bốn literal `[13]` trong nhánh dual-view, bất kể `args.K_neigs`. `hypergraph_construct_KNN.py:102–146` chọn K vị trí theo Euclid float32 và ép có tâm, thành 13 đỉnh mỗi siêu cạnh, tức 12 đỉnh khác tâm. Nhánh dự phòng dùng KNN cố định cho view 1 và K-means cho view 2. Split theo cặp dùng seed NumPy 0 tại `prepareData.py:271`.
- **Sweep fork.** `run_k_sweep.ps1` chạy K=7–15 bước 2, `run_combo_a.ps1` bổ sung K=3,5. Tại các commit lưu sweep `07fd964`, `17dd84b`, bốn điểm gọi ở `main_experiments_hetero1.py:817–834` truyền `args.K_neigs`. Năm fold trong cả bảy log đều xác nhận dựng đủ hai view mỗi trục và đọc cache split seed 1. Seed 1 điều khiển cả chia cặp lẫn khởi tạo. Cấu hình CPU, 650 epoch, bốn head. Các view KNN ghép ma trận association scalar đầy đủ với M_GSM, M_FSM, D_SSM2 và D_SSM1. Các tệp đầu vào khớp theo byte giữa commit release và sweep. M_GSM là GIP của dữ liệu nhị phân đầy đủ theo đối chiếu lineage trước. Trong model, cả hai nhánh HGCN của mỗi trục nhận đặc trưng view 1, với hai ma trận G riêng tính từ hai view. Log “Hypergraph updated” mỗi 5 epoch trong sweep tương ứng với tạo lại `hetero_data` từ similarity tái dựng. Bốn G của HGCN được giữ từ đầu fold. [Mã nguồn release tại commit đã kiểm](https://github.com/hoangtien07/DHGCMDA-fork/blob/06f9ba3/main_experiments_hetero1.py)
- **Phép kiểm mới chỉ dựng incidence.** Trích đối số K trực tiếp từ AST trainer ở hai commit, chạy hàm KNN nguyên bản trên cả bốn đầu vào ghép. Đổi K cấu hình từ 1 đến 15 giữ nguyên hash incidence ở release, còn fork cho tám hash khác nhau ở mỗi view. Tại K=13, hai bản khớp incidence từng byte, mỗi view miRNA có 6.435 incidence và mỗi view bệnh có 4.979. Trên cùng đầu vào và giữ cùng 13 đỉnh mỗi siêu cạnh, đổi Euclid sang cosine cho Jaccard trung bình theo siêu cạnh khoảng **0,420–0,511** qua bốn view. Dùng cosine với 14 đỉnh như mô tả trong bài tại K=13 cho **0,424–0,511**. Khác biệt tập hàng xóm vẫn lớn khi giữ cùng số đỉnh. Phép kiểm chỉ đo membership đầu vào, chưa đo tác động lên chỉ số. [Mã kiểm](check_graph.py) · [Hash và số đo](graphs.json)

## Khác biệt scorer đã kiểm được

Fork `Calculate_Metrics.py:263–369` lấy argmax loại trên cặp dương scalar, tính P bằng tỷ lệ đúng, R macro trên các lớp xuất hiện rồi lấy F1 điều hòa. Trainer lấy trung bình qua năm lượt âm và năm fold. Nhị phân dùng điểm tồn tại và PR-AUC hình thang trên các mẫu 1:1 theo cặp. Hình cuối chỉ ghi “Mean score (5-fold)” và tên chỉ số. Chưa có từng mẫu, split, seed hay scorer gốc của Hình 3.

Tại **K=11**, marker hình cho P ≈ 0,525, R ≈ 0,609 và F1 ≈ 0,597. Điều hòa của P và R khoảng **0,564**. Trung bình F1 điều hòa từng fold cũng không thể vượt điều hòa của trung bình P và R khi dùng cùng mẫu và trọng số, vì trung bình điều hòa là hàm lõm. Ngay cả khi nâng P/R mỗi giá trị lên 0,003 và hạ F1 đi 0,003, cận trên vẫn chỉ khoảng **0,567** trong khi cận dưới của F1 đọc hình là **0,594**. Do đó phải giải thích ít nhất một khác biệt về định nghĩa, tập mẫu, cách gộp hoặc giá trị đã vẽ. Chỉ sửa K hoặc đổi builder không giải thích được bất nhất này. Hiện vật cần tiếp theo là bảng P/R/F1 từng fold dùng vẽ Hình 3, nhất là K=11, kèm scorer và commit/cấu hình tạo đồ thị thực tế.

Tái chạy phép kiểm ở gốc repo bằng PowerShell. Lệnh chỉ in JSON và không gọi mô hình:

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
.venv/Scripts/python -B paper_repro/evidence/figure3-v20/check_graph.py
```
