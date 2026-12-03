# Bảng 3 HMDD v3.2 · Quyết định sau hai fold dùng trọng số theo fit

Fold 1 đạt P/R/F1 0,41718 / 0,54917 / 0,47416. Fold 2 đạt 0,47590 / 0,53543 / 0,50391. Hai fold đều chạy 650 bước AdamW, mỗi fold có 1.141 ID test, tổng cộng 2.282 cặp phân biệt. Đối chiếu độc lập bằng argmax các cột loại và tính TP/support từng lớp từ hai tệp điểm cho cận macro-recall trung bình năm fold bằng (0,5491668461 + 0,5354291943 + 3) / 5 = 0,8169192081. Khoảng cách tối thiểu tới 0,9421 là 0,1251807919. Cận vẫn thấp hơn 0,84205 khi tính cả biên làm tròn.

Dừng các fold còn lại của cấu hình C1 bốn loại, nhãn scalar, trọng số tính theo số đếm fit và khởi tạo ghép từng fold đã khóa. Chênh lệch với ngưỡng do recall quyết định. Các khoảng còn khả thi của P và F1 vẫn giao với dung sai. Đây là cận của một giao thức cụ thể trên SPLD v3.2. Trạng thái Python, NumPy và Torch sau fold 1 khớp với checkpoint dùng khởi tạo fold 2 đã lưu. Fold 2 được chấm từ lần chạy ghép trước đó. Việc xác nhận chạy tuần tự từng byte và xác định scorer của lượt công bố vẫn là hai câu hỏi riêng.

[Giao thức khóa trước](../../split-review/fit-fold1-protocol.md) · [Số đo và cận](paired-bound.json) · [Điểm fold 1](fold1.npz) · [Điểm fold 2](../fit-weights/fold2.npz)
