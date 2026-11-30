# Tái lập kết quả sau phản biện

Chạy từ gốc checkout với Python 3.12. Các lệnh kiểm chỉ cần NumPy, SciPy và scikit-learn. Dùng một thư mục mới cho đầu ra. `research_score.py` kiểm SHA-256 của gói trước khi chấm. Không cần tải checkpoint hoặc thư mục `paper_repro/runs/cpu`.

```powershell
python -m pip install numpy==1.26.4 scipy==1.13.1 scikit-learn==1.5.2
$out = Join-Path ([System.IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $out | Out-Null
$env:OPENBLAS_NUM_THREADS = '2'
python paper_repro/research_score.py --output "$out/rescore.json"
python paper_repro/research_protocol.py --output-dir "$out"
python paper_repro/research_screen.py select --selection "$out/selection.json"
python paper_repro/research_screen.py score --selection "$out/selection.json" --output "$out/screen.json"
```

`rescore.json` là số tính lại từ dự đoán lịch sử. `protocol-audit.json` và `v20-corrected-splits.npz` ghi giao thức mới. `selection.json` là kết quả khóa trên validation. `screen.json` là phép chấm phối hợp mới dùng điểm hồi cứu. So sánh chỉ số với JSON trong thư mục này. SHA-256 của mã Python và đặc tả Markdown chuẩn hóa ký tự xuống dòng về LF. Hash chữ ký mảng số thực của kiểm toán dùng để so hai lần dựng trong cùng môi trường. Sai số làm tròn ở mức máy giữa các BLAS có thể cho hash khác giữa máy.

Trong NPZ `v20-corrected-splits.npz`, `states` có các mã 0 = chưa ghi nhận liên kết, 1 = đã biết liên kết và thiếu loại, 2 = có loại. Các mảng split đặt tên `{seed}_{fold}_{fit|val|test}_{pos|neg}`. NPZ `v20-*.npz` và `v32-*.npz` theo fold lưu mảng split lịch sử và điểm cần chấm lại. Hậu tố `_test` và `_val` chỉ điểm trên các split dương tương ứng. Riêng `spld_existence` lưu điểm chung theo thứ tự validation dương, validation chưa ghi nhận, test dương, test chưa ghi nhận. Các file nhãn lưu thứ tự kênh và danh sách tên theo trục.

Để xuất lại gói nguồn trên máy thực nghiệm, lệnh `python paper_repro/research_pack.py` cần PyTorch, xlrd và các file cục bộ trong mục `sources` của manifest. Lệnh này cập nhật NPZ xuất và manifest, nên chỉ dùng khi cần tái xuất bằng chứng. Các lệnh kiểm phía trên đọc hiện vật đã đóng gói.
