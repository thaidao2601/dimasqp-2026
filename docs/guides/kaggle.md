# Tái lập thí nghiệm trên Kaggle

Các lượt full dev đã hoàn tất. Để đọc kết quả, xem [bảng điểm đã đối chiếu](../../reports/final/joint_training_dev.md). Các hướng dẫn dưới đây dùng khi tái lập lượt chạy hoặc lưu kết quả từ một phiên Kaggle mới.

| Mục đích | Notebook | Đầu vào |
|---|---|---|
| Dựng lại FLAN‑T5 plain hoặc cú pháp của một miền | [01](../../notebooks/01_train_flan_t5.ipynb) | GPU, Internet, dữ liệu có SHA‑256 trong [manifest](../../data/manifests/official_train_dev.json) |
| Tái lập thử nghiệm sửa Category | [02](../../notebooks/02_category_repair_dev.ipynb) | `category_repair_inputs.zip`, CPU |
| Tái lập B và I học riêng | [03](../../notebooks/03_va_regression_dev.ipynb) | Cùng gói của notebook 02, CPU |
| Tái lập B và I học chung | [04](../../notebooks/04_joint_training_dev.ipynb) | `joint_training_inputs.zip`, GPU và Internet |
| Chấm B và I đã chốt trên test, đối chiếu cuộc thi | [05](../../notebooks/05_final_test.ipynb) | `final_test_inputs.zip`, GPU, Internet nếu cần cài thư viện |

## Chạy notebook 05 trên Kaggle

1. Tạo Kaggle Dataset riêng tư từ [final_test_inputs.zip](../../outputs/kaggle/final_test_inputs.zip), khoảng 2,77 GiB. Gói chứa cả ba checkpoint, ba đầu VA, train cho BM25, test chính thức, nhãn chấm và scorer. [Manifest nguồn test](../../data/manifests/official_test.json)
2. Import [notebook 05](../../notebooks/05_final_test.ipynb), bật GPU, bật Internet cho bước cài thư viện, dùng **Add Input** để gắn dataset. Giữ `INPUT_PATH = None`. Chạy **Run All** với `PROFILE = "smoke"`. Cell cuối in bốn cấu hình, 4 câu dev Laptop và 4 câu dev Restaurant.
3. Chuyển `PROFILE = "full"`, chọn **Save Version → Save & Run All**. Một phiên chấm 1.000 câu test cho mỗi miền. Cả hai đầu I dùng các bộ của B tương ứng. Các mốc công bố là cF1 trên test tiếng Anh của DimASQP, quy đổi sang thang 100. [Bảng 8 chính thức](https://aclanthology.org/2026.semeval-1.452.pdf#page=22)
4. Tải `final_test/full_seed42/test_results.zip` từ Output (hoặc đường dẫn ở cell cuối nếu chạy lại). Lưu ở `outputs/experiments/final_test/full_seed42/test_results.zip` trong dự án. Mở `competition_comparison.csv` để dùng bảng điểm, `metrics.json` để phân tích MAE, số bộ khớp, cF1 theo miền, micro và macro. Gói còn chứa đủ dự đoán, log scorer và cấu hình để đối chiếu.

Để dựng lại gói đầu vào từ các checkpoint đã lưu và hai file test chính thức trong `data/raw/`, chạy `.\.venv\Scripts\python.exe scripts/prepare_final_test_inputs.py` từ thư mục gốc.

## Chạy notebook 04 trên Kaggle

1. Import [notebook 04](../../notebooks/04_joint_training_dev.ipynb). Tạo dataset riêng tư từ [joint_training_inputs.zip](../../outputs/kaggle/joint_training_inputs.zip), chọn **Add Input**, bật GPU và Internet để tải FLAN‑T5-base. Gói đã chứa bốn file train/dev, dự đoán đối chứng và bộ chấm.
2. Chạy **Run All** với `PROFILE = "smoke"` và seed 42. Cell cuối in bốn dòng gồm Laptop, Restaurant, micro và macro. Smoke có 8 câu dev mỗi miền và hai bước cập nhật FLAN‑T5. Dùng lượt này để kiểm tra việc chạy.
3. Đổi thành `PROFILE = "full"`, chọn **Save Version → Save & Run All**. Một lượt huấn luyện và chấm cả hai miền. Bảng full phải có 200 câu Laptop, 200 câu Restaurant và 400 câu gộp trong `metrics.json`. Ở lượt đã xác minh, cF1 micro đạt 51,44 cho B riêng, 52,86 cho I riêng, 52,51 cho B chung và 53,50 cho I chung.
4. Trong Output, mở `joint_training/runs/joint_full_plain_seed42/`. Lưu `comparison/dev_results.zip` và toàn bộ thư mục `baseline/` của cùng phiên để đánh giá test sau này. ZIP chứa trọng số đầu VA, bảng so sánh, bốn bộ dự đoán, log scorer và lịch sử chọn checkpoint. Lượt chạy lại có thể tạo `comparison_r02/`.

Để dựng lại ZIP đầu vào sau khi sửa mã, dùng `.\.venv\Scripts\python.exe scripts/prepare_joint_training_inputs.py` từ thư mục gốc.

## Chạy notebook 03 trên Kaggle

1. Import [notebook 03](../../notebooks/03_va_regression_dev.ipynb) và dùng **Add Input** để gắn lại [dataset đầu vào của notebook 02](../../outputs/kaggle/category_repair_inputs.zip). Gói đã có đặc trưng encoder và dự đoán B cho cả hai miền. Chọn CPU.
2. Đặt `DOMAIN = "laptop"`, `PROFILE = "smoke"` và **Run All**. Cell cuối in bảng 16 câu, MAE của từng chiều và kết quả đối chiếu A/C/O. Điểm smoke chỉ để kiểm tra luồng chạy.
3. Đổi `PROFILE = "full"` và chọn **Save Version → Save & Run All**. Với Restaurant, đặt `DOMAIN = "restaurant"` rồi chạy smoke và full theo cùng thứ tự. Mỗi lượt full chấm 200 câu. Mốc B là 100 bộ A/C/O đúng ở Laptop và 282 ở Restaurant.
4. Trong **Output**, tải `va_regression/<domain>/full_seed42/dev_results.zip`. Bên trong có `metrics.json`, ba file dự đoán, `matched_va_dev.jsonl`, cấu hình, trọng số và log chính thức. Để đối chiếu riêng một lượt Kaggle, giải nén vào `outputs/experiments/va_regression/<domain>/kaggle_full_seed42/`. Khi chạy cục bộ, notebook tự tìm ZIP và ghi vào `outputs/experiments/va_regression/<domain>/`.

## Chạy notebook 02 trên Kaggle

Ở thí nghiệm sửa Category trước đây, Laptop đạt 31,05 cF1 (chênh lệch 0,00), Restaurant đạt 66,54 (−0,63 điểm). [Bảng điểm và các nhãn sửa đúng, sửa hỏng](../../reports/experiments/category_repair_dev.md)

1. Import [notebook 02](../../notebooks/02_category_repair_dev.ipynb). Tạo một **Kaggle Dataset riêng tư** từ [category_repair_inputs.zip](../../outputs/kaggle/category_repair_inputs.zip), rồi **Add Input** dataset này vào notebook. Gói dùng chung cho cả hai miền, gồm đặc trưng từ encoder đã đóng băng, train/dev, B và bộ chấm chính thức. CPU đủ để học đầu phân loại.
2. Giữ `DOMAIN = "laptop"`, `PROFILE = "smoke"` và **Run All**. Cell chấm điểm phải hiển thị 16 câu và kiểm tra A/O, VA, số bộ thành công. Nếu số lần sửa bằng 0, xem ngưỡng trong cell huấn luyện.
3. Chuyển `PROFILE = "full"`. Chọn **Save Version → Save & Run All**. Kiểm tra 200 câu dev, 317 bộ chuẩn, B đạt **31,05 cF1**. Với Restaurant, đổi `DOMAIN = "restaurant"`, chạy smoke rồi full. Mốc full là 200 câu, 408 bộ chuẩn và **67,17 cF1**.
4. Trong **Output**, mở `category_repair/<domain>/full_seed42/` và tải `dev_results.zip`. Nếu lưu lượt Kaggle về máy, giải nén trong `outputs/experiments/category_repair/<domain>/kaggle_full_seed42/` để tiện so với lượt chạy cục bộ. Trong cùng một phiên, chạy lại tạo hậu tố `_r02`, `_r03`.

Trên máy cá nhân, mở cùng notebook bằng môi trường Python của dự án và chạy từ đầu. Notebook tự tìm ZIP dưới `outputs/kaggle/`. Có thể đặt `INPUT_PATH` bằng đường dẫn tới ZIP hoặc thư mục đầu vào đã giải nén.

## Tái tạo đầu vào từ checkpoint

Lệnh đầu dùng bốn file train/dev, checkpoint plain trong `outputs/dimabsa/runs/`, dự đoán BM25 đã lưu và scorer trong `outputs/dimabsa/cache/official/`. Script tái tạo B để đối chiếu, tính đặc trưng encoder và đóng gói cả hai miền.

~~~powershell
.\.venv\Scripts\python.exe scripts/prepare_category_repair_inputs.py
~~~

Khi chỉ thay mã huấn luyện đầu phân loại, thêm `--pack-only` để dùng lại đặc trưng. Để tái lập riêng file BM25, chạy `scripts/refine_attributes_bm25.py --domain laptop` hoặc `--domain restaurant` bằng Python của dự án. Phiên bản dữ liệu và bộ chấm của BTC là `bdc93be1224106ae7d3eb95739c02a76ed4ae8a1`. [Manifest train/dev](../../data/manifests/official_train_dev.json) · [Audit dữ liệu](../../reports/data_audit/train_dev.md) · [Bảng cú pháp Laptop](../../reports/experiments/laptop_dev_ablation.md) · [Bảng cú pháp Restaurant](../../reports/experiments/restaurant_dev_ablation.md)
