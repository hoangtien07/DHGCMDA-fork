# Đối chiếu PMID của hai ca bệnh HMDD v2.0

Đã định vị 25 bản ghi PubMed ứng với 13 PMID ở Bảng 5 và 12 PMID ở Bảng 6. Năm dòng còn lại ghi “unconfirmed” trong bảng. Đối chiếu ban đầu dùng tiêu đề và tóm tắt. Những dòng đã kiểm thêm bằng toàn văn hoặc phụ lục có dẫn nguồn cụ thể. Cột cuối ghi điều có thể đọc được từ bản ghi. Nhận định về cơ chế cụ thể cần đúng miRNA, bệnh và loại bằng chứng. Chỉ đếm số dòng có PMID sẽ cho lại tỷ lệ của bài nhưng chưa xác nhận được từng tổ hợp. [Danh sách gốc 30 dòng](release-reproduction/case-ledger.csv) · [Mục Case study của bài DHGCMDA](https://link.springer.com/article/10.1186/s12859-026-06436-w)

| Bảng 5 · dòng | miRNA | Kết quả đối chiếu với nghiên cứu được dẫn |
|---:|---|---|
| 1 | 148a | **Có bằng chứng cho loại epigenetics.** Trong nhóm khám phá, phụ lục 1, Sheet1, dòng 16, cột G–H ghi tương quan methyl hóa–biểu hiện của miR-148a-3p (MIMAT0000243) là −0,5339 với p = 1,17 × 10⁻⁷. Toàn văn ghi nhận tăng methyl hóa đi kèm giảm biểu hiện ở cả nhóm khám phá và nhóm lặp lại. Phép đo này chưa chứng minh cơ chế miR-148a điều hòa thụ thể estrogen qua DNMT1 được DHGCMDA nêu. [Phụ lục 1, XLSX](https://pmc-oa-opendata.s3.amazonaws.com/PMC4053776.1/gb-2013-14-11-r126-S1.xlsx) · [PMID 24257477](https://pubmed.ncbi.nlm.nih.gov/24257477/) |
| 2 | 1290 | Nghiên cứu được dẫn ghi nhận NAT1 giảm biểu hiện khi tăng miR-1290 trong tế bào ung thư vú ER dương tính. Trong một bài tiếp theo, Hình 1 cho thấy hiệu ứng ức chế reporter mất khi làm thay đổi vị trí số 2 trong 3′-UTR của NAT1. Bằng chứng định vị này thuộc bài tiếp theo. [Hình 1, Endo và cộng sự 2014](https://doi.org/10.1186/1471-2407-14-990) · [PMID 23183268](https://pubmed.ncbi.nlm.nih.gov/23183268/) |
| 4 | 195 | Đúng liên kết lưu hành. Nghiên cứu báo mức **giảm trong huyết thanh**, còn DHGCMDA mô tả **tăng trong huyết tương**. [PMID 25103018](https://pubmed.ncbi.nlm.nih.gov/25103018/) |
| 5 | 130a | Bài nêu RAB5A là đích trong ung thư vú, phù hợp loại target. [PMID 25755726](https://pubmed.ncbi.nlm.nih.gov/25755726/) |
| 6 | 632 | Bài nghiên cứu miR-632 điều hòa DNAJB6 trong ung thư vú. [PMID 22710984](https://pubmed.ncbi.nlm.nih.gov/22710984/) |
| 7 | 148b | **Có bằng chứng cho loại circulation.** Hình 2 ghi riêng miR-148b tăng trong huyết tương ở nhóm ung thư vú ác tính so với nhóm khỏe mạnh trong đoàn hệ kiểm chứng độc lập B (n = 210 cho toàn đoàn hệ). miR-148b cũng tăng ở nhóm u lành so với nhóm khỏe mạnh, nên kết quả chưa chứng minh tính đặc hiệu cho u ác tính. [Hình 2](https://doi.org/10.1371/journal.pone.0076729.g002) · [PMID 24194846](https://pubmed.ncbi.nlm.nih.gov/24194846/) |
| 8 | 335 | Bài nghiên cứu cơ chế di truyền và biểu sinh làm giảm biểu hiện miR-335 trong ung thư vú, phù hợp loại epigenetics. [PMID 21289068](https://pubmed.ncbi.nlm.nih.gov/21289068/) |
| 9 | 4521 | Bảng 2 của nghiên cứu đo biểu hiện miR-4521 trong tế bào MCF-7 thiếu oxy. Fold change lần lượt là 0,16, 0,09 và 0,09 ở 16, 32 và 48 giờ. HMDD v3.2 xếp dòng này vào mã `therapeutic target`. Phép đo biểu hiện chưa định danh một gene đích trực tiếp. [Bảng 2 của nghiên cứu](https://pmc.ncbi.nlm.nih.gov/articles/PMC3928101/) · [PMID 24517586](https://pubmed.ncbi.nlm.nih.gov/24517586/) |
| 10 | 30c | Nghiên cứu miR-30c và điều hòa YWHAZ trong tế bào ung thư vú. [PMID 24519092](https://pubmed.ncbi.nlm.nih.gov/24519092/) |
| 12 | 125b | Bài nghiên cứu biến thể ở vị trí gắn miR-125b của BMPR1B và nguy cơ ung thư vú, phù hợp loại genetics. [PMID 19738052](https://pubmed.ncbi.nlm.nih.gov/19738052/) |
| 13 | 488 | HMDD ghi tăng số bản sao cho đúng miR-488, ung thư vú và PMID ở cả dòng 138 của `old_genetics.txt` lẫn dòng 4893 của `v3_alldata.txt`. Hàng số liệu tương ứng trong phụ lục của nghiên cứu vẫn chưa đọc được. [Tệp genetics cũ](../../faithful_repro/lit/cuilab_old/old_genetics.txt#L138) · [PMID 16754881](https://pubmed.ncbi.nlm.nih.gov/16754881/) |
| 14 | 1323 | Bảng 2 của nghiên cứu ghi riêng miR-1323 tăng trong máu toàn phần. Số liệu và phạm vi kiểm chứng ở phần dưới. [PMID 22242178](https://pubmed.ncbi.nlm.nih.gov/22242178/) |
| 15 | 24 | HMDD v3.2 gán mã `genetics_overexpression_promote`. Nghiên cứu tăng biểu hiện cả cụm miR-23b/27b/24 khi khảo sát di căn phổi ở chuột. Hiệu ứng di căn thu được có phạm vi cả cụm. Nghiên cứu cũng kiểm riêng tương tác miR-24–PSAP. [Toàn văn](https://pmc.ncbi.nlm.nih.gov/articles/PMC4139207/) · [PMID 24966325](https://pubmed.ncbi.nlm.nih.gov/24966325/) |

| Bảng 6 · dòng | miRNA | Kết quả đối chiếu với nghiên cứu được dẫn |
|---:|---|---|
| 1 | 196a | Tóm tắt báo đa hình miR-196a2 và nguy cơ ung thư biểu mô tế bào gan. Chứng cứ được mô tả là di truyền; cơ chế biến đổi histone nêu trong DHGCMDA chưa được xác nhận từ PMID này. [PMID 24377574](https://pubmed.ncbi.nlm.nih.gov/24377574/) |
| 2 | 217 | Đúng cụm miR-216a/217 và bệnh. Các đích được nghiên cứu nêu là PTEN và SMAD7; DHGCMDA nêu STAT3 trong phần diễn giải. [PMID 23471579](https://pubmed.ncbi.nlm.nih.gov/23471579/) |
| 3 | 429 | Nghiên cứu liên hệ biến đổi biểu sinh của miR-429 với tế bào khởi phát u gan, phù hợp nhãn epigenetics. [PMID 24572141](https://pubmed.ncbi.nlm.nih.gov/24572141/) |
| 4 | 26b | HMDD v3.2 ghi `genetics_overexpression_suppress`. Nghiên cứu báo tác động ức chế của miR-26b-5p trong mô hình ung thư gan. Mã này giải thích được nhãn genetics. Đa hình promoter mà DHGCMDA nêu vẫn thiếu bằng chứng từ PMID này. [PMID 26891666](https://pubmed.ncbi.nlm.nih.gov/26891666/) |
| 5 | 411 | Bài nghiên cứu miR-411 điều hòa ITCH trong bệnh. [PMID 25776495](https://pubmed.ncbi.nlm.nih.gov/25776495/) |
| 7 | 30d | Bảng ghi **miR-30d**. Tiêu đề và tóm tắt nghiên cứu đều xác định đối tượng chính là **miR-30b**. [PMID 27333771](https://pubmed.ncbi.nlm.nih.gov/27333771/) |
| 8 | 204 | Bài nghiên cứu miR-204-3p ở tế bào nội mô u gan và mô tả FN1 là đích tiềm năng. [PMID 24833879](https://pubmed.ncbi.nlm.nih.gov/24833879/) |
| 10 | 766 | Bài nêu miR-766 nhắm NR3C2 trong ung thư biểu mô tế bào gan. [PMID 30130435](https://pubmed.ncbi.nlm.nih.gov/30130435/) |
| 11 | 153 | HMDD v3.2 ghi `genetics_overexpression_promote` cho thí nghiệm tăng biểu hiện miR-153 và theo dõi đáp ứng thuốc ở tế bào HepG2. Đây là căn cứ cụ thể cho nhãn do HMDD gán. [PMID 25714700](https://pubmed.ncbi.nlm.nih.gov/25714700/) |
| 12 | 657 | Bài nghiên cứu miR-657 và đích TLE1 trong ung thư biểu mô tế bào gan. [PMID 23175432](https://pubmed.ncbi.nlm.nih.gov/23175432/) |
| 14 | 133a | Bài nêu IGF-1R là đích của miR-133a trong bệnh. [PMID 26156803](https://pubmed.ncbi.nlm.nih.gov/26156803/) |
| 15 | let-7d | HMDD v3.2 gán `target gene` cho let-7d. Phần kết quả của nghiên cứu có số liệu biểu hiện cho let-7d, còn phép thử đích Bcl-xL khảo sát let-7c và let-7g. Chi tiết ở phần dưới. [PMID 20347499](https://pubmed.ncbi.nlm.nih.gov/20347499/) |

**Kết luận cho luận văn.** Có thể trích 13/15 và 12/15 dưới dạng số tác giả báo cáo, kèm các sai khác cụ thể ở trên. Việc kiểm toàn văn, phụ lục và các xét nghiệm riêng lẻ còn mở, nên chưa ước tính tỷ lệ xác nhận sinh học thay thế. Đối chiếu PMID cũng không xác định checkpoint, tập ứng viên hay thứ tự xếp hạng ban đầu.

## Đối chiếu nhãn của 30 dòng với bản HMDD v3.2 trong repo

Ghép chính xác theo PMID, tên miRNA và tên bệnh. Tên bệnh được chuyển thành chữ thường và bỏ dấu phẩy. Giữ nguyên tên miRNA để phân biệt 30b với 30d. Sau khi tìm mã chi tiết trong `v3_alldata.txt`, kiểm lại cùng khóa và mã trong tệp loại tương ứng. Lệnh `python -B paper_repro/check_case_pmid_categories.py` in kết quả từng dòng. [Mã đối chiếu](../check_case_pmid_categories.py) · [Bản HMDD v3.2 dùng để tra](../../HMDD_data/MDAv3.2/v3_alldata.txt)

| Bảng DHGCMDA | Có PMID | Khớp cả khóa và loại | Khớp khóa, khác loại | Thiếu khóa chính xác | Bảng ghi “unconfirmed” |
|---|---:|---:|---:|---:|---:|
| 5 · Ung thư vú | 13 | 12 | 0 | 1 | 2 |
| 6 · Ung thư biểu mô tế bào gan | 12 | 9 | 1 | 2 | 3 |

Bảng 6 dòng 1 khớp miR-196a, bệnh và PMID nhưng HMDD ghi `genetics_GWAS`, trong khi DHGCMDA ghi epigenetics. Ba dòng thiếu khóa là Bảng 5 dòng 1 (miR-148a), Bảng 6 dòng 7 (PMID ghi miR-30b) và Bảng 6 dòng 10 (PMID 30130435 vắng trong bản HMDD đã tra). Phụ lục gốc cho miR-148a và bài về miR-766 vẫn cung cấp bằng chứng độc lập với việc có tên trong cơ sở dữ liệu. [Phụ lục miR-148a](https://pmc-oa-opendata.s3.amazonaws.com/PMC4053776.1/gb-2013-14-11-r126-S1.xlsx) · [Nghiên cứu miR-766](https://pubmed.ncbi.nlm.nih.gov/30130435/)

Tổng 21/25 đo mức đồng thuận về **nhãn rộng** giữa các dòng có PMID của ca bệnh v2.0 và bản dữ liệu v3.2. Hai nguồn dùng lại cùng PMID, nên đây chỉ là kiểm tra cách phân loại. Ví dụ, Bảng 5 dòng 9 khớp mã `therapeutic target` dù phép đo được dẫn chỉ cho biết biểu hiện. Kết quả này cũng chưa cho biết tác giả DHGCMDA đã dùng phiên bản dữ liệu nào để xác minh ca bệnh.

## Kiểm tiếp ba dòng cần bằng chứng theo từng miRNA

- **Bảng 5, dòng 14, miR-1323.** Trong XML toàn văn của Schrauder và cộng sự, bảng `pone-0029770-t002` ghi đích danh miR-1323. Hai trung vị của nhóm chứng và nhóm ung thư vú là 5,48 và 6,13; fold change 1,92; p hiệu chỉnh 0,04; AUC 0,69. Đây là tín hiệu microarray trong **máu toàn phần**, đủ căn cứ cho liên kết ở mức mẫu máu. Hai miRNA được tác giả chọn để kiểm bằng RT-qPCR ở nhóm độc lập là miR-202 và miR-718. Vì vậy, khi trích riêng miR-1323 nên nêu thiết kế microarray và loại mẫu. [Bảng 2 của nghiên cứu](https://doi.org/10.1371/journal.pone.0029770.t002) · [XML toàn văn có hàng số liệu](https://pmc-oa-opendata.s3.amazonaws.com/PMC3252341.1/PMC3252341.1.xml)
- **Bảng 6, dòng 15, let-7d.** Trong phần kết quả của Shimizu và cộng sự, let-7d xuất hiện trong danh sách miRNA giảm biểu hiện ở dòng tế bào Huh7. Phần kiểm trực tiếp đích Bcl-xL khảo sát hai thành viên let-7c và let-7g. Có bằng chứng biểu hiện riêng cho let-7d; thí nghiệm đích được dẫn chưa xác nhận nhãn target riêng cho let-7d. [Toàn văn, phần kết quả](https://mhlw-grants.niph.go.jp/system/files/2012/123111/201227003B/201227003B0032.pdf#page=13)
- **Bảng 5, dòng 13, miR-488.** Zhang và cộng sự trỏ đến Hình 6 và bảng phụ 4–5 cho dữ liệu số bản sao trong ung thư vú. Truy được chỉ mục phụ lục nhưng chưa đọc được dòng dữ liệu cho 488 ở hai bảng này. Giữ trạng thái chưa xác định cho tổ hợp miR-488–ung thư vú–genetics theo PMID này. [Nghiên cứu gốc](https://doi.org/10.1073/pnas.0508889103) · [Chỉ mục phụ lục](https://pmc.ncbi.nlm.nih.gov/articles/instance/1482579/bin/pnas_0508889103_index.html)

## Bằng chứng còn lại sau khi bỏ cả 25 PMID được dẫn

Đối chiếu theo đúng tên tiền chất miRNA, bệnh và loại bằng chứng của từng dòng. Đọc ba bộ tệp theo loại tại `18d165e` (CUILab cũ, HMDD v3.2 có tiền tố, CUILab không tiền tố), gộp theo PMID, rồi bỏ đồng thời 25 PMID xuất hiện ở Bảng 5–6. Hai bộ tệp có chung một PMID chỉ đóng góp một bài. Không gộp tên cùng họ, các locus có hậu tố hoặc các loại bằng chứng khác nhau.

| Dòng trong bảng | Còn PMID khác cùng bộ ba | Chỉ có PMID đã dẫn | Không có PMID khớp trong ba bộ tệp |
|---|---:|---:|---:|
| Bảng 5, 15 dòng | 5 | 8 | 2 |
| Bảng 6, 15 dòng | 5 | 5 | 5 |

Tổng cộng **17 PMID khác cho 10/30 dòng**. Bảy dòng thiếu bản ghi khớp gồm cả năm dòng bài ghi *unconfirmed* và hai dòng có trích dẫn (miR-196a và miR-30d ở Bảng 6). Xét riêng tệp cũ, số dòng có PMID khác chỉ là 2 ở Bảng 5 và 0 ở Bảng 6. Bản v3.2 có tiền tố cho 5 và 4; bản không tiền tố cho 5 và 5. Dòng tăng thêm là miR-766. Các số này đo độ phủ của danh mục hồi cứu. Một PMID khác vẫn có thể thuộc cùng nhóm tác giả hoặc dùng lại mẫu.

| Dòng có PMID khác | Đọc một nghiên cứu ngoài danh sách trích dẫn cho mỗi dòng |
|---|---|
| Bảng 5 · miR-148a | Bài báo cáo thay đổi biểu hiện miR-148a qua khử methyl hóa DNA trong các dòng tế bào ung thư vú. [PMID 25980823](https://pubmed.ncbi.nlm.nih.gov/25980823/) |
| Bảng 5 · miR-1290 | Nhóm Endo kiểm trực tiếp vị trí gắn trên 3′-UTR của NAT1 bằng reporter. Đây là bài tiếp theo của nhóm thực hiện công trình mà DHGCMDA dẫn. [PMID 25528056](https://pubmed.ncbi.nlm.nih.gov/25528056/) |
| Bảng 5 · miR-195 | Nghiên cứu đo miR-195 trong máu và ghi nhận tăng ở nhóm ung thư vú. Mẫu và chiều thay đổi cần ghi theo từng nghiên cứu. [PMID 20134314](https://pubmed.ncbi.nlm.nih.gov/20134314/) |
| Bảng 5 · miR-148b | Đo RT-qPCR ở đoàn hệ gồm 127 ca ung thư vú và 80 đối chứng cho thấy miR-148b tăng trong huyết tương. [PMID 22927033](https://pubmed.ncbi.nlm.nih.gov/22927033/) |
| Bảng 5 · miR-125b | HMDD gán bài này vào genetics. Nghiên cứu bệnh–chứng khảo sát năm biến thể tại vị trí gắn miRNA, gồm rs1434536. Chỉ việc đưa biến thể vào nghiên cứu chưa đủ để kết luận tác động riêng của miR-125b. [PMID 26190157](https://pubmed.ncbi.nlm.nih.gov/26190157/) |
| Bảng 6 · miR-217 | Bài xác định E2F3 là đích trực tiếp trong mô hình ung thư biểu mô tế bào gan. Dữ liệu này ủng hộ loại target; đích STAT3 nêu trong diễn giải của DHGCMDA vẫn cần bằng chứng riêng. [PMID 24671492](https://pubmed.ncbi.nlm.nih.gov/24671492/) |
| Bảng 6 · miR-204 | Nghiên cứu báo miR-204 tác động lên RNA dài HOTTIP trong ung thư biểu mô tế bào gan. Điều đó cho căn cứ về loại target ở mức tiền chất dùng để nối bảng. [PMID 26710269](https://pubmed.ncbi.nlm.nih.gov/26710269/) |
| Bảng 6 · miR-766 | Bài bổ sung nêu miR-766-3p và đích Wnt3a với tác dụng ức chế tiến triển u. PMID trong DHGCMDA nêu miR-766, đích NR3C2 và tác dụng thúc đẩy. Hai bài cùng phù hợp nhãn rộng target; việc gộp ở mức tiền chất làm mất thông tin về nhánh miRNA, đích và chiều tác động. [PMID 30145863](https://pubmed.ncbi.nlm.nih.gov/30145863/) · [PMID 30130435](https://pubmed.ncbi.nlm.nih.gov/30130435/) |
| Bảng 6 · miR-133a | Bài khảo sát MMP-9 ở tế bào ung thư biểu mô tế bào gan và báo giảm biểu hiện protein sau khi tăng miR-133a. [PMID 25607810](https://pubmed.ncbi.nlm.nih.gov/25607810/) |
| Bảng 6 · let-7d | HMDD ghi tiểu loại `transcription factor target`. Nghiên cứu mô tả MYC điều hòa phiên mã cụm chứa let-7d. Dòng này minh họa vì sao nhãn rộng target có thể chỉ chiều điều hòa đi vào miRNA. [PMID 21903590](https://pubmed.ncbi.nlm.nih.gov/21903590/) |

Với miR-488 ở Bảng 5, ba danh mục chỉ dẫn lại PMID 16754881. Trang PMC của bài Zhang có liên kết trực tiếp đến bảng phụ 4–5 về ung thư vú. Trong lượt này chưa đọc được dữ liệu XLS để xác nhận dòng mang tên miR-488. Con số 206/283 trong nội dung bài áp dụng cho toàn bộ các locus khảo sát ở ung thư vú. [Nghiên cứu và danh sách tệp bổ sung](https://pmc.ncbi.nlm.nih.gov/articles/PMC1474008/)

Chạy `python -B paper_repro/check_case_other_pmids.py`. [Bản ghi của từng dòng và từng bộ tệp](case-other-pmids.json) · [Mã đếm](../check_case_other_pmids.py)
