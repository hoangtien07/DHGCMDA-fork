# Nghiệm thu Bảng 3 từ checkout sạch

Đã chạy trên cây Git tách riêng tại `72903226eea90f917a3d100a0cf9ab5e7ca54345`, dùng môi trường Python của dự án. Khôi phục 27 tệp từ release `06f9ba3`; danh sách blob và SHA-256 trùng manifest. Trước khi gọi evaluator của dự án, phép kiểm độc lập dựng lại nhãn scalar theo thứ tự CSV, đồng thời giữ mọi nhãn của từng cặp cho SPLD. Cả năm tập fit dương là phần bù của test. Đủ 1.498 ID riêng biệt, từng ma trận nhầm lẫn khớp bản lưu. Số đúng là 685/1.340 cặp cũ và 85/158 cặp bổ sung. Sau đó lệnh verify của dự án thành công, git status của checkout sạch không có thay đổi. Phép nghiệm thu dùng điểm lưu cuối 650 bước mỗi fold.

## Cùng một dự đoán, khác cách chấm

Mỗi fold lấy một loại có điểm cao nhất cho từng cặp. Trên v2.0 đã kiểm trực tiếp argsort của SPLD và argmax chọn cùng loại. Ba hàng scalar so với nhãn cuối của CSV, các hàng SPLD dùng toàn bộ nhãn của cặp. Tính các số trong fold trước, rồi lấy trung bình đều năm fold. Trong bảng, mỗi ô ghi P / R / F1. Hai cột v3.2 chấm lại trên cùng 7.855 ID, seed 1234, năm loại chia đều năm fold; ba scorer scalar là các phép mở rộng sang năm loại. Evaluator Top-1 gốc nhận bốn loại. Cột v2.0 dùng bốn loại và toàn bộ 1.498 ID.

| Công thức | C1 v2.0 | K* v3.2 | T* v3.2 |
|---|---|---|---|
| P theo cặp, macro-R, điều hòa P/R | 0,51404 / 0,59609 / 0,55179 | 0,27715 / 0,43216 / 0,33712 | 0,32438 / 0,45530 / 0,37869 |
| Macro-P, macro-R, điều hòa P/R | 0,52355 / 0,59609 / 0,55731 | 0,35207 / 0,43216 / 0,38785 | 0,37212 / 0,45530 / 0,40929 |
| Macro-P, macro-R, F1 trung bình theo loại | 0,52355 / 0,59609 / 0,51622 | 0,35207 / 0,43216 / 0,25967 | 0,37212 / 0,45530 / 0,29464 |
| P và micro-R đa nhãn của SPLD, thêm F1 điều hòa | 0,55077 / 0,49149 / 0,51944 | 0,33138 / 0,24647 / 0,28268 | 0,37759 / 0,28093 / 0,32216 |
| Bảng 3 | 0,5842 / 0,6341 / 0,5970 | 0,7915 / 0,9421 / 0,8600 | 0,7915 / 0,9421 / 0,8600 |

Mã SPLD thực tế trả về ba đại lượng: tỷ lệ cặp trúng, số trúng chia tổng số nhãn thật, và recall trung bình theo cặp. Đại lượng thứ ba là 0,51149 ở C1, 0,26436 ở K* và 0,30290 ở T*. Hàng SPLD trong bảng chủ động tính thêm F1 điều hòa để đối chiếu với cột F1 công bố. JSON lưu ma trận nhầm lẫn từng fold và số cặp/số trúng theo số nhãn trên cặp, đủ dựng lại cả năm cách xuất số của v2.0. [Số đếm và quy tắc so khớp](scorers.json) · [Evaluator SPLD](../../../forensics/spld_recovered/SPLDHyperAWNTF/expriment.py)

**Quyết định.** Với điểm C1 cố định, ba cách scalar cùng đạt dung sai 0,1 ở cả ba ô v2.0; không ô nào khớp bốn chữ số. Cách chấm đa nhãn thiếu 0,14261 recall so với số công bố. Ở v3.2, cả hai bộ điểm đã lưu đều ngoài dung sai recall với từng công thức. Riêng SPLD có micro-R ≤ P trên từng fold vì số nhãn thật ít nhất bằng số cặp, trong khi bài ghi R > P ở cả hai phiên bản. Điều này loại cách tính SPLD gốc cho hai ô P/R in trong bài nếu giữ cùng tập mẫu và trọng số gộp. Kết quả không xác định công thức mà tác giả thực sự dùng.

Chốt tái hiện một phần. Phép kiểm không phát hiện lỗi ID, nhãn hoặc đường tính metric cần chạy lại mô hình. Mở lại khi có hiện vật một fold công bố cho phép tính lại tử số và mẫu số từng chỉ số, hoặc có giả thuyết mới với phép kiểm phân biệt được kết quả. [Quyết định về độ phủ](decision.md)

## Tái tính trên PowerShell

Chạy từ gốc repo có script nghiệm thu mới và môi trường Python của dự án. Lệnh tạo một checkout tạm của đúng bản chứa hiện vật. Dùng số liệu JSON in ra để kiểm đếm độc lập trước khi chạy verify.

```powershell
$py = (Resolve-Path .venv/Scripts/python.exe).Path
$audit = (Resolve-Path paper_repro/check_v20_scorers.py).Path
$tree = Join-Path $env:TEMP ('dhgcmda-c1-' + [guid]::NewGuid())
git worktree add --detach $tree 72903226eea90f917a3d100a0cf9ab5e7ca54345
Push-Location $tree
try {
    $env:PYTHONIOENCODING = 'utf-8'
    & $py -B -c "import sys,json; sys.path.insert(0,'paper_repro'); from audit_release import prepare_release,HERE; assert prepare_release()==json.loads((HERE/'release_manifest.json').read_text())"
    if ($LASTEXITCODE) { throw 'Release mismatch' }
    & $py -B $audit .
    if ($LASTEXITCODE) { throw 'Scorer mismatch' }
    & $py -B paper_repro/run_v20_coverage.py verify
    if ($LASTEXITCODE) { throw 'Verification failed' }
    git status --porcelain
} finally { Pop-Location }
```
