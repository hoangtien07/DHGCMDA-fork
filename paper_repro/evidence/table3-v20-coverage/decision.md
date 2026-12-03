# Quyết định sau năm fold · 03/12/2026

Giữ kết luận tái hiện một phần cho Bảng 3. Bản C1 đủ 1.498 cặp đạt cả ba chỉ số trong dung sai 0,1 như C1 cũ. Mở rộng bộ chia làm precision tăng 0,00509, macro-recall giảm 0,00636 và F1 tăng 0,00034. Trên riêng các ID cũ, F1 chuyển từ 0,55145 sang 0,55143. Các tác động đã bù trừ đáng kể giữa các fold và các cặp.

Kiểm độc lập đã đối chiếu các ID với nhãn scalar dựng lại từ CSV của release, xác nhận từng tập fit là phần bù của test dương, và tính lại P/R/F1 bằng phân số từ điểm lưu. Tổng số lần đoán đúng là 770/1.498. Ngay với phân bổ thuận lợi nhất giữa các fold 299 và 300 cặp, cần ít nhất 875 lần trúng để P có thể làm tròn thành 0,5842. Trên các cặp cũ có 93 chuyển sai thành đúng và 90 chuyển đúng thành sai, tăng ròng ba cặp. Phần tăng độ phủ giải thích được một phần nhỏ của chênh precision trong điều kiện C1 này.

**Quyết định cho v3.2.** Dừng hướng mở thêm lượt huấn luyện v3.2 chỉ dựa trên giả thuyết mở rộng độ phủ khắc phục khoảng cách recall. Dữ liệu v2.0 cho recall chuyển ra xa số công bố trong phép thử đã khóa. Vẫn có thể có tác động khác ở v3.2 vì số loại và phân bố nhãn khác. Bằng chứng có thể thay đổi quyết định là hiện vật xác định quần thể cặp, nhãn, scorer hoặc phân hoạch v3.2 của lần công bố, hoặc một đối chứng độc lập có thể phân biệt một cơ chế khác. Các cận v3.2 đã đo chỉ áp dụng cho cấu hình và cách chấm tương ứng.

[Bảng và điểm từng fold](README.md) · [Giao thức trước khi chạy](protocol.md) · [Kiểm hai fold v3.2](../table3-v32/loss-cv/fit-first/README.md)
