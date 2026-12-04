# Bảng 3 HMDD v3.2 · Kế hoạch kiểm chứng cách chấm một nhãn mỗi cặp

## Mốc đã lưu

Với đầy đủ nhãn thật ở mẫu số, 0/10.000 phân hoạch cặp ngẫu nhiên đạt cận macro-recall 0,8421. Cận lớn nhất quan sát là 0,82717774. Cận nhị thức một phía 95% cho xác suất đạt ngưỡng là 0,02995%, có điều kiện trên tensor và cơ chế chia cặp đã kiểm. Lệnh `python -B paper_repro/check_table3_partition_bound.py --random-splits` ở commit `3b5cd7f` tái tạo số liệu. SHA-256 của JSON chuẩn hóa xuống dòng LF là `ab2b813bb1d4200d2640ec3deada91e47f87054b4f29d5b70c0f6656f0cdd043`. [JSON của phép mô phỏng](../paper_repro/evidence/table3-v32/split-review/random-five-type-oracle.json)

## Câu hỏi kế tiếp

Khi mỗi cặp chỉ giữ **một nhãn thật**, mẫu số recall thay đổi. Phân tích cục bộ đã có một bộ đếm giả định cho cả ba số làm tròn đúng Bảng 3 khi tính macro-P và macro-R rồi lấy điều hòa trong từng fold. Cần xác minh độc lập khả năng này, đo lại khoảng cách với dự đoán K*/T* và đóng gói bằng chứng để người khác kiểm được từ nhánh Git.

| Thứ tự | Việc thực hiện | Điều kiện nghiệm thu |
|---|---|---|
| 1 | Đọc `audit_table3_scalar.py`, bảng đếm và mã chấm ở release đã khóa. Kiểm SHA-256 của nhãn, điểm và ID test. Kiểm cách chọn nhãn scalar, thứ tự kênh, tập lớp được chấm và xử lý lớp không có dự đoán. | Truy được mỗi mẫu test đến ID và đúng một nhãn. Đối chiếu phạm vi 7.855 cặp K*/T* và ghi riêng các phân hoạch đủ 8.735 cặp. |
| 2 | Dựng lại ma trận nhầm lẫn nguyên theo fold cho bộ đếm giả định và cho dự đoán K*/T*. Từ TP, support thật và số dự đoán từng loại, tính ba quy ước đã xét: P theo cặp và F1 điều hòa trong fold; macro-P/R và F1 điều hòa trong fold; trung bình F1 theo lớp. | Tổng hàng, tổng cột, đường chéo và số mẫu khớp. Hai cách tính cùng quy ước khớp đến 10⁻¹⁰ trước làm tròn. Kiểm riêng fixture có lớp không được dự đoán và fixture cho F1 khác nhau khi đổi thứ tự gộp. |
| 3 | So từng bộ P/R/F1 với 0,7915 / 0,9421 / 0,8600 theo hai tiêu chí riêng: làm tròn bốn chữ số và sai lệch tuyệt đối ≤ 0,1 ở cả ba ô. Với quy ước bị loại, kiểm lại bất đẳng thức, trọng số và phạm vi phân hoạch trước khi ghi kết luận. | Một bảng phân biệt rõ nghiệm toán học, kết quả mô hình đo được và kết luận chưa xác định. Lưu bảng đếm, mã kiểm và hash cần thiết, chạy lại từ checkout sạch rồi push. |

**Điểm dừng.** Nếu bộ đếm giả định khớp nhưng K*/T* vẫn hụt, chốt khả năng của công thức và giữ Bảng 3 ở mức tái hiện một phần. Nếu kiểm chéo sai, truy fold, lớp và mẫu số gây sai trước khi kết luận. Chỉ mở lại việc nhận diện giao thức tác giả khi có hiện vật công khai mới đủ phân biệt các quy ước, ưu tiên ID, nhãn và điểm một fold hoặc TP, support thật, số dự đoán từng loại và quy tắc gộp. Giai đoạn này dùng dữ liệu v3.2 đã lưu; huấn luyện thêm, HMDD v4.0 và cải tiến mô hình nằm ngoài kế hoạch.
