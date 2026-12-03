# Tái hiện DHGCMDA qua Hình 2–4

**Ngày 03/12/2026.** Trong Hình 4a, cả sáu biến thể HMDD v3.2 và ba trong sáu biến thể v2.0 có F1 cao hơn cận trên của một cách tính cụ thể. Kết quả này giúp thu hẹp các giao thức có thể sinh ra hình. Giao thức dùng cho Bảng 3 vẫn chưa xác định được. [Nghiệm thu Bảng 1–6](nghiem_thu_bang_1_den_6.md)

## Phép kiểm Hình 4a

Chép nhãn số ở đầu từng thanh trên trang 18 của PDF bản xuất bản, ảnh nhúng 1418 × 1291, xref 1847. Bên trái là v2.0, bên phải là v3.2. Trong mỗi nhóm, đọc từ trên xuống theo thứ tự của chú giải. SHA-256 của PDF là `da9ca17cbbd4659004adfdfd36f3a832a5abb2aad319107d13d1503f756ee42d`. [PDF bản xuất bản, trang 18](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=18)

Giả sử ở mỗi đơn vị đánh giá, F1 là trung bình điều hòa H(P,R) = 2PR/(P+R), với H(0,0) = 0. Nếu P, R và F1 công bố là trung bình trên cùng đơn vị và cùng trọng số không âm, có tổng bằng 1, tính lõm của H cho F1 trung bình ≤ H(P trung bình, R trung bình). Điều này bao gồm cả phép gộp một lần và trung bình nhiều cấp dùng cùng trọng số cho ba chỉ số. Để tính cận bảo thủ khi chỉ làm tròn ở bước công bố, tăng mỗi P, R lên 0,00005 và giảm F1 đi 0,00005. Bảng dưới ghi **F1 thấp nhất trừ cận trên**. Số dương loại được giả thuyết. Số âm chỉ có nghĩa là phép kiểm này chưa loại được giả thuyết. Phép so sánh dùng phân số chính xác trước khi định dạng số. [Bản chép 36 nhãn và mã kiểm](../paper_repro/evidence/figure4/check_harmonic.py)

| Biến thể | HMDD v2.0 | HMDD v3.2 |
|---|---:|---:|
| DHGCMDA | −0,00021144 | +0,00731134 |
| w/o CL | −0,00037300 | +0,00701134 |
| w/o HGCN | −0,00001574 | +0,00694343 |
| w/o AVF | +0,00037459 | +0,00709712 |
| w/o HGT | +0,00002557 | +0,00694448 |
| w/o DV | +0,00022217 | +0,00683103 |

Ví dụ, bản đầy đủ v3.2 in P = 0,6005, R = 0,5253 và F1 = 0,5678. Ngay cả sau khi nới làm tròn, cận trên chỉ bằng 0,56043866, dưới F1 thấp nhất 0,56775. Riêng tại v2.0, chênh lệch w/o HGT nhỏ và nhạy với giả định chỉ làm tròn một lần. Các cách dùng tập lớp khác nhau, trọng số khác nhau cho ba chỉ số, hoặc lấy F1 ở ngưỡng riêng cần dữ liệu chi tiết hơn để phân biệt. Phép kiểm không xác định tác giả đã dùng cách nào.

## Đối chiếu với bảng và các hình còn lại

- **Hình 4 và Bảng 3–4.** Trên v3.2, Hình 4a in F1 của mô hình đầy đủ là 0,5678, Bảng 3 ghi 0,8600. Hình 4b in F1 là 0,8768, Bảng 4 ghi 0,8674. Hình 4b trình bày AUC, AUPR và F1, nên không có P và R để áp dụng phép kiểm trên. Trên v2.0, precision của mô hình đầy đủ là 0,5642 ở Hình 4a và 0,5842 ở Bảng 3. Vì hai nguồn có các giá trị khác nhau, không thể lấy kết quả loại trừ ở hình để xác định công thức của bảng. [Hình và bảng trong bản xuất bản](https://pmc-oa-opendata.s3.amazonaws.com/PMC13169815.1/PMC13169815.1.pdf#page=16)
- **Hình 2.** Ở các bản mã đã kiểm, chỉ đổi tham số trọng số lớp trong cấu hình vẫn cho cùng loss trên fixture. Thay trực tiếp buffer của criterion cho ba loss khác nhau. Log cho thấy thay λ₂ tác động đến cả hai nhánh được cộng vào loss. Các lượt lưu trong fork chưa xác nhận được lưới precision theo điều kiện mô tả trong hình. [Log, mã kiểm và đối chiếu từng tham số](../paper_repro/evidence/figure2-v20/README.md)
- **Hình 3.** Trên bốn đồ thị đã kiểm, tám giá trị K yêu cầu cho cùng một ma trận incidence trong mỗi view của release. Fork cho tám ma trận khác nhau trong mỗi view. Tại K=11, F1 đọc từ hình vẫn cao hơn cận điều hòa ngay cả khi nới sai số đọc marker ±0,003. Đổi K trong trainer không giải quyết được câu hỏi về cách chấm. [Số liệu theo K và mã dựng đồ thị](../paper_repro/evidence/figure3-v20/README.md)

**Quyết định.** Giữ mức tái hiện một phần. Một lần huấn luyện khác có thể cho điểm gần hơn nhưng không thể phân biệt cách gộp chỉ từ độ gần đó. Dữ liệu phân biệt trực tiếp nhất cho Hình 4a là P, R, F1 trước khi gộp và trọng số cho cùng một biến thể v3.2. Nếu chỉ có một fold, có thể kiểm công thức trong fold ấy. Để kiểm cách gộp thành ba thanh công bố cần đủ các đơn vị tham gia trung bình hoặc thống kê đủ tương đương.

Từ gốc repo, chạy `.venv/Scripts/python -B paper_repro/evidence/figure4/check_harmonic.py` để tính lại 12 cận. Lệnh này dùng thư viện chuẩn Python 3.10 trở lên. Hai phép kiểm Hình 2 và Hình 3 ở các liên kết trên cần môi trường dự án và bản clone có lịch sử Git.

## Kiểm tiếp Hình 4a v3.2 bằng mẫu số của SPLD

Trong mã SPLD đã thu hồi, một fold có h lần đoán trúng trên n cặp mang tổng cộng t nhãn thật sẽ cho P = h/n và micro-R = h/t. Đầu ra thứ ba của mã là recall trung bình theo cặp. Hai phép kiểm dưới đây chỉ cần P và R để loại khả năng khớp chính xác. Khi tính dung sai cho cả ba ô, dùng giả thuyết bổ sung F1 = 2h/(n+t) trong từng fold rồi lấy trung bình đều. [Evaluator SPLD](../forensics/spld_recovered/SPLDHyperAWNTF/expriment.py)

**Gộp mọi cặp trước khi chấm.** Nếu các biến thể dùng cùng cặp và cùng nhãn, P/R luôn bằng t/n khi có ít nhất một lần trúng. Với sai số làm tròn ±0,00005 cho cả P và R, mô hình đầy đủ đòi t/n trong [1,14295232; 1,14336030], còn w/o HGCN đòi [1,15033012; 1,15076704]. Hai khoảng rời nhau. Riêng hai hàng này đã loại được giả thuyết gộp trên một tập chung cho toàn bộ panel, kể cả khi chưa biết tập đó có những ID nào. Lập luận về tỷ số cố định chỉ áp dụng khi gộp cặp trước.

**Chấm từng fold rồi lấy trung bình.** Với mỗi biến thể, cho phép chọn tùy ý một trong năm loại trên từng cặp. Tính sai lệch nhỏ nhất có thể đạt, đo bằng sai lệch tuyệt đối lớn nhất trong ba ô P/R/F1 so với số in. Năm fold SPLD seed 0 phủ đủ 8.735 cặp. Năm fold seed 1234 phủ 7.855 cặp chung của K*/T*. Hai phân hoạch này có cùng số cặp giữa các fold trong mỗi phân hoạch, nên tổng số trúng xác định P trung bình.

| Biến thể | Sai lệch nhỏ nhất trên SPLD seed 0 | Sai lệch nhỏ nhất trên fold K*/T* |
|---|---:|---:|
| DHGCMDA | 0,04238 | 0,04368 |
| w/o CL | 0,04046 | 0,04183 |
| w/o HGCN | 0,03782 | 0,03917 |
| w/o AVF | 0,04118 | 0,04252 |
| w/o HGT | 0,03828 | 0,03953 |
| w/o DV | 0,03751 | 0,03878 |

Để kiểm cận, bắt đầu bằng các cặp có đủ năm nhãn, vì mọi dự đoán đều trúng ở đó. Với mỗi tổng số trúng nguyên, xếp các lần trúng còn lại vào fold có t nhỏ nhất trước. Phân bổ này cho micro-R trung bình lớn nhất vì mỗi lần trúng đóng góp 1/(5t). Duyệt hết các tổng có thể cho cận dưới của sai lệch P/R. Mã kiểm dùng phân số chính xác và kiểm lại rằng tồn tại một phân bổ nguyên đạt đúng cận ấy trên **cả ba** chỉ số. Chẳng hạn, với DHGCMDA và SPLD seed 0, số trúng lần lượt là 1.747 / 369 / 1.747 / 1.747 / 5, cho P/R/F1 = 0,642816 / 0,482924 / 0,551512. Đây là phép dựng được phép dùng nhãn thật để tìm giới hạn toán học. Một đối chiếu độc lập bằng quy hoạch tuyến tính nguyên hỗn hợp trên số trúng của năm fold đã khớp cả 12 cực tiểu trong 10⁻⁷. [Mã kiểm và các phân bổ đạt cận](../paper_repro/evidence/figure4/check_spld.py)

**Điểm từ mô hình.** Chấm lại argmax theo ID từ mười tệp điểm lưu cho P/R/F1 của K* là 0,331381 / 0,246470 / 0,282683 và T* là 0,377594 / 0,280925 / 0,322160. Cả hai vượt sai lệch 0,1 ở cả ba ô so với hàng DHGCMDA của Hình 4a. Dung sai 0,1 vì vậy **khả thi về số học** trên hai phân hoạch, nhưng hai bộ dự đoán đã lưu chưa đạt. Đổi dự đoán trên cùng phân hoạch vẫn không thể làm P và micro-R cùng khớp bốn chữ số theo công thức này. Để phân biệt các cách giải thích còn lại, cần biết mẫu số recall và cách gộp thực tế của hình. Chạy lại từ gốc repo bằng `.venv/Scripts/python -B paper_repro/evidence/figure4/check_spld.py`. [Số đếm theo fold và số nhãn của từng cặp](../paper_repro/evidence/table3-v20-coverage/scorers.json)

## Đối chiếu bằng dự đoán ngoài tập huấn luyện trên đủ 8.735 cặp

**Một đối chứng dùng tần suất nhãn đạt dung sai 0,1 ở cả 18 ô của Hình 4a v3.2 khi giữ nguyên dự đoán cho cả sáu hàng.** Trong mỗi fold, đối chứng `product_laplace1` đếm loại liên kết theo miRNA, theo bệnh và trên toàn tập huấn luyện. Nó chọn loại có điểm cao nhất theo log(1 + số đếm miRNA) + log(1 + số đếm bệnh) − log(1 + số đếm toàn cục). Tính lại số đếm từ phần bù của các cặp test cho kết quả khớp cả năm tệp nguồn. Cùng một bộ dự đoán cho P = **0,631368**, micro-R = **0,469501**, F1 = **0,538514**. Sai lệch lớn nhất trong 18 ô là **0,092168**, ở precision của w/o DV. Do cả sáu hàng dùng cùng dự đoán, mọi chênh lệch giữa các biến thể của đối chứng đều bằng 0. Dung sai 0,1 đo được độ gần của từng ô nhưng tự nó không kiểm được tác động của việc bỏ một thành phần. [Công thức đối chứng](../faithful_repro/independent_v32_outer_refit_20261117/prior.py) · [Bản chép sáu hàng](../paper_repro/evidence/figure4/check_harmonic.py)

So với hàng **DHGCMDA đầy đủ** (0,6005 / 0,5253 / 0,5678), chấm cùng một quy tắc như phần trên. Mỗi seed dùng đủ 5 fold, mỗi fold có 1.747 cặp. Bảng ghi khoảng từ nhỏ nhất đến lớn nhất qua ba seed 1234, 42, 2025 của **sai lệch lớn nhất trong ba chỉ số**. Các đối chứng tần suất của kho outer-refit được tính một lần trên năm fold dùng chung cho các seed.

| Kho điểm | Phương pháp | Khoảng sai lệch | Số seed đạt cả ba ô |
|---|---|---:|---:|
| post-review | DHGCMDA `clean-multilabel` | 0,16209–0,17247 | 0/3 |
| post-review | `clean` | 0,29486–0,31644 | 0/3 |
| post-review | `simplified` | 0,12878–0,12997 | 0/3 |
| outer-refit | U1 cập nhật đồ thị | 0,13996–0,15391 | 0/3 |
| outer-refit | U1 cố định đồ thị | 0,11000–0,11854 | 0/3 |
| post-review | Logistic | 0,05193–0,05457 | 3/3 |
| post-review | Tần suất kết hợp miRNA và bệnh | 0,06452–0,07008 | 3/3 |
| post-review | SPLD | 0,06483–0,07349 | 3/3 |
| post-review | Tần suất toàn cục | 0,18506–0,18932 | 0/3 |
| outer-refit | Tần suất theo bệnh / theo miRNA | 0,04896 / 0,16655 | Đạt / ngoài dung sai |
| outer-refit | Tần suất kết hợp / toàn cục | 0,05580 / 0,18509 | Đạt / ngoài dung sai |

Ở U1 cố định seed 42, các số là 0,558443 / 0,415296 / 0,476330. Precision và F1 đều trong dung sai. Recall còn thiếu **0,010004** mới tới biên dưới 0,4253. Đây là mô tả hồi cứu trên các cấu hình và seed đã lưu. Các fold và seed dùng chung dữ liệu. Phép kiểm này không cho 15 lần thử độc lập và không xác lập thế nào là ablation tương ứng giữa U1 và bài.

Mã tái kiểm xác minh hash của tệp điểm và các gói dữ liệu, căn lại thứ tự năm kênh bằng tên, kiểm theo ID rằng mỗi cặp dương xuất hiện đúng một lần trên mỗi lượt năm fold. Đối với 30 tệp outer-refit, precision theo cặp và F1 điều hòa tính lại cũng khớp từng fold với any-hit và micro-F1 trong kết quả gốc. Mọi ứng viên mô hình đều có Top-1 duy nhất. Một cặp hòa điểm xuất hiện ở đối chứng tần suất kết hợp post-review seed 2025, được xử lý theo thứ tự sắp xếp của evaluator SPLD. Các cột trên hình vẫn chưa có scorer tác giả để đối chiếu. [Giao thức outer-refit](../faithful_repro/independent_v32_outer_refit_20261117/PROTOCOL.md) · [Gói post-review](../paper_repro/evidence/post-review/README.md)

**Quyết định nghiệm thu.** Giữ mức tái hiện một phần. Khi báo độ gần, ghi cả ba sai lệch và dung sai đã chọn. Khi đánh giá ablation, báo chênh lệch so với mô hình đầy đủ trên cùng ID và cùng cách chấm, đồng thời xác minh thành phần bị tắt. Trong trường hợp chỉ có các số tổng hợp của hình, chiều và độ lớn hiệu ứng của tác giả đọc được từ thanh, còn độ biến thiên theo fold vẫn chưa xác định. Lệnh `.venv/Scripts/python -B paper_repro/evidence/figure4/rescore_archives.py` in toàn bộ kết quả theo seed, cả các đối chứng và số trường hợp hòa điểm. [Mã tái kiểm](../paper_repro/evidence/figure4/rescore_archives.py)
