# Bảng 3 khi gộp dự đoán trước khi chấm

Giữ nguyên cặp, nhãn scalar và dự đoán Top-1. Cộng năm ma trận nhầm lẫn rồi tính lại ba scorer scalar của lượt trước. Với P theo cặp, macro-R và F1 điều hòa, C1 v2.0 đạt **0,51402 / 0,59625 / 0,55209**; K* v3.2 đạt **0,27715 / 0,43230 / 0,33776**; T* đạt **0,32438 / 0,45574 / 0,37900**. Trên cả ba scorer, chênh tuyệt đối lớn nhất giữa gộp trước và chấm từng fold là 0,004875 với C1, 0,000734 với K* và 0,000445 với T*. Đã kiểm các ô gộp trực tiếp trên điểm từng ID bằng scikit-learn, sai số dưới 1e-12.

- Trên đúng 1.498 cặp, nếu P bằng tỷ lệ đúng gộp thì không có số nguyên nào trong khoảng 1.498 × [0,58415; 0,58425]. Đổi dự đoán cũng không thể làm P gộp làm tròn thành 0,5842 với mẫu số này.
- Trên đúng 7.855 cặp v3.2 của K*/T*, chỉ 6.217 lần trúng cho P làm tròn thành 0,7915. Với support scalar đã lưu giữ cố định, macro-R cao nhất khi dồn 1.638 lỗi vào các lớp có support lớn nhất. Mỗi lỗi ở lớp có support n làm mất 1/(5n) macro-R. Cận đạt được là 0,906427, dưới biên làm tròn 0,94205 nhưng vẫn trên ngưỡng dung sai 0,8421.
- Với F1 bằng điều hòa của cùng P/R gộp, tính đơn điệu và biên làm tròn cho F1 v2.0 từ 0,608078 đến 0,608178, còn v3.2 từ 0,860208 đến 0,860309. Cả hai khoảng đều tách khỏi khoảng làm tròn của F1 công bố. Điều kiện này độc lập với số cặp. F1 tính riêng theo lớp hoặc fold phải kiểm theo quy tắc riêng.

Giữ quyết định tái hiện một phần. Gộp trước vẫn cho cả ba scorer C1 trong dung sai và cả ba scorer của mỗi bộ điểm K*/T* ngoài dung sai đồng thời. Cận về số lần trúng chỉ áp dụng cho P theo cặp và quần thể đã nêu. Chưa có căn cứ chọn cách gộp của tác giả hoặc mở huấn luyện mới từ giả thuyết này.

Chạy từ gốc checkout bằng `.venv/Scripts/python -B paper_repro/check_pooled_table3.py`. [Kết quả dạng phân số và ma trận gộp](pooled.json) · [Đối chiếu chấm từng fold](scorers.md)
