# So sánh B và B + bộ sửa Category trên dev

Cùng 200 câu mỗi miền và seed 42. B là FLAN‑T5 plain + BM25. Đầu phân loại mới dùng đặc trưng đóng băng của cùng encoder. Chọn epoch và ngưỡng bằng các nhóm văn bản giữ lại trong train, sau đó chấm cả hai đầu ra bằng scorer chính thức Subtask 3. F1 và cF1 trong bảng ở thang 100. [Thiết kế](../../docs/archive/category_repair_protocol.md) · [Notebook 02](../../notebooks/02_category_repair_dev.ipynb)

| Miền | Cấu hình | Số bộ dự đoán | Đúng A/O | Đúng A/C/O | F1 A/C/O | cF1 | Δ cF1 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Laptop | B | 264 | 184 | 100 | 34,42 | 31,05 | |
| Laptop | B + bộ sửa | 264 | 184 | 100 | 34,42 | 31,05 | 0,00 |
| Restaurant | B | 345 | 298 | 282 | 74,90 | 67,17 | |
| Restaurant | B + bộ sửa | 345 | 298 | 279 | 74,10 | 66,54 | −0,63 |

## Đối chiếu với các lượt full trên Kaggle

Hai gói Kaggle cùng dùng seed 42 và mỗi gói có đủ 200 ID dev của miền tương ứng. Chấm lại cả bốn file dự đoán với gold gốc và bộ chấm chính thức cho đúng các điểm trong bảng. Khi nạp lại bộ sửa đã lưu của từng miền, từng bộ dự đoán khớp với file xuất trên Kaggle và với lượt chạy cục bộ. [Kết quả Kaggle Laptop](../../outputs/experiments/category_repair/laptop/kaggle_full_seed42/full_seed42/metrics.json) · [Kết quả Kaggle Restaurant](../../outputs/experiments/category_repair/restaurant/kaggle_full_seed42/full_seed42/metrics.json)

Trên Restaurant, 22 lần đổi nhãn nằm trong 17 câu. Bootstrap ghép cặp theo câu trên dev (10.000 lần lấy mẫu, seed 42) cho khoảng 95% của chênh lệch cF1 **từ −2,61 đến +1,17 điểm** với hai mô hình đã huấn luyện. Khoảng này chứa 0. Trên Laptop, hai cấu hình cho cùng dự đoán ở cả 200 câu. [Các nhãn đã đổi trên Restaurant](../../outputs/experiments/category_repair/restaurant/kaggle_full_seed42/full_seed42/category_changes.jsonl)

## Lỗi Category theo miền

**Laptop.** Trên 264 bộ dự đoán, bộ phân loại đồng ý với B ở 158 bộ và đề xuất nhãn khác ở 106 bộ. Cả 106 bộ đều dưới ngưỡng chênh lệch 0,60, nên hai file dự đoán cho cùng kết quả. B có 100 bộ khớp trên 317 bộ chuẩn. [Điểm và thống kê quyết định](../../outputs/experiments/category_repair/laptop/full_seed42/metrics.json) · [Đường hiệu chỉnh](../../outputs/experiments/category_repair/laptop/full_seed42/run_config.json)

**Restaurant.** Với ngưỡng 0,10, bộ sửa thay 22 nhãn. Có 5 nhãn sai được sửa đúng, 8 nhãn đúng bị sửa hỏng, 2 nhãn đổi xong vẫn sai và 7 lần đổi thuộc cặp A/O chưa khớp gold. Số bộ đúng giảm từ 282 xuống 279 trên 408 bộ chuẩn. Ví dụ, ở câu dev 31, cặp `place` / `super fast` được sửa đúng thành `SERVICE#GENERAL`. Ở câu dev 4, `rolls` / `reasonably priced` đang đúng `FOOD#PRICES` lại bị đổi sang `FOOD#STYLE_OPTIONS`. [Điểm chính thức](../../outputs/experiments/category_repair/restaurant/full_seed42/metrics.json) · [Từng nhãn thay đổi](../../outputs/experiments/category_repair/restaurant/full_seed42/category_changes.jsonl)

**Diễn giải.** Mục tiêu hiệu chỉnh 90% đo độ đúng của nhãn đầu trên cặp chuẩn trong train. Khi ra dev, lợi ích phụ thuộc vào khả năng chọn đúng nhãn ở những trường hợp mà đầu phân loại và B bất đồng. Với cấu hình và seed này, B là mốc nên dùng cho vòng tiếp theo. Kết quả trên test dành cho phương pháp đã chốt. [Kết quả cú pháp Laptop](laptop_dev_ablation.md) · [Kết quả cú pháp Restaurant](restaurant_dev_ablation.md)
