# Phương pháp và giao thức đánh giá đã chốt

Nhóm nghiên cứu DimASQP tiếng Anh cho hai miền Laptop và Restaurant. Mỗi câu đầu vào có thể chứa nhiều bộ gồm Aspect, Category, Opinion và hai giá trị Valence–Arousal (VA) trên thang 1–9. Từ đây, B và I có cùng định nghĩa ở cả hai miền. Ký hiệu trong từng báo cáo giữa kỳ hoặc vòng cú pháp được giải thích theo đúng thời điểm của báo cáo đó. [Lịch sử chọn phương pháp](research_history.md)

## Hai pipeline

| Giai đoạn | B · FLAN‑T5-base + BM25 | I · B + hồi quy VA |
|---|---|---|
| Chuẩn bị | Tạo prompt từ tên miền và câu gốc. Khi học bộ sinh, lọc bộ có Aspect hoặc Opinion là `NULL`, gộp nhãn trùng và bỏ các câu train không còn bộ tường minh. Lập chỉ mục BM25 từ train của từng miền. | Dùng cùng dữ liệu cho B. Từ bộ chuẩn của train, chuẩn bị nhãn VA cho từng A/C/O và chia phần học, phần chọn epoch theo nhóm văn bản. |
| Huấn luyện | Fine-tune FLAN‑T5-base sinh danh sách bộ dưới dạng JSON. Chọn checkpoint theo cF1 dev của bộ sinh trước BM25. | Dùng encoder đóng băng của checkpoint B. Ghép đặc trưng cặp A/O và toàn câu với mã one-hot của Category, học một MLP 128 chiều để dự đoán V và A. Chọn epoch của MLP theo khoảng cách Euclid tới VA chuẩn trên phần train giữ riêng. |
| Dự đoán | Giải mã greedy. Với cặp A/O đủ điều kiện, giữ Entity đã sinh, tra ví dụ cùng Entity trong train đúng miền. Nếu ít nhất 4 trong 5 văn bản khác nhau đồng thuận, cập nhật Attribute. VA lấy từ bộ sinh. | Sau BM25, dùng Category vừa xác định cùng câu và cặp A/O để dự đoán lại VA. Giữ ID câu, nội dung và thứ tự các bộ A/C/O của B. |

BM25 có thể làm một bộ đã tìm được khớp đủ A/C/O bằng cách sửa Attribute. Số cặp Aspect–Opinion do mô hình sinh ra vẫn bằng trước khi sửa. Đóng góp của đầu VA được đo riêng sau bước này. [Mã BM25](../scripts/refine_attributes_bm25.py) · [Notebook hồi quy VA](../notebooks/03_va_regression_dev.ipynb)

## Bốn cấu hình để trả lời hai câu hỏi

| Chế độ | B | I |
|---|---|---|
| Riêng từng miền | Một checkpoint FLAN‑T5-base cho Laptop, một cho Restaurant. | Mỗi checkpoint dùng một đầu hồi quy VA học từ train của miền đó. |
| Chung hai miền | Một checkpoint từ FLAN‑T5-base gốc, học trên 2.284 câu Laptop và 1.448 câu Restaurant sau lọc. Trộn theo tỷ lệ tự nhiên, chọn checkpoint theo trung bình cF1 hai miền trên dev. | Một đầu hồi quy cho cả hai miền, dùng đặc trưng tính lại từ checkpoint chung. BM25 tiếp tục tra chỉ mục riêng của miền đầu vào. |

1. **Đầu hồi quy cải thiện VA đến đâu?** So I riêng với B riêng và I chung với B chung. Ngoài cF1, báo MAE của từng chiều VA trên cùng các bộ khớp. Kiểm tra từng ID và từng bộ để xác nhận chỉ giá trị VA thay đổi.
2. **Học chung giúp hoặc làm giảm điểm của miền nào?** So B chung với B riêng và I chung với I riêng trên cùng các câu. Đọc chênh lệch Laptop và Restaurant trước khi diễn giải điểm gộp. Hai chế độ có số câu học khác nhau, nên số bước cập nhật trước khi dừng có thể khác nhau. [Notebook huấn luyện chung](../notebooks/04_joint_training_dev.ipynb)

## Cách chấm và trạng thái

- **Dev đã chấm.** Mỗi miền có 200 câu. Micro chạy scorer chính thức trên cả 400 câu với 725 bộ chuẩn. Macro là trung bình đều của hai cF1 miền. Các bảng dùng thang 100 và tính chênh lệch trước khi làm tròn.
- **Phạm vi kết luận.** Điểm và khoảng bootstrap ghép cặp theo câu được báo cho seed 42. I chung có điểm dev cao nhất ở Laptop và trên tập gộp. I riêng có điểm dev cao nhất ở Restaurant. Khoảng 95% cho chênh lệch I chung trừ I riêng chứa 0 ở Restaurant và trên tập gộp. [Bảng điểm và khoảng tin cậy](../reports/final/joint_training_dev.md)
- **Test đã chấm.** I chung đạt 27,00 cF1 ở Laptop, 55,61 ở Restaurant và 42,07 micro trên 2.000 câu. [Điểm bốn cấu hình](../reports/final/test_metrics.json) · [Đối chiếu với cuộc thi](../reports/final/competition_comparison.csv). Notebook 05 nạp ba checkpoint và ba đầu VA đã chọn trên dev để chấm bốn cấu hình trên 1.000 câu Laptop và 1.000 câu Restaurant. Bảng so sánh dùng cF1 từng miền trên cùng tập test tiếng Anh của Subtask 3. [Notebook 05](../notebooks/05_final_test.ipynb) · [Manifest test](../data/manifests/official_test.json) · [Hướng dẫn chạy](guides/kaggle.md#chạy-notebook-05-trên-kaggle)
