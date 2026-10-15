# Các phương pháp đã khảo sát cho DimASQP tiếng Anh

Tài liệu ghi lại các phương pháp nhóm đã tham khảo, cách áp dụng vào dự án và kết quả đối chiếu. Nhóm đã chốt hồi quy VA trên các bộ sau BM25 rồi đánh giá ở cả hai chế độ học riêng và chung. [Diễn biến nghiên cứu](../research_history.md) · [Giao thức đã chốt](../final_protocol.md)

Trong bốn cấu hình của vòng cú pháp, FLAN‑T5-base dùng prompt gốc + BM25 có cF1 dev cao nhất ở cả hai miền. Nhánh có cú pháp + BM25 đạt 30,43 ở Laptop và 65,88 ở Restaurant. Các điểm dưới đây dùng thang 100. [Bốn cấu hình Laptop](../../reports/experiments/laptop_dev_ablation.md) · [Bốn cấu hình Restaurant](../../reports/experiments/restaurant_dev_ablation.md)

| Mốc FLAN‑T5 gốc + BM25 | cF1 dev | A/C/O đúng trên các cặp A/O đúng | Cặp A/O chuẩn chưa tìm thấy | Trong số bỏ sót, thuộc câu nhiều bộ |
|---|---:|---:|---:|---:|
| Laptop | 31,05 | 100/184 | 133 | 101 |
| Restaurant | 67,17 | 282/298 | 110 | 99 |

## 1. Chấm lại toàn bộ Category trên cặp A/O đã tìm được

Sau BM25, Laptop còn 84 cặp đúng A/O nhưng sai Category. Trong đó, 66 cặp chỉ sai Attribute, 10 chỉ sai Entity và 8 sai cả hai. Ví dụ, ở `lap26_asqp_dev_14`, mô hình tìm đúng `trackpad`–`decent` nhưng gán `KEYBOARD#GENERAL` trong khi nhãn chuẩn là `MOUSE#GENERAL`. Quy tắc BM25 hiện tại giữ nguyên Entity nên không thể sửa trường hợp này. Trên Restaurant chỉ còn 16 lỗi Category trong 298 cặp A/O đúng. [Dự đoán Laptop](../../outputs/experiments/attribute_refinement/laptop/attribute_bm25_dev.jsonl) · [Nhãn chuẩn Laptop dev](../../outputs/midterm/laptop_full_seed42/evaluation_gold/laptop_dev.jsonl) · [Dự đoán Restaurant](../../outputs/experiments/attribute_refinement/restaurant/attribute_bm25_dev.jsonl)

Habib University huấn luyện mô hình đoán Entity từ câu và Aspect, sau đó đoán Attribute có điều kiện theo Entity. Một tiền lệ gần hơn là bản tiền công bố của Zhang và cộng sự. Họ học cách xếp hạng Category trên cặp A/O từ train rồi gắn nhãn cho các cặp dự đoán. [Affan và cộng sự, mục 4.3](https://aclanthology.org/2026.semeval-1.428.pdf#page=4) · [Zhang và cộng sự, mục 3.4](https://arxiv.org/html/2609.35293v1#S3.SS4)

**Đã chạy trên dev của hai miền.** Encoder FLAN‑T5 đóng băng biểu diễn câu, Aspect và Opinion. Đầu phân loại nhỏ chấm tất cả nhãn đã học của miền, kể cả nhãn thuộc Entity khác. Một cặp có thể mang nhiều nhãn dương trong train. Khi nhãn đứng đầu khác B, bộ sửa chỉ thay nếu chênh lệch giữa hai nhãn đầu đạt ngưỡng từ train. Các cặp đã có nhiều Category dự đoán được giữ nguyên. [Thiết kế thực nghiệm](../archive/category_repair_protocol.md) · [Kết quả và phân tích lỗi](../../reports/experiments/category_repair_dev.md)

## 2. Sinh nhiều lần và bỏ phiếu theo từng bộ

nchellwig lấy mẫu nhiều lần trên cùng một câu, đếm theo khóa `(Aspect, Category, Opinion)` và lấy trung bình riêng Valence và Arousal của các lần khớp. Trên DimASQP dev của họ, khi chuyển từ một lượt sang 5 rồi 10 lượt, cF1 Laptop lần lượt là 35,57 → 34,62 → 36,77. Restaurant đạt 75,17 → 75,30 → 75,39. Tác động phụ thuộc miền và số lượt sinh. [Hellwig và cộng sự, phụ lục C–D](https://aclanthology.org/2026.semeval-1.6.pdf#page=9) · [Mã bỏ phiếu của tác giả](https://github.com/NilsHellwig/nchellwig-dimabsa/blob/main/evaluate.py#L321-L404)

**Đề xuất chưa chạy.** Giữ checkpoint FLAN‑T5 gốc, lấy 5 mẫu ngẫu nhiên với seed cố định cho từng lượt. Mỗi lượt có tối đa một phiếu cho một khóa. Giữ khóa xuất hiện ít nhất 3/5, lấy trung bình VA trên các lượt khớp rồi áp dụng BM25 như mốc hiện tại. So với giải mã greedy và một lượt lấy mẫu, cùng hậu xử lý. Thử riêng phương án giữ các bộ greedy và chỉ bổ sung bộ mới đủ 3 phiếu. Đo precision, recall A/O trên câu nhiều bộ, cF1 và thời gian mỗi câu để thấy chi phí tìm thêm bộ đúng.

## 3. Hồi quy VA trên cấu trúc đã trích xuất

TeamLasse tách trích xuất A/C/O và dự đoán hai số VA. Bộ hồi quy XLM‑RoBERTa của họ nhận câu, Aspect và Opinion. Repo đã có một phương án nhẹ hơn dùng encoder FLAN‑T5 đóng băng và đầu hồi quy. Trên Laptop dev giữa kỳ, cùng 92 bộ khớp A/C/O, VA do FLAN‑T5 sinh đạt 28,50 cF1, đầu hồi quy đạt 29,29 và trung bình VA của train đạt 26,97. [Strothe, mục 3.2](https://aclanthology.org/2026.semeval-1.273.pdf#page=2) · [Kết quả giữa kỳ](../../outputs/midterm/laptop_full_seed42/comparison_dev.json)

**Đã chấm bổ sung trên Laptop dev.** FLAN‑T5 gốc sinh bộ, đầu hồi quy giữa kỳ nhận **A/C/O gốc** để cho VA, sau đó BM25 sửa Attribute. Ghép lại hai đầu ra đã lưu theo đúng ID và bộ tương ứng đạt **31,84 cF1**, cao hơn 0,79 điểm so với 31,05 của FLAN‑T5 gốc + BM25. Cả hai cùng đúng 100 bộ A/C/O, F1 A/C/O bằng 34,42. [VA của đầu hồi quy](../../outputs/midterm/laptop_full_seed42/predictions/I_laptop_dev.jsonl) · [Nhãn đã sửa bằng BM25](../../outputs/experiments/attribute_refinement/laptop/attribute_bm25_dev.jsonl)

**I hiện tại đã chạy trên cả hai miền.** Đầu hồi quy dùng đặc trưng encoder đóng băng của câu và cặp A/O, kết hợp với **Category sau BM25** khi suy luận. So với B trên full dev, Laptop đạt 31,85 thay cho 31,05 cF1 và Restaurant đạt 69,06 thay cho 67,17. Cấu hình gán VA trung bình của phần train dùng để học lần lượt đạt 29,42 và 65,66. [Notebook 03](../../notebooks/03_va_regression_dev.ipynb) · [Điểm và MAE Laptop](../../outputs/experiments/va_regression/laptop/full_seed42/metrics.json) · [Điểm và MAE Restaurant](../../outputs/experiments/va_regression/restaurant/full_seed42/metrics.json)

## Ba phương án thay cho năm lượt sinh ngẫu nhiên

**1. Bổ sung cặp A/O từ mô hình có cú pháp.** NYCU Speech Lab bỏ phiếu có trọng số theo khóa `(Aspect, Category, Opinion)`, rồi lấy trung bình V/A có trọng số trên các mô hình cùng chọn khóa. Họ thử trên Laptop và Restaurant **tiếng Trung**. Với hai đầu ra tiếng Anh đã lưu sau BM25, nhóm giữ mọi bộ của B (plain + BM25). Nếu nhánh cú pháp tìm được một cặp A/O chưa có trong B ở cùng câu, thêm từng bộ phân biệt của cặp đó với Category và VA của nhánh cú pháp. Có thể ghép trực tiếp hai file đã lưu. Với câu mới, mỗi checkpoint sinh một lượt. [Hsieh và cộng sự, mục 3.3–4.1](https://aclanthology.org/2026.semeval-1.203.pdf#page=3)

| Dev tiếng Anh | cF1 của B → sau khi ghép | Bộ đúng A/C/O trong số bộ thêm | Cặp A/O đúng ở câu nhiều bộ, B → sau khi ghép |
| --- | ---: | ---: | ---: |
| Laptop | 31,05 → 31,22 (+0,17) | 5/26 | 109/210 → 118/210 |
| Restaurant | 67,17 → 67,48 (+0,31) | 15/37 | 240/339 → 259/339 |

Ghép thêm bộ làm cPrecision giảm từ 34,17 xuống 32,67 ở Laptop và từ 73,31 xuống 69,77 ở Restaurant. Khoảng tin cậy 95% cho chênh lệch cF1, tính bằng 10.000 lần lấy mẫu lại ghép cặp theo câu, chứa 0 ở cả Laptop (−0,93 đến +1,44) và Restaurant (−0,83 đến +1,58). [Kết quả Laptop](../../outputs/experiments/plain_syntax_ensemble/laptop/metrics_dev.json) · [Kết quả Restaurant](../../outputs/experiments/plain_syntax_ensemble/restaurant/metrics_dev.json)

**2. Học cách lọc các bộ được đề xuất thêm.** Habib University thử mọi tổ hợp giữa các cụm Aspect và Opinion mô hình tìm được, rồi dùng bộ phân loại nhị phân để nhận diện cặp đúng. Họ dạy mô hình bằng cả cặp đúng và cặp ghép sai trong cùng câu. Đề xuất cho nhóm là chấm `(câu, A, C, O)` chỉ trên các bộ muốn thêm ở phương án 1. Dùng bộ đúng trong train làm mẫu dương. Tạo mẫu âm bằng cách ghép sai A/O hoặc thay C, đối chiếu với toàn bộ nhãn của câu để tránh gán âm cho bộ đúng. Chọn ngưỡng trên phần train giữ riêng theo văn bản. So với cách nhận hết bộ mới bằng số bộ thêm đúng, số bộ thêm sai và cF1. Phương án này giữ nguyên mọi Category của B và chưa được chạy. [Affan và cộng sự, mục 4.2.2](https://aclanthology.org/2026.semeval-1.428.pdf#page=4)

**3. Dùng BM25 chọn ví dụ trước khi sinh một lượt.** Takoyaki đưa câu train tương tự và các bộ chuẩn của câu đó vào prompt. Trong bảng 14 chấm lại trên test tiếng Anh, một cấu hình truy hồi dùng Gemini 3.0 Pro và 50 ví dụ đạt 40,39 cF1 Laptop và 64,62 Restaurant, so với 39,98 và 63,21 khi chọn ví dụ ngẫu nhiên. Để thử trên FLAN‑T5, dùng BM25 theo từ để chọn một ví dụ cùng miền, loại văn bản trùng câu đích. So với một ví dụ ngẫu nhiên và với prompt gốc. Cả ba dùng giải mã greedy, cùng hậu xử lý và giữ trọn câu đích trong ngân sách 256 token đầu vào. Đây là đề xuất chưa chạy trên checkpoint của nhóm. [Yamada và cộng sự, mục 3.1 và 4.1](https://aclanthology.org/2026.semeval-1.219.pdf#page=3) · [Bảng 14 của Takoyaki](https://aclanthology.org/2026.semeval-1.219.pdf#page=11) · [Cấu hình FLAN‑T5 hiện tại](../../notebooks/01_train_flan_t5.ipynb)
