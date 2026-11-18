# Thiết kế thí nghiệm sửa Category

Mục tiêu là tăng số bộ đúng đồng thời Aspect, Category, Opinion (A/C/O) trên Laptop và Restaurant. Đo chênh lệch cF1 chính thức do việc sửa Category tạo ra. Laptop và Restaurant chạy riêng theo cùng giao thức. Dùng dev để phát triển và chốt cấu hình trước khi đánh giá trên test. [Notebook 02](../../notebooks/02_category_repair_dev.ipynb) · [Hướng dẫn chạy](../guides/kaggle.md#chạy-notebook-02-trên-kaggle) · [Điểm full dev](../../reports/experiments/category_repair_dev.md)

## Thiết kế sửa Category

| Giai đoạn | B | B + bộ sửa Category |
| --- | --- | --- |
| Pre-processing | Dùng câu và miền đầu vào theo cấu hình plain đã huấn luyện. | Tạo đầu vào bộ sửa từ câu và cặp A/O tường minh. Kiểm tra ID và SHA‑256 trước khi học. |
| In-processing | Checkpoint FLAN‑T5-base của miền sinh tập bộ bốn bằng giải mã greedy. | Dùng encoder của chính checkpoint plain ở chế độ đóng băng. Lấy trung bình trạng thái token của phần A/O và của toàn đầu vào, nối thành vector 1.536 chiều. |
| Post-processing | Kiểm tra JSON rồi dùng BM25 với train cùng Entity. Bỏ phiếu trên 5 văn bản khác nhau, cần 4 phiếu để sửa Attribute. | Đầu phân loại đa nhãn học từ train xét lại Category của B. Có thể sửa cả Entity và Attribute. Ghi lại từng lần thay và lý do giữ nhãn. |

Ví dụ Laptop có cặp `trackpad` / `decent` mà B gán `KEYBOARD#GENERAL` thay vì `MOUSE#GENERAL`. Sau BM25, Laptop còn 84 cặp đúng A/O nhưng sai Category, Restaurant còn 16. Việc bộ sửa có cải thiện cF1 được kiểm tra riêng trên từng miền. [Phân tích lỗi và cơ sở phương pháp](../references/methods.md)

## Phép đo của bộ sửa Category trên dev

- **Tạo mẫu.** Mỗi cặp A/O tường minh trong một câu train là một mẫu, có thể có nhiều Category đúng. Tách nhóm theo văn bản đã chuẩn hóa, loại câu train trùng văn bản dev trong bước học bộ sửa. Encoder và B dùng checkpoint của vòng trước, khi checkpoint sinh bộ được chọn bằng cF1 dev. Đặc trưng dev của bộ sửa chỉ nhận câu và A/O của B.
- **Huấn luyện.** Với seed 42, dùng xấp xỉ 80% nhóm train để học đầu phân loại, 20% để chọn epoch và ngưỡng. Mạng có một lớp ẩn 256 chiều, dropout 0,15, BCE đa nhãn có trọng số, AdamW và batch 64. Lượt full chạy tối đa 35 epoch với patience 6. Các nhãn dương đến từ phần học. Mọi nhãn khác trong phần học đều tham gia làm mẫu âm cho cặp tương ứng.
- **Quyết định sửa.** Dùng khoảng cách giữa hai xác suất cao nhất. Chọn ngưỡng thấp nhất trên lưới đã định đạt ít nhất 90% đúng trên tối thiểu 20 cặp của phần hiệu chỉnh. Đây là độ đúng trên cặp A/O chuẩn của train. Lợi ích thực tế được đo trên cặp A/O mà B sinh ở dev. Khi không có ngưỡng đạt tiêu chí, khi một cặp vốn có nhiều Category dự đoán hoặc khi nhãn B chưa gặp trong phần học, giữ nhãn của B.
- **Đánh giá.** Cùng 200 ID dev cho hai cấu hình. Đối chiếu từng bộ để xác nhận A/O, VA, số lượng và thứ tự. Báo cF1, F1 A/C/O, số bộ khớp và số nhãn sửa đúng, sửa hỏng, đổi xong vẫn sai. Đơn vị chênh lệch là điểm trên thang 100. Smoke dùng 16 câu dev đầu tiên và tối đa 96 nhóm train để kiểm tra việc chạy.
- **Lưu kết quả.** Mỗi lượt có hai file dự đoán, `metrics.json`, `category_changes.jsonl`, hai log scorer, gold của tập đã chấm, `run_config.json`, trọng số `category_head.pt` và `dev_results.zip`. Cấu hình ghi các ID fit/hiệu chỉnh, lịch sử học, lưới ngưỡng và dấu vân tay của checkpoint, đặc trưng và đầu vào.
