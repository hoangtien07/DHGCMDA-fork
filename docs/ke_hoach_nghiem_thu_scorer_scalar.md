# Bảng 3 HMDD v3.2 · Kế hoạch kiểm chứng cách chấm một nhãn mỗi cặp

## Kết quả nghiệm thu

K* và T* cùng chấm 5 × 1.571 cặp với đúng thứ tự ID trong mỗi fold. Nhãn scalar lưu trùng kênh dương cuối theo thứ tự circulation, epigenetics, target, genetics, tissue. Bỏ kênh tồn tại trước khi lấy argmax trên năm loại. Đây là phép chấm thích nghi cho năm loại. Ba phân hoạch đủ 8.735 cặp được kiểm riêng. Mỗi fold dùng support thật của chính fold đó. Tất cả năm loại đều hiện diện; precision của lớp không được dự đoán bằng 0.

| Dự đoán | P theo cặp | Macro-P | Macro-R | F1 điều hòa P cặp/R | F1 điều hòa macro-P/R | F1 trung bình theo lớp |
|---|---:|---:|---:|---:|---:|---:|
| K* | 0,27715 | 0,35207 | 0,43216 | 0,33712 | 0,38785 | 0,25967 |
| T* | 0,32438 | 0,37212 | 0,45530 | 0,37869 | 0,40929 | 0,29464 |
| Bộ đếm dựng trên đúng fold K* | 0,87078 | 0,79146 | 0,94214 | 0,90477 | 0,85998 | 0,79755 |

**Đối chiếu cả ba ô.** Với K* và T*, cả ba quy ước đều ngoài dung sai 0,1 ở recall. Với bộ đếm dựng, cả ba quy ước đều trong dung sai ở cả ba ô; chỉ macro-P/R rồi điều hòa trong fold khớp cả ba số công bố khi làm tròn bốn chữ số. Mỗi cột trên lấy trung bình đều năm fold sau khi tính chỉ số trong fold. Ví dụ dựng dùng nhãn test và đích công bố. Nó chứng minh công thức có nghiệm, còn cách chấm thật của tác giả chưa xác định.

Nếu P là tỷ lệ cặp đúng và phải làm tròn thành 0,7915, trên 7.855 cặp chỉ có 6.217 lần trúng phù hợp. Dồn lỗi vào các lớp có support lớn nhất cho cận recall 0,907218, thấp hơn 0,94205. Cận này phụ thuộc phân hoạch. Nếu cả ba chỉ số đều tính theo lớp rồi lấy trung bình với cùng trọng số fold, tối đa năm lớp scalar, cận F1 sau khi xét biên làm tròn của P/R là 0,859549, dưới 0,85995. [Lập luận và điều kiện của bất đẳng thức](../paper_repro/evidence/table3-v32/SCALAR_JOINT_VI.md)

Từ gốc checkout sạch, chạy `python -B paper_repro/audit_table3_scalar.py --verify`. Lệnh kiểm SHA-256 đầu vào, tái dựng toàn bộ ma trận nhầm lẫn, so với cách chấm từ nhãn và dự đoán, rồi đối chiếu các số đã lưu. Hai fixture kiểm lớp không được dự đoán và việc lấy điều hòa trước/sau khi gộp fold. SHA-256 của JSON sau chuẩn hóa LF là `6975872d109a3c50c05e875854b5e8690d4f23f9c7ac54103bdcaeafab0dbf74`. [Ma trận, cận và hash đầu vào](../paper_repro/evidence/table3-v32/scalar-joint.json)

## Mốc đã lưu

**Kiểm điều kiện mở lại, 04/12/2026.** `git ls-remote --heads --tags` của [kho tác giả](https://github.com/CDMBlab/DHGCMDA) trả về duy nhất `refs/heads/main` ở `06f9ba3eed92e334d9a2b8003fc06d83596e5614`. Các API công khai releases, issues và pulls đều trả về HTTP 200 với danh sách rỗng. Trên [trang bài báo](https://link.springer.com/article/10.1186/s12859-026-06436-w), chưa tìm thấy liên kết mới đến ID, nhãn, điểm hoặc bộ đếm theo lớp của fold Bảng 3. Trang PMC yêu cầu CAPTCHA trong lượt kiểm này. Giữ nguyên kết luận tái hiện một phần và điểm dừng đã chốt.

Với đầy đủ nhãn thật ở mẫu số, 0/10.000 phân hoạch cặp ngẫu nhiên đạt cận macro-recall 0,8421. Cận lớn nhất quan sát là 0,82717774. Cận nhị thức một phía 95% cho xác suất đạt ngưỡng là 0,02995%, có điều kiện trên tensor và cơ chế chia cặp đã kiểm. Lệnh `python -B paper_repro/check_table3_partition_bound.py --random-splits` ở commit `3b5cd7f` tái tạo số liệu. SHA-256 của JSON chuẩn hóa xuống dòng LF là `ab2b813bb1d4200d2640ec3deada91e47f87054b4f29d5b70c0f6656f0cdd043`. [JSON của phép mô phỏng](../paper_repro/evidence/table3-v32/split-review/random-five-type-oracle.json)

## Câu hỏi kế tiếp

Khi mỗi cặp chỉ giữ **một nhãn thật**, mẫu số recall thay đổi. Phân tích cục bộ đã có một bộ đếm giả định cho cả ba số làm tròn đúng Bảng 3 khi tính macro-P và macro-R rồi lấy điều hòa trong từng fold. Cần xác minh độc lập khả năng này, đo lại khoảng cách với dự đoán K*/T* và đóng gói bằng chứng để người khác kiểm được từ nhánh Git.

| Thứ tự | Việc thực hiện | Điều kiện nghiệm thu |
|---|---|---|
| 1 | Đọc `audit_table3_scalar.py`, bảng đếm và mã chấm ở release đã khóa. Kiểm SHA-256 của nhãn, điểm và ID test. Kiểm cách chọn nhãn scalar, thứ tự kênh, tập lớp được chấm và xử lý lớp không có dự đoán. | Truy được mỗi mẫu test đến ID và đúng một nhãn. Đối chiếu phạm vi 7.855 cặp K*/T* và ghi riêng các phân hoạch đủ 8.735 cặp. |
| 2 | Dựng lại ma trận nhầm lẫn nguyên theo fold cho bộ đếm giả định và cho dự đoán K*/T*. Từ TP, support thật và số dự đoán từng loại, tính ba quy ước đã xét: P theo cặp và F1 điều hòa trong fold; macro-P/R và F1 điều hòa trong fold; trung bình F1 theo lớp. | Tổng hàng, tổng cột, đường chéo và số mẫu khớp. Hai cách tính cùng quy ước khớp đến 10⁻¹⁰ trước làm tròn. Kiểm riêng fixture có lớp không được dự đoán và fixture cho F1 khác nhau khi đổi thứ tự gộp. |
| 3 | So từng bộ P/R/F1 với 0,7915 / 0,9421 / 0,8600 theo hai tiêu chí riêng: làm tròn bốn chữ số và sai lệch tuyệt đối ≤ 0,1 ở cả ba ô. Với quy ước bị loại, kiểm lại bất đẳng thức, trọng số và phạm vi phân hoạch trước khi ghi kết luận. | Một bảng phân biệt rõ nghiệm toán học, kết quả mô hình đo được và kết luận chưa xác định. Lưu bảng đếm, mã kiểm và hash cần thiết, chạy lại từ checkout sạch rồi push. |

**Điểm dừng.** Nếu bộ đếm giả định khớp nhưng K*/T* vẫn hụt, chốt khả năng của công thức và giữ Bảng 3 ở mức tái hiện một phần. Nếu kiểm chéo sai, truy fold, lớp và mẫu số gây sai trước khi kết luận. Chỉ mở lại việc nhận diện giao thức tác giả khi có hiện vật công khai mới đủ phân biệt các quy ước, ưu tiên ID, nhãn và điểm một fold hoặc TP, support thật, số dự đoán từng loại và quy tắc gộp. Giai đoạn này dùng dữ liệu v3.2 đã lưu; huấn luyện thêm, HMDD v4.0 và cải tiến mô hình nằm ngoài kế hoạch.
