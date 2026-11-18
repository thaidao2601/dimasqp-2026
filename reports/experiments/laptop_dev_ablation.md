# Kết quả Laptop dev · seed 42

Bảng dưới đây dùng tên B và I của vòng cú pháp. [Phép so B và bộ sửa Category ở vòng kế tiếp](category_repair_dev.md)

Cùng 200 câu và 317 bộ chuẩn. Cả hai mô hình dùng FLAN‑T5-base. Mô hình có cú pháp thêm các quan hệ phụ thuộc vào câu đầu vào. Bước BM25 dùng ví dụ train cùng Entity và ngưỡng đồng thuận 4/5 để sửa Attribute trên dự đoán đã sinh. F1 và cF1 hiển thị trên thang 100.

| Cấu hình | Tổng bộ dự đoán | Cặp A/O đúng | A/O đúng ở câu nhiều bộ | Bộ A/C/O đúng | F1 A/C/O | cF1 chính thức |
|---|---:|---:|---:|---:|---:|---:|
| FLAN‑T5 gốc | 264 | 184 | 109/210 | 92 | 31,67 | 28,50 |
| FLAN‑T5 gốc + BM25 | 264 | 184 | 109/210 | 100 | 34,42 | 31,05 |
| B có cú pháp | 269 | 188 | 113/210 | 90 | 30,72 | 27,87 |
| I có cú pháp + BM25 | 269 | 188 | 113/210 | 98 | 33,45 | 30,43 |

**Tác dụng của cú pháp.** Trong nhóm câu nhiều bộ, B có cú pháp tìm thêm 9 cặp đúng và mất 5 cặp mà B gốc đã tìm đúng. Recall A/O của nhóm này tăng từ 51,90% lên 53,81%. Trên toàn dev, số cặp đúng A/O nhưng sai Category tăng từ 92 lên 98. Chênh lệch cF1 giữa B có cú pháp và B gốc là −0,64 điểm.

**Tác dụng của BM25.** Trên B có cú pháp, BM25 đổi 29 nhãn Attribute. Có 10 bộ được sửa đúng, 2 bộ từ đúng thành sai và 17 bộ vẫn sai. Bước này đem lại +2,57 điểm cF1. Khi bật BM25 ở cả hai nhánh, nhánh có cú pháp thấp hơn nhánh gốc 0,62 điểm cF1. Chênh lệch lấy từ số chưa làm tròn.

**Phạm vi kết luận.** Đây là kết quả phát triển trên một miền và một seed. Bootstrap ghép cặp theo câu (10.000 mẫu, seed 42) cho khoảng 95% của chênh lệch cF1 là [−3,54; +2,05] khi thêm cú pháp vào B gốc và [+0,72; +4,63] khi thêm BM25 vào B có cú pháp. Hai khoảng này mô tả biến động khi lấy mẫu lại câu dev với các checkpoint đã chọn.

[Checkpoint và kết quả B có cú pháp](../../outputs/dimabsa/runs/laptop_full_syntax_seed42/) · [Dự đoán I có cú pháp + BM25](../../outputs/experiments/attribute_refinement/laptop/syntax_attribute_bm25_dev.jsonl) · [Dự đoán B gốc](../../outputs/midterm/laptop_full_seed42/predictions/B_laptop_dev.jsonl) · [Dự đoán B gốc + BM25](../../outputs/experiments/attribute_refinement/laptop/attribute_bm25_dev.jsonl)
