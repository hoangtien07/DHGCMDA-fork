# Trọng số theo số đếm tập fit trên HMDD v3.2

Hai nhánh dùng cùng 1.141 ID test của fold 2, cùng trạng thái đầu fold và 650 bước AdamW. Thay số đếm v2.0 trong trọng số của type loss bằng số đếm trên 4.564 cặp fit v3.2 cho kết quả sau.

| Trọng số | P theo cặp | Macro-recall | F1 | Cặp đúng |
|---|---:|---:|---:|---:|
| Đối chứng logits, số đếm release | 0,65557 | 0,45554 | 0,53755 | 748 |
| Logits, số đếm fit | 0,47590 | 0,53543 | 0,50391 | 543 |

Số đúng theo loại thay đổi từ 145 lên 181 với circulation, từ 10 lên 18 với epigenetics, từ 571 xuống 222 với target và từ 22 lên 122 với genetics. Trong 609 cặp đổi dự đoán, 156 cặp chuyển sai thành đúng, 361 cặp chuyển đúng thành sai và 92 cặp đổi giữa hai loại đều sai. Recall tính trung bình đều bốn loại tăng 0,07989, trong khi số cặp đúng giảm 205.

Đã dừng sau fold 2 theo giao thức. Đây là phép đối chiếu cơ chế trên một fold đã xem với ma trận graph đầy đủ của release. Fold này dùng trạng thái RNG từ lượt đối chứng sau fold 1. Dữ liệu hiện có chưa xác định trung bình CV của cấu hình trọng số mới hoặc cách tác giả tính Bảng 3. [Giao thức](../fit-weights-protocol.md) · [Kết quả ghép cặp](paired.json) · [Ma trận nhầm lẫn và hash](fold2.json)
