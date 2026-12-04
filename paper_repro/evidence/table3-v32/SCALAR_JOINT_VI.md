# Bảng 3 HMDD v3.2 · Kiểm đồng thời P, R và F1 khi mỗi cặp giữ một nhãn

Bảng 3 ghi **0,7915 / 0,9421 / 0,8600**. Trên chính năm fold K*/T*, hai định nghĩa precision cho hai kết luận khác nhau. Với P bằng tỷ lệ cặp đoán đúng như mã phát hành, **R cao nhất là 0,907218** khi P làm tròn thành 0,7915. Với P bằng trung bình precision theo loại, rồi lấy điều hòa của P/R trong từng fold, có một bộ dự đoán giả định cho **0,791458 / 0,942141 / 0,859979**. Bộ số này chứng minh tính khả thi của công thức. Điểm mô hình thật vẫn thấp hơn nhiều. [Bản chép Bảng 3](../../../_pdf_text/p28.txt) · [Kết quả chạy mã phát hành](release-metric-trace.json) · [Mã và phản ví dụ](../../audit_table3_scalar.py) · [Số liệu từng fold](scalar-joint.json)

## Điểm thực đo và ví dụ toán học

Mỗi fold có 1.571 cặp, tổng cộng 7.855 ID phân biệt. K* và T* khớp cả thứ tự ID qua đủ năm fold. Nhãn scalar đã lưu khớp kênh dương có ID cao nhất ở cả mười tệp. Lấy argmax năm kênh loại rồi chấm với nhãn này. Đây là cách áp công thức cho năm loại. Hàm Top-1 phát hành nguyên trạng bỏ các hàng điểm sáu cột.

| Dự đoán | P theo cặp | R theo loại | F1 điều hòa từng fold với P theo cặp | P theo loại | F1 điều hòa từng fold với P theo loại | F1 trung bình theo loại |
|---|---:|---:|---:|---:|---:|---:|
| K* thực đo | 0,27715 | 0,43216 | 0,33712 | 0,35207 | 0,38785 | 0,25967 |
| T* thực đo | 0,32438 | 0,45530 | 0,37869 | 0,37212 | 0,40929 | 0,29464 |
| Dự đoán dựng trên đúng các ID này | — | 0,94214 | — | 0,79146 | 0,85998 | 0,79755 |

Ở hàng cuối, các fold lần lượt có 160, 293, 307, 159 và 96 lỗi từ tissue, chuyển một phần sang epigenetics và phần còn lại sang genetics. Các cặp khác được gán đúng nhãn. Năm ma trận nhầm lẫn nguyên nằm trong JSON. Đã tính lại từng ma trận bằng phân số và chấm trực tiếp nhãn/dự đoán bằng scikit-learn. Các số đếm được dựng để thử tính khả thi sau khi biết đích công bố. Không có bằng chứng tác giả đã dùng các dự đoán hoặc công thức này.

## Cận khi P là tỷ lệ cặp đoán đúng

Gọi n là số cặp trong một fold, nₖ là số cặp mang nhãn scalar k, eₖ là số đoán sai của lớp đó. Khi có c loại hiện diện, mỗi lỗi của lớp k làm P giảm 1/n và R giảm 1/(c nₖ). Nếu C là số loại tối đa và ρ là tỷ lệ lớp lớn nhất trong bất kỳ fold nào, thì **1−R ≥ (1−P)/(Cρ)**. Bất đẳng thức giữ nguyên khi lấy trung bình các fold cùng trọng số cho P và R. Nó cũng đúng khi chỉ biết tỷ lệ tối đa các cặp *có thể* mang từng nhãn, vì gán một nhãn thật cho mỗi cặp chỉ làm support lớp nhỏ đi.

Trên K*/T*, để P làm tròn thành 0,7915 cần đoán đúng đúng **6.217/7.855** cặp. Dồn 1.638 lỗi vào các lớp có chi phí mất recall nhỏ nhất, cho đến khi hết sức chứa, đạt cực đại chính xác **15.899/17.525 = 0,907218…**. JSON lưu số đúng từng lớp đạt cận. Với cách giữ nhãn scalar khác bất kỳ nhưng phải giữ một nhãn thật của từng cặp, cận nới lỏng là **0,912205…**. Cả hai đều thấp hơn 0,94205, ngưỡng dưới để làm tròn thành 0,9421. Trên ba phân hoạch đủ 8.735 cặp của seed 1234, 42, 2025, cực đại chính xác theo thứ tự là **0,908284 / 0,908784 / 0,908852**. Hai phép chiếu bốn loại cũng có cận dưới mốc cần đạt trên mọi phân hoạch đã kiểm. Phép thứ nhất bỏ tissue rồi giữ các cặp còn ít nhất một loại. Phép thứ hai loại toàn bộ các cặp đã mang scalar tissue.

Đây là phép kiểm **khớp bốn chữ số**. Nếu dùng dung sai tuyệt đối 0,1 của nghiên cứu, ngay trên K*/T* bộ số đếm đạt trần nói trên cho **0,79147 / 0,90722 / 0,83974**, cả ba nằm trong dung sai. Các dự đoán thực đo ở bảng trên vẫn ngoài dung sai.

## Phân hoạch của tác giả còn chưa biết

Điều kiện cần cho P/R in trong bài là có ít nhất một fold mà một loại có thể chiếm ≥ **71,94%** cặp khi chấm năm loại, hoặc ≥ **89,93%** khi chấm bốn loại, đã tính biên làm tròn. Nếu lấy **toàn bộ 8.735 cặp của tensor cục bộ**, hoán vị ngẫu nhiên đều rồi chia năm phần bằng nhau, một fold cần ít nhất 1.257/1.747 cặp có thể mang cùng loại. Loại có support lớn nhất trên toàn tập chỉ có 3.997/8.735 cặp. Cộng các xác suất đuôi siêu bội theo fold và loại cho cận trên khoảng **9,49 × 10⁻¹³⁵**. Phép tính dùng số nguyên cho lấy mẫu không hoàn lại, cho phép các biến cố chồng lấn. Đây là cận cho một biến cố thành phần lớp dưới giả định chia ngẫu nhiên cụ thể. Nó không đo xác suất bài báo sai.

Chỉ biết năm fold có cùng kích thước thì vẫn chưa đủ loại trừ. Trên cùng 8.735 ID và đúng phân bố scalar thực, mã dựng năm fold đều 1.747 cặp nhưng tập trung từng loại vào các fold khác nhau. Chấm dự đoán giả định bằng hàm năm loại hiện có cho **0,791528 / 0,942079 / 0,859992**, làm tròn khớp cả ba số. Phản ví dụ này xác định giới hạn của lập luận dựa vào kích thước fold.

## Nếu cả P, R và F1 đều là trung bình theo loại

Cách chấm macro thông thường tính F1 riêng cho mỗi loại rồi trung bình. Với cùng tập lớp, cùng trọng số fold cho ba chỉ số, tối đa năm loại, một nhãn thật và một dự đoán trên mỗi cặp, cách này **cũng loại được bằng bất đẳng thức**, độc lập phân hoạch. Quy ước lớp không có dự đoán cho precision bằng 0. Gọi P, R, F là các trung bình qua fold và lớp, p, r là precision và recall của từng lớp, H là trung bình điều hòa. Dùng quy ước hạng tử 0/0 đóng góp 0. Đồng nhất thức sau lượng hóa phần chênh do thứ tự lấy trung bình:

$$H(P,R)-F=\frac{2}{(P+R)^2}\,\mathbb{E}\left[\frac{(R p-P r)^2}{p+r}\right].$$

Mỗi fold có ít nhất một lớp với số dự đoán không vượt support thật, vì tổng số dự đoán bằng tổng support (hoặc nhỏ hơn nếu loại lớp không hiện diện). Lớp này có p ≥ r. Nếu R > P, riêng lớp đó đóng góp hạng tử ít nhất (R−P)²r²/2 bên trong kỳ vọng. Trọng số của lớp trong fold ít nhất 1/C. Recall trung bình qua các fold của lớp được chọn ít nhất 1−C(1−R), vì tổng thiếu recall của mọi lớp bao gồm phần thiếu của lớp đó. Bình phương rồi dùng tính lồi cho:

$$H(P,R)-F\ \geq\ \frac{1}{C}\left(\frac{R-P}{R+P}\right)^2\max(0,1-C(1-R))^2.$$

Dùng các biên làm tròn thuận lợi nhất cho cả ba số, cận trên của F là **0,85954860** với năm loại và **0,85919708** với bốn loại. Cả hai thấp hơn **0,85995**. Điều này giải thích vì sao hàng ví dụ đạt đúng F1 in trong bài khi điều hòa macro-P/R trong từng fold, nhưng chỉ có F1 trung bình theo loại là 0,79755. Trong mã phát hành, hàm Top-1 dùng P theo cặp. Hàm multiclass phụ có tính macro-P và macro-R nhưng gọi riêng hàm macro-F1 của scikit-learn. Trace lần trước đã kiểm các trường multiclass phụ không đi vào kết quả Top-1 của entrypoint. Hai đường mã đã truy đều thiếu bằng chứng cho công thức khớp trong ví dụ. [Mã chấm phát hành](../../../faithful_repro/independent_v20_release_20261116/pinned_release/Calculate_Metrics.py) · [Mã kiểm đường ghi kết quả](../../trace_table3_metrics.py)

**Kết luận nghiệm thu.** Chỉ thay nhãn đa loại bằng một nhãn scalar trên các fold hiện có chưa giải thích được Bảng 3. Công thức còn khả thi trên chính các fold đó là macro-P, macro-R, điều hòa hai giá trị trong fold rồi mới lấy trung bình. Đổi công thức chấm vẫn cho recall thực đo 0,43216 ở K* và 0,45530 ở T*. Chưa xác định được scorer của lần công bố. Để phân biệt các cách tính từ hiện vật một fold, cần số đúng theo lớp, support thật **và số dự đoán theo lớp**, cùng quy tắc gộp F1. Chạy lại kiểm toán từ gốc repo bằng `.venv/Scripts/python -B paper_repro/audit_table3_scalar.py`.
