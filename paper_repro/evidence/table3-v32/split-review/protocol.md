# Kiểm quyết định sau phép đối chiếu trọng số

Trước khi xem phân bố của các cận, cố định ba cách đọc CVtype trên tensor SPLD HMDD v3.2. Giữ đủ năm loại, bỏ tissue (bốn loại của release v2.0), hoặc bỏ target (đối chứng độ nhạy vì từng có ví dụ khả thi). Mỗi cách giữ tất cả cặp còn nhãn, hoán vị đều rồi chia năm phần chênh nhau tối đa một cặp. Dùng 10.000 phân hoạch mỗi cách, seed gốc 20261203, luồng ngẫu nhiên riêng cho từng cách. Một dự đoán mỗi cặp, trúng nếu thuộc tập nhãn thật, P theo cặp, R macro theo loại trong fold, trung bình đều năm fold.

Cho phép P tới 0,89155 và R thấp nhất 0,84205 để bao gồm cả dung sai và biên làm tròn. Tính cận trên R bằng cách cho phép chọn đúng một phần số cặp trong mỗi nhóm nhãn. Nếu cận nhỏ hơn ngưỡng thì không có dự đoán nào đạt đồng thời P và R trên phân hoạch đó. Nếu cận vượt ngưỡng thì riêng phép kiểm này chưa phân xử được. Kiểm thuật toán bằng quy hoạch tuyến tính độc lập trên từng kịch bản. Báo tần suất vượt ngưỡng và khoảng nhị thức cho xác suất của phép chia giả định. Kết quả trên các phân hoạch lấy mẫu không xác định fold tác giả.

Đối chiếu riêng phép thử trọng số bằng cách đọc lại ID, nhãn, điểm và số bước từ hai tệp NPZ. Không gộp fold 2 dùng RNG đối chứng với các fold của một cấu hình khác. Quyết định tiếp tục phải xét riêng mức khớp số in, dung sai 0,1 và nguồn bằng chứng cho cách chấm.
