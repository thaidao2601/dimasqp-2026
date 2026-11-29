# Quá trình chọn phương pháp cho DimASQP

Nhóm bắt đầu trên Laptop với FLAN‑T5-base sinh toàn bộ đầu ra và một đầu hồi quy dự đoán lại Valence–Arousal (VA). Phân tích lỗi cho thấy nhiều cặp Aspect–Opinion (A/O) đã tìm đúng vẫn bị gán sai Category. Từ đó, nhóm thử sửa cấu trúc trước khi quay lại bài toán VA, rồi so sánh cách huấn luyện riêng và chung hai miền. Các điểm dưới đây là cF1 trên dev tiếng Anh, thang 100, seed huấn luyện 42. [Giao thức cuối kỳ](final_protocol.md)

## 1. Từ hồi quy VA đến câu hỏi về bộ trích xuất

Ở lượt thử trên 256 câu train Laptop, mô hình sinh đạt 18,63 cF1. Thay hai số VA bằng đầu hồi quy đưa điểm lên 19,86. Khi dùng đủ 2.284 câu train sau lọc, hai cấu hình lần lượt đạt 28,50 và 29,29 trên cùng 200 câu dev. Hồi quy VA có tác dụng, nhưng cả hai bản full chỉ khớp **92 trong 317 bộ chuẩn** theo đủ ba trường Aspect, Category, Opinion (A/C/O). Với các bộ đó, kể cả khi VA hoàn hảo, cF1 cũng chỉ đạt 31,67, bằng F1 A/C/O. Pilot và full (`outputs/midterm/laptop_full_seed42/metrics/pilot_vs_full.json`) · So sánh bộ sinh, hồi quy và VA trung bình (`outputs/midterm/laptop_full_seed42/comparison_dev.json`)

Mô hình full đã tìm đúng **184 cặp A/O**. Chỉ 92 cặp trong số này khớp cả Category. Trong 133 cặp A/O chuẩn bị bỏ sót, có 101 cặp thuộc câu nhiều bộ. Hai nhóm lỗi dẫn đến hai hướng thử riêng: sửa nhãn Category của cặp đã có và tìm thêm những cặp còn thiếu. [Phân tích Laptop](../reports/experiments/laptop_dev_ablation.md) · [Phân tích các trường hợp bỏ sót](references/methods.md)

## 2. Chọn BM25 để sửa Attribute của các bộ đã sinh

Trên Laptop, tra Category phổ biến trong train theo cặp A/O hoặc Aspect đưa số bộ khớp từ 92 lên 95, đạt 29,39 cF1. Với BM25, nhóm giữ Entity dự đoán, tìm năm văn bản train khác nhau trong cùng miền có ví dụ thuộc Entity đó, rồi sửa Attribute nếu ít nhất bốn ví dụ đồng thuận. BM25 giữ nguyên các cặp A/O và VA, đưa số bộ khớp lên **100**, đạt **31,05**. Năm lượt đối chứng xáo thứ tự các ứng viên truy hồi đạt 26,84–28,89 cF1. Khi áp dụng cùng quy tắc trên Restaurant, số bộ khớp tăng từ **276 lên 282**, cF1 tăng từ **65,79 lên 67,17**. Dự đoán theo tần suất (`outputs/experiments/attribute_refinement/laptop/category_frequency_dev.jsonl`) · Đối chứng truy hồi Laptop (`outputs/experiments/attribute_refinement/laptop/attribute_control_scores.json`) · [Đối chiếu Restaurant](../reports/experiments/restaurant_dev_ablation.md)

## 3. Thử cú pháp, sửa Category và bổ sung cặp

Nhóm thêm các quan hệ phụ thuộc vào prompt để hỗ trợ FLAN‑T5 khi trong câu có nhiều ý kiến. Bốn cấu hình dưới đây tách được tác dụng của cú pháp và của BM25 trên mỗi miền. [Ablation Laptop](../reports/experiments/laptop_dev_ablation.md) · [Ablation Restaurant](../reports/experiments/restaurant_dev_ablation.md)

| Đầu vào và hậu xử lý | Laptop | Restaurant |
|---|---:|---:|
| FLAN‑T5-base, prompt gốc | 28,50 | 65,79 |
| FLAN‑T5-base, prompt gốc + BM25 | **31,05** | **67,17** |
| FLAN‑T5-base, prompt thêm cú pháp | 27,87 | 64,31 |
| FLAN‑T5-base, prompt thêm cú pháp + BM25 | 30,43 | 65,88 |

Trên Laptop, cú pháp giúp tăng từ 109 lên 113 cặp A/O đúng trong các câu nhiều bộ, nhưng số bộ khớp A/C/O trên toàn dev giảm từ 92 xuống 90 trước BM25. Prompt gốc + BM25 đạt điểm cao nhất ở cả hai miền trong **bốn cấu hình trên**. Nhóm giữ cấu hình này làm B và thử hai cách cải thiện tiếp.

| Phương án đã chấm | Laptop | Restaurant | Điều quan sát được |
|---|---:|---:|---|
| B + bộ phân loại sửa Category | 31,05 | 66,54 | Laptop giữ nguyên mọi nhãn. Trên Restaurant, bộ sửa khôi phục 5 nhãn đúng và làm sai 8 nhãn vốn đúng. |
| B + bổ sung cặp A/O từ checkpoint cú pháp | 31,22 | 67,48 | Hai checkpoint tìm thêm 5 bộ đúng trong 26 bộ bổ sung ở Laptop, và 15 trong 37 ở Restaurant. |

Phép ghép hai checkpoint có cF1 cao hơn B trên dev, nhưng làm giảm cPrecision ở cả hai miền. Khoảng bootstrap 95% cho mức tăng cF1 đều chứa 0. Nhóm giữ kết quả này để phân tích đánh đổi giữa tìm thêm bộ và dự đoán thừa, rồi cố định B dùng một checkpoint để đo riêng đóng góp của VA. [Bộ sửa Category](../reports/experiments/category_repair_dev.md) · Ghép hai checkpoint trên Laptop (`outputs/experiments/plain_syntax_ensemble/laptop/metrics_dev.json`) · Ghép hai checkpoint trên Restaurant (`outputs/experiments/plain_syntax_ensemble/restaurant/metrics_dev.json`)

Các phương án nhóm đã khảo sát và chưa có lượt chấm của nhóm gồm sinh năm lần rồi bỏ phiếu, học bộ lọc cho các bộ bổ sung, đưa ví dụ BM25 vào prompt, giải mã beam và hỗ trợ trích xuất bằng span. Điểm công bố của đội thi, nếu trích dẫn, được ghi cùng tên đội và tập họ đã chấm. [Danh mục phương pháp](references/methods.md) · [Thiết kế beam và span](archive/beam_search_and_spans.md)

## 4. Chốt B, I và phép so sánh huấn luyện chung

**B** dùng FLAN‑T5-base với prompt gốc, sau đó áp dụng BM25 cùng miền để xét sửa Attribute. **I** giữ các bộ của B và dùng đầu hồi quy hai đầu ra trên đặc trưng encoder đóng băng, cặp A/O và **Category sau BM25**. Bản ghép thử trên Laptop từng đạt 31,84 với đầu VA giữa kỳ nhận Category trước BM25. I cuối kỳ dùng Category sau BM25 và cùng một thiết kế cho Laptop và Restaurant. [Lịch sử hai biến thể VA](references/methods.md) · [Notebook hồi quy VA](../notebooks/03_va_regression_dev.ipynb)

Ở chế độ riêng, mỗi miền học một checkpoint sinh và một đầu VA. Ở chế độ chung, một checkpoint và một đầu VA học từ cả hai miền. Mỗi câu vẫn dùng chỉ mục BM25 của miền tương ứng. Micro chấm gộp dự đoán trên 400 câu. Macro là trung bình đều của hai cF1 miền. [Notebook huấn luyện chung](../notebooks/04_joint_training_dev.ipynb) · Kết quả full dev và log scorer (`outputs/experiments/joint_training/runs/joint_full_plain_seed42/comparison/dev_results.zip`)

| Dev | B riêng | I riêng | B chung | I chung | I chung trừ I riêng |
|---|---:|---:|---:|---:|---:|
| Laptop · 200 câu | 31,05 | 31,85 | 33,26 | 33,97 | +2,12 |
| Restaurant · 200 câu | 67,17 | 69,06 | 67,47 | 68,67 | −0,39 |
| Gộp 400 câu · micro | 51,44 | 52,86 | 52,51 | 53,50 | +0,64 |
| Trung bình hai miền · macro | 49,11 | 50,46 | 50,37 | 51,32 | +0,86 |

Trên cùng các bộ của B, hồi quy VA tăng cF1 ở cả hai miền, với cả hai chế độ huấn luyện. Khi chuyển từ I riêng sang I chung, khoảng tin cậy bootstrap ghép cặp 95% trên Laptop là **+0,20 đến +4,22** điểm. Trên Restaurant, khoảng tương ứng là **−2,82 đến +1,94** điểm, nên mức giảm 0,39 ở lượt này chưa đủ để kết luận huấn luyện chung luôn bất lợi cho Restaurant. Nhóm chốt hai câu hỏi cho đánh giá trên test: đầu VA có cải thiện B trên các bộ giữ cố định hay không, và lợi ích của huấn luyện chung thay đổi như thế nào giữa hai miền. [Giao thức và phạm vi kết luận](final_protocol.md)

## 5. Kiểm tra kết luận trên test

Trên 2.000 câu test, I chung vượt B chung 0,71 điểm micro khi giữ nguyên các bộ A/C/O. So với I riêng, I chung tăng 1,69 điểm ở Laptop và 0,57 điểm ở Restaurant. Mức tăng ở Restaurant có khoảng tin cậy 95% từ −0,58 đến +1,72 điểm. [Điểm test](../reports/final/test_metrics.json) · [Đối chiếu theo miền với cuộc thi](../reports/final/competition_comparison.csv)
