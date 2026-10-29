# Thí nghiệm cú pháp và BM25 của Nhóm 13

Bản lưu của vòng thực nghiệm cú pháp. Ký hiệu B và I trong tài liệu này dùng cho vòng đó. [Giao thức B và I đã chốt](../final_protocol.md)

**Đề tài cuối kỳ.** Trích xuất bộ bốn cảm xúc theo khía cạnh trên đánh giá Laptop và Restaurant tiếng Anh bằng FLAN‑T5, gợi ý cú pháp và hiệu chỉnh thuộc tính bằng BM25.

**Hai câu hỏi nghiên cứu.** Bổ sung quan hệ cú pháp có giúp FLAN‑T5 tìm đủ cặp Aspect–Opinion (A/O) trong câu nhiều ý kiến? Trên các bộ do mô hình này sinh, BM25 có giúp gán đúng thuộc tính và tăng continuous F1 (cF1)? Nhóm dùng dev để phát triển phương pháp và dành test cho đánh giá cuối.

Đề tài tiếp tục SemEval-2026 Task 3, Track A, Subtask 3 (DimASQP). Đầu vào là câu đánh giá và lĩnh vực. Đầu ra là danh sách bộ bốn gồm cụm khía cạnh (Aspect), loại khía cạnh (Category), cụm từ thể hiện ý kiến (Opinion) và hai điểm Valence–Arousal (VA). Mỗi bộ thể hiện người viết đánh giá điều gì, về mặt nào, bằng lời nào và với sắc thái cảm xúc ra sao. [Mô tả chính thức của ban tổ chức](https://github.com/DimABSA/DimABSA2026#subtask-3-dimensional-aspect-sentiment-quad-prediction-dimasqp)

## 1. Vấn đề nhìn thấy từ kết quả giữa kỳ

Nhóm đã huấn luyện thử FLAN-T5 trên 256 câu laptop. Bản B sinh toàn bộ bộ bốn. Bản I dùng lại các bộ Aspect–Category–Opinion (A/C/O) của B và dự đoán lại VA bằng hồi quy. Trên 200 câu dev, cF1 tăng từ 18,63% lên 19,86%, còn F1 A/C/O của cả hai là 21,72%.

Đối chiếu dự đoán B sau kiểm tra đầu ra với nhãn chuẩn của cùng 200 câu cho kết quả dưới đây. Một bộ được tính là khớp A/C/O khi cả ba trường khớp trong cùng câu.

| Nhóm câu theo số bộ chuẩn | Số câu | Số bộ chuẩn | Số bộ khớp A/C/O | Tỷ lệ tìm lại được |
| --- | ---: | ---: | ---: | ---: |
| Một bộ | 107 | 107 | 37 | 34,58% |
| Từ hai bộ trở lên | 93 | 210 | 16 | 7,62% |

Trong 200 câu, B trả về một bộ hợp lệ cho 171 câu và danh sách rỗng cho 29 câu. Có 113 bộ chuẩn mà B tìm được đúng cặp Aspect–Opinion, nhưng chỉ 53 bộ khớp cả Category. Hai quan sát này cho thấy cần theo dõi đồng thời **số ý kiến bị bỏ sót** và **số cặp đúng bị gán sai loại**. Đây là kết quả một lần chạy thử. Mục 2 ghi kết quả sau huấn luyện đầy đủ.

## 2. Kết quả B-full và thử nghiệm Category trên dev laptop

B-full đã huấn luyện trên 2.284 câu. Trên 200 câu dev, trong 317 cặp A/O chuẩn, B tìm đúng 184 cặp. Có 92 cặp đúng cả Category, 92 cặp đúng A/O nhưng sai Category và 133 cặp chuẩn bị bỏ sót. Trên tập này mỗi cặp A/O chỉ có một Category chuẩn trong cùng câu.

Thử nghiệm đầu tiên dùng tần suất Category trong các bộ có Aspect và Opinion tường minh ở tập train laptop. Với từng cặp do B sinh, ưu tiên tra theo cặp A/O rồi tra theo Aspect. Chỉ dùng Category phổ biến nhất nếu nhãn đó xuất hiện trong ít nhất ba câu train và chiếm ít nhất 80% lượt nhãn của khóa tra. Các số dưới đây dùng VA do B sinh.

| Trên cùng 200 câu dev laptop | B-full | B-full + tra Category |
| --- | ---: | ---: |
| Bộ khớp A/C/O trên 317 bộ chuẩn | 92 | 95 |
| F1 A/C/O | 31,67% | 32,70% |
| Recall A/C/O ở câu nhiều bộ | 43/210 (20,48%) | 46/210 (21,90%) |
| cF1 chính thức | 28,50% | 29,39% |

Quy tắc đổi 4 Category, sửa đúng 3 và còn sai 1. Cả hai bản đều sinh 264 bộ, khớp 184 cặp A/O và dùng cùng VA cho từng cặp. Đây là kết quả dev của một checkpoint. Để chạy lại từ thư mục dự án với dữ liệu và output Kaggle đã tải:

```powershell
.\.venv\Scripts\python.exe scripts/refine_categories_by_frequency.py data/raw/eng_laptop_train_alltasks.jsonl outputs/midterm/laptop_full_seed42/predictions/B_laptop_dev.jsonl outputs/experiments/attribute_refinement/laptop/category_frequency_dev.jsonl
.\.venv\Scripts\python.exe outputs/dimabsa/cache/official/metrics_subtask_1_2_3.py -t 3 -p outputs/experiments/attribute_refinement/laptop/category_frequency_dev.jsonl -g outputs/midterm/laptop_full_seed42/evaluation_gold/laptop_dev.jsonl
```

## 3. Thiết kế B và I đã chốt

Trong phần cuối kỳ, **B gốc** là mô hình FLAN‑T5 ở mục 2, **B** là FLAN‑T5 học từ câu có thêm quan hệ cú pháp, và **I** là chính đầu ra của B được kiểm tra lại thuộc tính bằng BM25. File `I_laptop_dev.jsonl` của đợt giữa kỳ chứa kết quả hồi quy VA. Khi tổng hợp thí nghiệm mới, dùng tên phương pháp và đường dẫn riêng cho từng bản dự đoán.

| Giai đoạn | Pipeline B | Pipeline I |
| --- | --- | --- |
| Pre-processing | Tạo đầu vào gồm chỉ dẫn, miền, nguyên văn câu và các quan hệ cú pháp rút từ câu. | Cùng đầu vào với B. |
| In-processing | Fine-tune `google/flan-t5-base` sinh danh sách JSON gồm Aspect, Category, Opinion, VA. | Dùng dự đoán đã lưu của cùng checkpoint B. |
| Post-processing | Dùng quy trình kiểm tra JSON, cụm từ, Category, VA và gộp bộ trùng của B gốc. | Thêm bước tra cứu train để sửa phần Attribute trong `Entity#Attribute`. |

**Cơ sở của B.** Kirito biểu diễn bốn quan hệ phụ thuộc `nsubj`, `amod`, `acomp`, `dobj` bằng văn bản đưa vào prompt. B của nhóm dùng ý tưởng này trên FLAN‑T5 và bổ sung `conj` để thể hiện các từ đồng cấp. Ví dụ Laptop dev 20 có “Keyboard is solid and ergonomic”. B gốc tìm được cặp (Keyboard, solid) và bỏ sót (Keyboard, ergonomic). Quan hệ giữa hai tính từ là thông tin nhóm muốn mô hình học sử dụng. Hiệu quả của riêng `conj` cần phép so sánh bốn và năm loại quan hệ nếu báo cáo đưa ra kết luận riêng về nó. [Bài báo của kirito, mục 3.2 và Bảng 3](https://aclanthology.org/2026.semeval-1.125.pdf)

**Cơ sở của I.** Takoyaki dùng BM25 để truy hồi ví dụ cho prompt. Nhóm dùng truy hồi ở bước hậu xử lý, chỉ can thiệp vào Attribute của các bộ mà B đã sinh. Trên Laptop dev, có 74 cặp B gốc tìm đúng A/O và Entity nhưng sai Attribute. Trong 133 cặp A/O chuẩn B gốc bỏ sót, 101 cặp nằm ở câu có nhiều bộ. Hai con số dẫn đến hai phép đo riêng cho cú pháp và BM25. [Bài báo của Takoyaki](https://aclanthology.org/2026.semeval-1.219/)

## 4. Quy trình thực hiện trên train và dev

1. **Cố định dữ liệu và mốc đối chứng.** Làm Laptop trước rồi lặp lại trên Restaurant. Dùng đúng tập train sau khi loại các bộ có Aspect/Opinion NULL và gộp bộ trùng A/C/O bằng cách lấy VA trung bình. Có 2.284 câu train Laptop và 1.448 câu train Restaurant sau xử lý. Chấm toàn bộ dev chính thức của từng miền. Laptop có 200 câu, 317 bộ chuẩn, trong đó 93 câu nhiều bộ chứa 210 bộ. Restaurant có 200 câu, 408 bộ chuẩn, trong đó 131 câu nhiều bộ chứa 339 bộ. Lưu cùng danh sách ID và phiên bản dữ liệu cho mọi cấu hình.
2. **Triển khai tiền xử lý cú pháp.** Dùng bộ phân tích phụ thuộc tiếng Anh, đề xuất spaCy với `en_core_web_sm`, ghi phiên bản bộ phân tích và model. Đọc đúng trường Text, lọc năm quan hệ ở mục 3 và nối sau câu gốc dưới dạng `quan_hệ(từ_chính, từ_phụ_thuộc)` theo thứ tự xuất hiện. Nếu không có cạnh phù hợp thì dùng đầu vào gốc. Dùng cùng hàm tạo input cho train và suy luận. Dùng tokenizer FLAN‑T5 đếm token, ưu tiên toàn bộ câu gốc, chỉ thêm trọn các cạnh còn vừa giới hạn 256 token. Ghi tỷ lệ câu có gợi ý, số cạnh giữ/bỏ do giới hạn. Kiểm tra thủ công một số câu nhiều ý kiến trước khi huấn luyện. [Mô hình tiếng Anh của spaCy](https://spacy.io/models/en)
3. **Huấn luyện B.** Thêm tùy chọn bật/tắt cú pháp vào hàm `text_input` của notebook full. Ghi tùy chọn, phiên bản parser và tập quan hệ vào cấu hình dùng nhận diện checkpoint. Mỗi nhánh khởi tạo từ cùng revision FLAN‑T5-base, dùng seed 42, input/target 256/640 token, learning rate 5e-5, batch hiệu dụng 16, tối đa 10 epoch, greedy decoding. Chọn checkpoint theo cùng quy tắc cF1 dev **trước BM25**, đánh giá mỗi 200 bước, patience 3. Mỗi miền cần hai checkpoint cho một seed. Có thể dùng lại B gốc Laptop, do đó còn ba lượt huấn luyện cho hai miền khi học riêng. [Notebook full](../../notebooks/archive/midterm/flan_t5_full.ipynb) · [Cấu hình mốc Laptop](../../outputs/midterm/laptop_full_seed42/run_config.json)
4. **Chạy I trên dự đoán đã lưu.** Sửa script BM25 để nhận đường dẫn train, câu dev, file dự đoán và file đầu ra, vì hiện các đường dẫn đang cố định cho Laptop. Lập chỉ mục từ các bộ tường minh trong train cùng miền. Truy vấn bằng câu gốc, Aspect và Opinion dự đoán, lọc theo Entity dự đoán. Lấy tối đa năm văn bản train khác nhau, bỏ văn bản trùng câu đang dự đoán. Khi đủ năm và có ít nhất bốn phiếu cùng Attribute thì thay Attribute. Các trường hợp còn lại giữ dự đoán ban đầu, kể cả A/O có nhiều Category dự đoán trong cùng câu. Kiểm tra theo ID rằng số bộ, A/O, Entity và VA của từng bộ được giữ nguyên. [Script BM25 hiện có](../../scripts/refine_attributes_bm25.py)
5. **Chấm và phân tích dev.** Chạy bốn cấu hình ở mục 5. Lưu mỗi dòng dự đoán theo ID, cấu hình, điểm chính thức và bảng lỗi. Chia nhóm một/nhiều bộ bằng gold sau khi đã sinh dự đoán. Với B mới, xem cả các cặp mới tìm đúng lẫn các cặp đúng trước đây nay bị mất. Với I, thống kê số nhãn sửa đúng, sửa hỏng và đổi xong vẫn sai. Chọn ví dụ đại diện từ cả hai miền để giải thích kết quả.
6. **Chốt phương pháp trước test.** Ghi lại checkpoint, parser, quy tắc rút gọn đầu vào, chỉ mục train, tham số BM25 và cách chấm đã chọn bằng dev. Nếu làm cả thí nghiệm học gộp Laptop + Restaurant như kế hoạch nhóm, chạy sau bảng học riêng, báo kết quả trên từng miền và dùng chỉ mục BM25 theo miền. Khi các lựa chọn đã được chốt, mới sinh dự đoán test và dùng gold test để chấm. Kết quả dev phục vụ phát triển, kết quả test phục vụ đánh giá cuối và so sánh với các đội.

## 5. Bảng bỏ từng thành phần và cách đọc kết quả

Mỗi miền dùng cùng bốn cấu hình, học riêng trên train của miền đó với seed 42. Bảng ghi cF1 dev trên thang 100, chấm bằng script Subtask 3 của ban tổ chức. [Kết quả Laptop](../../reports/experiments/laptop_dev_ablation.md) · [Kết quả Restaurant](../../reports/experiments/restaurant_dev_ablation.md)

| Cấu hình | Cú pháp | BM25 | cF1 Laptop dev | cF1 Restaurant dev |
| --- | :---: | :---: | ---: | ---: |
| B gốc | Tắt | Tắt | 28,50 | 65,79 |
| I bỏ cú pháp | Tắt | Bật | 31,05 | 67,17 |
| B mới, cũng là I bỏ BM25 | Bật | Tắt | 27,87 | 64,31 |
| I đầy đủ | Bật | Bật | 30,43 | 65,88 |

- **Hiệu quả của cú pháp.** So B mới với B gốc bằng recall A/O ở câu có ít nhất hai bộ chuẩn, tính số cặp A/O khớp chia cho số cặp A/O chuẩn phân biệt theo từng câu. Đo thêm precision A/O toàn dev, F1 A/C/O và cF1. Mốc Laptop là 109/210 cặp đúng ở nhóm nhiều bộ (51,90%); tính điểm theo cùng quy ước chuẩn hóa chữ hoa/thường của scorer. Nếu tìm thêm nhiều cặp nhưng precision hoặc cF1 giảm thì báo rõ đánh đổi.
- **Hiệu quả của BM25.** So I đầy đủ với B mới trên cùng đầu ra sinh. Đo chênh lệch F1 A/C/O và cF1. Trên B gốc Laptop, BM25 đã tăng số bộ đúng A/C/O từ 92 lên 100, F1 A/C/O từ 31,67 lên 34,42 và cF1 từ 28,50 lên 31,05. Trong 30 nhãn thay đổi, 11 nhãn từ sai thành đúng, 3 nhãn từ đúng thành sai và 16 nhãn vẫn sai. Đo lại trên B mới vì các bộ mà B sinh có thể thay đổi. [Đối chứng Laptop dev](../../outputs/experiments/attribute_refinement/laptop/attribute_control_scores.json)
- **Hiệu quả tổng hợp và khi bỏ từng bước.** So I đầy đủ với B gốc để lấy mức tăng tổng. Lấy điểm I đầy đủ trừ điểm I bỏ cú pháp, rồi trừ riêng điểm I bỏ BM25 để lấy mức đóng góp của từng thành phần khi thành phần kia đang bật. Ghi chênh lệch bằng điểm phần trăm, báo riêng Laptop và Restaurant. Có thể dùng bootstrap ghép cặp theo câu để ước lượng khoảng tin cậy cho chênh lệch cF1 trên cùng một lần huấn luyện.

## 6. Sản phẩm cuối kỳ

Yêu cầu về slide, báo cáo và phần ghi nhận đóng góp của từng thành viên được lưu trong [mốc môn học](course_milestones.md). [Kế hoạch hai miền ban đầu](two_domain_plan.md) ghi mục tiêu so sánh học riêng và học chung.

- Notebook Kaggle huấn luyện và đánh giá, có ô nhập câu mới, chọn lĩnh vực phù hợp với mô hình rồi xem từng bộ kết quả.
- Bảng bỏ từng thành phần trên dev của cả hai lĩnh vực, bảng test sau khi chốt phương pháp, và bảng so sánh học riêng/học chung theo kế hoạch nhóm. Kèm ví dụ đầu ra và phân tích lỗi thực tế.
- Slide và báo cáo tối thiểu 15 trang, trình bày từ lỗi giữa kỳ đến thay đổi kỹ thuật, kết quả đo và đóng góp thực tế của từng thành viên vào báo cáo.
