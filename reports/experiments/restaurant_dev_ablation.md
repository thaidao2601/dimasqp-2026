# Kết quả Restaurant dev · seed 42

Bảng dưới đây dùng tên B và I của vòng cú pháp. [Phép so B và bộ sửa Category ở vòng kế tiếp](category_repair_dev.md)

FLAN‑T5 gốc + BM25 đạt **67,17 cF1**, cao nhất trong bốn cấu hình trên Restaurant dev. BM25 cải thiện cả hai mô hình. Gợi ý cú pháp giúp tìm thêm một cặp Aspect–Opinion (A/O) trong nhóm câu nhiều bộ, nhưng số bộ đúng cả Aspect, Category và Opinion (A/C/O) trên toàn dev giảm.

## Bốn cấu hình trên cùng 200 câu

Tập dev có 408 bộ chuẩn. Có 131 câu chứa ít nhất hai bộ, với tổng cộng 339 cặp A/O chuẩn. Các điểm F1 và cF1 dùng thang 100. Chênh lệch tính từ giá trị trước khi làm tròn.

| Cấu hình | Tổng bộ dự đoán | Cặp A/O đúng | A/O đúng ở câu nhiều bộ | Bộ A/C/O đúng | F1 A/C/O | cF1 chính thức |
|---|---:|---:|---:|---:|---:|---:|
| FLAN‑T5 gốc | 345 | 298 | 240/339 | 276 | 73,31 | 65,79 |
| FLAN‑T5 gốc + BM25 | 345 | 298 | 240/339 | 282 | 74,90 | **67,17** |
| B có cú pháp | 350 | 296 | 241/339 | 271 | 71,50 | 64,31 |
| I có cú pháp + BM25 | 350 | 296 | 241/339 | 278 | 73,35 | 65,88 |

## Vì sao điểm thay đổi?

- **Cú pháp.** Trong nhóm câu nhiều bộ, B có cú pháp tìm thêm 19 cặp A/O đúng và mất 18 cặp mà B gốc tìm được. Recall của nhóm tăng từ 70,80% lên 71,09%. Trên toàn dev, precision A/O giảm từ 86,38% xuống 84,57% và cF1 giảm 1,47 điểm.
- **Lỗi định dạng tập trung ở một số câu.** B gốc có 1 đầu ra JSON không phục hồi được, B có cú pháp có 6. Trên 5 câu chỉ B có cú pháp gặp lỗi này, B gốc tìm đúng 8 bộ A/C/O trong 21 bộ chuẩn. Trên 194 câu mà cả hai đọc được JSON, B có cú pháp tìm đúng 271 bộ, B gốc tìm đúng 268. Bảng chính tính đủ 200 câu, kể cả các dự đoán rỗng. [Log B gốc](../../outputs/dimabsa/runs/restaurant_full_plain_seed42/baseline_parser_audit.json) · [Log B có cú pháp](../../outputs/dimabsa/runs/restaurant_full_syntax_seed42/baseline_parser_audit.json)
- **BM25.** Dùng quy tắc đã áp dụng cho Laptop: chỉ mục lấy từ train cùng miền, truy hồi theo Entity dự đoán, cần ít nhất 4/5 ví dụ đồng thuận để thay Attribute. Trên B gốc, 7 nhãn đổi gồm 6 sửa đúng và 1 vẫn sai (+1,39 cF1). Trên B có cú pháp, 10 nhãn đổi gồm 7 sửa đúng và 3 vẫn sai (+1,57 cF1). Không bộ đúng nào bị sửa hỏng trong hai lượt Restaurant. Ví dụ, ở câu dev 53, cả hai mô hình đều trích đúng cặp `options`–`limited`. BM25 sửa `FOOD#QUALITY` thành nhãn chuẩn `FOOD#STYLE_OPTIONS`. [Dự đoán gốc + BM25](../../outputs/experiments/attribute_refinement/restaurant/attribute_bm25_dev.jsonl) · [Dự đoán cú pháp + BM25](../../outputs/experiments/attribute_refinement/restaurant/syntax_attribute_bm25_dev.jsonl)

## Phạm vi kết luận

Bootstrap ghép cặp theo câu trên dev (10.000 mẫu, seed 42) cho khoảng 95% của chênh lệch cF1 là −4,00 đến +0,98 điểm khi thêm cú pháp vào mô hình gốc, +0,44 đến +2,57 điểm khi thêm BM25 vào mô hình gốc, và +0,49 đến +2,82 điểm khi thêm BM25 vào mô hình có cú pháp. Các khoảng này giữ cố định hai checkpoint. Đánh giá khả năng khái quát sang dữ liệu mới cần kết quả trên test với cấu hình đã chốt.

**Đối chiếu hai miền.** Trên Laptop dev, BM25 tăng 2,55 điểm trên B gốc và 2,57 điểm trên B có cú pháp. Ở cả Laptop và Restaurant, cấu hình gốc + BM25 đạt cF1 dev cao nhất. [Kết quả Laptop](laptop_dev_ablation.md)

## Kiểm tra đầu vào và checkpoint

Hai lượt huấn luyện dùng cùng FLAN‑T5-base, seed 42, 1.448 câu train sau lọc và 910 bước tối ưu. Cả hai chọn checkpoint bước 910. Bản plain ghi nhận 0 quan hệ cú pháp. Bản syntax giữ 876 quan hệ trên 198/200 câu dev. File dự đoán của mỗi lượt chứa đúng 200 ID duy nhất. Đã đối chiếu nhãn dev lưu trong run với nguồn chính thức, xác minh SHA‑256 của train/dev và bộ chấm, rồi chạy script Subtask 3 trên cả bốn file dự đoán. [Run plain](../../outputs/dimabsa/runs/restaurant_full_plain_seed42/) · [Run syntax](../../outputs/dimabsa/runs/restaurant_full_syntax_seed42/)
