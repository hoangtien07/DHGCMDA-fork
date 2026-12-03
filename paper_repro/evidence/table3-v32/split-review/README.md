# Quyết định sau fold 2 · Bảng 3

**Chấm lại hiện vật.** Hai tệp điểm fold 2 khớp SHA-256, có cùng 1.141 ID và cùng bốn hash đầu fold. Chấm từ argmax bằng ma trận nhầm lẫn cho lại đúng các số đã báo. Với nhánh trọng số theo fit, nếu giữ kết quả fold 2, cận recall trung bình năm fold là 0,90709. Bốn fold còn lại phải đạt trung bình ít nhất 0,91877 để vào dung sai. Một phản ví dụ giữ điểm fold 2, cho fold 1 sai 21 cặp của lớp đông nhất và ba fold khác đúng hoàn toàn, cho P/R/F1 giả định 0,891499 / 0,905376 / 0,898082. Vì vậy dừng phép thử cơ chế sau một fold là đúng giao thức, còn loại cấu hình trong dung sai từ riêng fold đó sẽ là sai. [Số liệu](results.json)

**Có đáng tìm seed chia fold trên dữ liệu đa nhãn?** Cho biết nhãn thật và cho phép mô hình dùng bất kỳ dự đoán Top-1 nào. Với từng kiểu tổ hợp nhãn trong từng fold, chọn loại đúng có support nhỏ nhất cho phần thưởng recall lớn nhất. Cặp chứa mọi loại buộc phải trúng. Với các cặp còn lại, xếp các lần trúng theo phần thưởng trên mỗi đơn vị precision rồi cấp tới ngân sách P = 0,89155. Cho phép cấp một phần ở ngưỡng cuối tạo cận trên. Lấy mẫu số lượng của từng tổ hợp bằng phân phối siêu bội đa biến đúng với hoán vị đều các ID. Đã so với một quy hoạch tuyến tính phân bổ trực tiếp vào lớp dự đoán trên phân hoạch đầu và cuối mỗi kịch bản.

| Cách giữ lớp | Số cặp | Trung vị cận R | Cận R lớn nhất | Số lần cận ≥ 0,84205 |
|---|---:|---:|---:|---:|
| Đủ năm loại | 8.735 | 0,78007 | 0,78235 | 0/10.000 |
| Bỏ tissue | 6.342 | 0,83639 | 0,83838 | 0/10.000 |
| Bỏ target | 6.438 | 0,84543 | 0,84733 | 10.000/10.000 |

Khoảng Clopper–Pearson hai phía có hiệu chỉnh Bonferroni cho ba kịch bản cho giới hạn trên 0,04787% đối với xác suất cận vượt hoặc bằng ngưỡng ở từng hàng đầu, dưới đúng giả định lấy mẫu. Cận vượt ngưỡng chỉ để ngỏ khả năng. Ở kịch bản bỏ target, nghiên cứu trước đã dựng được dự đoán nguyên đạt cả ba chỉ số trong dung sai trên hai bộ chia cụ thể. Bảng 2 vẫn liệt kê target. Chưa có hiện vật xác định tác giả bỏ loại này. [Giao thức đã khóa](protocol.md) · [Phép dựng trước đó](../scalar-four/README.md)

**Đối chứng v2.0.** Trên cùng 1.340 dự đoán C1, ba cách tính scalar đều đưa cả ba chỉ số vào dung sai 0,1. Theo thứ tự P/R/F1, scorer release đạt 0,50896 / 0,60245 / 0,55145. Dùng macro-P và lấy điều hòa với macro-R trong từng fold cho 0,51834 / 0,60245 / 0,55714. Lấy F1 riêng từng lớp rồi trung bình cho 0,51834 / 0,60245 / 0,51119. Vậy việc chấm v2.0 gần số công bố ở dung sai này chưa phân biệt được scorer. Đây là phép kiểm bổ sung sau phần đăng ký trước. [Kết quả từng fold](v20-scorers.json)

C1 đoán đúng 682 cặp. Nếu giữ toàn bộ dự đoán và nhãn scalar trên các cặp đã chấm, rồi cho đúng cả 158 cặp thiếu, số trúng tối đa là 840. Ngay khi phân bổ các lần trúng thuận lợi nhất vào hai fold 299 cặp trước ba fold 300 cặp, P theo cặp trung bình vẫn chỉ đạt 0,56133. Muốn làm tròn thành 0,5842 cần ít nhất 875 lần trúng, tức ít nhất 35 dự đoán cũ phải chuyển sai thành đúng. Thay split rồi huấn luyện lại có thể đổi các dự đoán đó. Kho v2.0 đã có lượt thích nghi R4 chạy năm fold kích thước 300/300/300/299/299, đồng thời thay loss, graph và validation, nên không thể quy chênh lệch riêng cho split. [Lượt R4 lưu trong repo](../../../../faithful_repro/results_r4/v2.0_type_none_s1234.json)

**Quyết định.** Dừng tìm seed để giải thích Bảng 3 bằng hai cách chấm đa nhãn đầu. Giữ giả thuyết scalar tách biệt. Phép kiểm tiếp theo dùng trọng số fit riêng cho fold 1 ở cùng cấu hình, với ngưỡng và điều kiện sử dụng fold 2 ghi trước khi mở kết quả. Tái chạy review bằng `.venv/Scripts/python -B paper_repro/review_table3_splits.py`; hai đầu ra đã lặp lại cùng SHA-256.
