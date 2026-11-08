# Kế hoạch DimASQP: làm sâu hai miền và so sánh huấn luyện riêng/chung

Cập nhật: **31/10/2026**. Trạng thái: đã có notebook, pilot B/I laptop và slide giữa kỳ; chưa huấn luyện toàn bộ dữ liệu hoặc đánh giá test.

> Bản kế hoạch này ghi lại phạm vi hai miền đã chốt tháng 10. Câu hỏi nghiên cứu và thí nghiệm hiện tại được trình bày trong [hướng cuối kỳ của nhóm](../final_protocol.md). Đề xuất thử beam search trước đây nằm trong [lộ trình full, beam và span](beam_search_and_spans.md).

> **Yêu cầu môn học:** giữa kỳ giới thiệu đề tài/phương pháp/mục tiêu; cuối kỳ trình bày kết quả triển khai và nộp báo cáo tối thiểu 15 trang, nêu rõ đóng góp từng thành viên vào báo cáo. Xem [mốc giữa kỳ và cuối kỳ](course_milestones.md) để phân biệt yêu cầu giảng viên với mục tiêu triển khai đề xuất. Các mốc này dùng để điều chỉnh lộ trình tuần tham khảo bên dưới.

> **Sau audit GitHub:** xem [đề xuất pipeline và bằng chứng dữ liệu](midterm_pipelines.md). Improved ưu tiên hiện tại là giữ tuple baseline và thay VA bằng head hồi quy; target gọn trở thành phương án phụ. Cần pilot trên dev để kiểm chứng.

> **Phương án đã đồng ý cho giữa kỳ:** một bộ code dùng chung, triển khai và chạy L-B/L-I; cuối kỳ mở rộng R-B/R-I và J-B/J-I. Mục 9–11 của tài liệu pipeline làm rõ training/inference, head hồi quy và các thử nghiệm MeanVA/I-mix bổ sung.

Kế hoạch tháng 10 mở rộng từ [phương án Laptop ban đầu](laptop_plan.md) sang **Subtask 3, tiếng Anh, laptop và nhà hàng**.

## 1. Mục tiêu và giới hạn phạm vi

Tên đề tài đề xuất: **“Trích xuất cảm xúc liên tục theo khía cạnh trong đánh giá laptop và nhà hàng: cải tiến dự đoán VA và so sánh huấn luyện riêng miền với đa miền.”**

Đồ án gồm hai phần nối tiếp:

1. **Làm sâu từng miền:** khảo sát dữ liệu, xây baseline, kiểm chứng cải tiến, đánh giá đầy đủ và phân tích lỗi riêng cho laptop/nhà hàng.
2. **Nghiên cứu học chung:** dùng cùng phương pháp cho một mô hình học cả hai miền, so sánh với hai mô hình chuyên biệt.

Dùng chung code, backbone và schema để kiểm soát khối lượng. Dự kiến **6 hệ thống đánh giá: 3 lần fine-tune bộ sinh và 3 lần fit head hồi quy nhẹ**, bắt đầu với một seed; số seed và thời lượng thực tế phụ thuộc benchmark tài nguyên. Không yêu cầu thêm tiếng Việt, thu thập dữ liệu mới hoặc phát minh kiến trúc mới để hoàn thành phạm vi này.

Lộ trình tham khảo 6–8 tuần, điều chỉnh theo hạn môn học. GPU, số thành viên và ngân sách vẫn cần được ghi nhận khi bắt đầu.

## 2. Các câu hỏi nghiên cứu

| Mã | Câu hỏi | Bằng chứng cần có |
| --- | --- | --- |
| RQ1 | Baseline thực hiện DimASQP ở từng miền ra sao, lỗi chủ yếu nằm ở đâu? | cF1, F1 phần rời rạc, sai số VA và ví dụ lỗi cho từng miền |
| RQ2 | Thay VA sinh bằng token bằng VA từ head hồi quy có cải thiện chất lượng không? | Giữ cùng các tuple baseline, so cF1 và sai số VA; báo chi phí fit head bổ sung |
| RQ3 | Mô hình học chung hai miền có tốt hơn mô hình học riêng không? | So sánh riêng/chung trên cùng test của từng miền, dưới cùng phiên bản phương pháp |

RQ3 là câu hỏi về **huấn luyện riêng miền so với huấn luyện chung** đã trao đổi. Không mặc định học chung phải tốt hơn: kết quả có thể tăng ở một miền, giảm ở miền còn lại.

## 3. Đầu vào, đầu ra và dữ liệu

Input suy luận là văn bản và domain do người dùng/chương trình chọn. Output giữ đúng schema chính thức:

```text
Text + Domain → danh sách (Aspect, Category, Opinion, VA)
```

Mô hình tự trích xuất Aspect/Opinion và dự đoán Category/VA; không được nhận gold tuple khi đánh giá toàn hệ thống. Domain là thông tin đã biết, không phải nhãn dự đoán bổ sung.

Các file trong [thư mục tiếng Anh Subtask 3 chính thức](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset/track_a/subtask_3/eng):

| Miền | Train | Dev | Test |
| --- | --- | --- | --- |
| Laptop | `eng_laptop_train_alltasks.jsonl` | `eng_laptop_dev_task3.jsonl` | `eng_laptop_test_task3.jsonl` |
| Nhà hàng | `eng_restaurant_train_alltasks.jsonl` | `eng_restaurant_dev_task3.jsonl` | `eng_restaurant_test_task3.jsonl` |

Giữ split gốc; ghi revision, ngày tải và checksum. Đối chiếu schema, nhãn `NULL` và các tổ hợp category trong bản tải thực tế trước khi khóa tiền xử lý. [README dữ liệu](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset/track_a/subtask_3/eng)

Khảo sát riêng train/dev của từng miền:

- Số câu, số tuple, tuple/câu và độ dài token.
- Tần suất category, category hiếm và các cặp dễ nhầm.
- Phân bố V/A, tỷ lệ `NULL`, tuple trùng, sai span và VA không hợp lệ.
- Câu có nhiều aspect, phủ định, so sánh, cảm xúc trái chiều.
- Trùng văn bản trong và giữa các split/domain; ghi nhận trước khi quyết định xử lý.

Chính sách đề xuất sau audit cho train tường minh: bỏ tuple có Aspect/Opinion bằng `NULL`, giữ các tuple còn lại; loại khỏi nhánh train explicit những câu không còn tuple thay vì mặc định xem chúng là câu không có ý kiến. Giữ câu rỗng là một ablation nếu thực hiện. Ghi số mẫu thay đổi, kiểm tra nhãn mâu thuẫn và áp dụng nhất quán cho baseline/improved. Giữ nguyên gold dev/test.

Lưu category theo domain. Các nhãn dùng chung có thể chia sẻ, nhưng đầu ra phải hợp lệ với miền đang xử lý. Không dùng tần suất nhãn test để thiết kế taxonomy hoặc mô hình.

Khi gộp nội bộ, dùng khóa `(domain, ID)` để tránh trùng ID. Khi xuất dự đoán, tách theo domain và phục hồi chính xác ID gốc.

## 4. Baseline và cải tiến chung cho cả hai miền

**Backbone ứng viên:** `google/flan-t5-base`, theo kế hoạch ban đầu. Chọn checkpoint nhỏ hơn nếu benchmark cho thấy vượt tài nguyên; đổi đồng loạt cho toàn bộ ma trận so sánh. [Model card](https://huggingface.co/google/flan-t5-base)

Hai phiên bản phương pháp:

| Phiên bản | Target huấn luyện | Vai trò |
| --- | --- | --- |
| B — Baseline | Danh sách JSON object với tên trường đầy đủ | Mốc so sánh |
| I — Improved | Tái sử dụng đúng tuple của B; head hồi quy dự đoán lại V/A | Kiểm tra học nhãn số trực tiếp có cải thiện cF1 không |

Head hồi quy I dùng encoder B đóng băng và MLP nhẹ trên input gồm Domain, Text, Aspect, Category, Opinion; được fit bằng tuple gold train. Khi suy luận chỉ nhận tuple dự đoán của B, không nhận gold dev/test. Đầu ra số được chặn khoảng và chuyển về schema chính thức.

Cả B và I dùng **cùng tập tuple sau hậu xử lý B**: kiểm tra cấu trúc, category theo miền, span, VA hữu hạn trong [1,9] và loại tuple trùng. I chỉ thay VA, không thêm/bỏ/đổi phần rời rạc. Không hard-mask theo category đã thấy trong train vì audit phát hiện category dev chưa thấy. Giữ raw output cùng log số tuple bị loại. Output lỗi vẫn có bản ghi ID với danh sách rỗng.

Thay cách dự đoán VA là một giả thuyết cải tiến, không bảo đảm tăng điểm. Nếu I kém B, báo cáo kết quả âm và chọn phiên bản cuối bằng dev. Target gọn là phương án phụ I-lite; cải thiện category/trích xuất là phương án chuyển hướng nếu phân tích lỗi cho thấy VA không phải nút thắt.

**Đối chứng VA:** giữ nguyên tuple dự đoán, thay VA bằng trung bình V/A của train sau xử lý của đúng domain. Dùng cùng giá trị tham chiếu cho các mô hình khi so trên một domain; báo cáo đây là chẩn đoán khả năng dự đoán VA, không phải một hệ thống trích xuất mới.

## 5. Ma trận thí nghiệm: sáu cấu hình

| Mã | Train | Phương pháp | Đánh giá cuối |
| --- | --- | --- | --- |
| L-B | Laptop | Baseline | Laptop test |
| L-I | Laptop | Improved | Laptop test |
| R-B | Nhà hàng | Baseline | Nhà hàng test |
| R-I | Nhà hàng | Improved | Nhà hàng test |
| J-B | Laptop + nhà hàng | Baseline | Tách riêng laptop test và nhà hàng test |
| J-I | Laptop + nhà hàng | Improved | Tách riêng laptop test và nhà hàng test |

**Để trả lời RQ2:** so L-I với L-B, R-I với R-B; so J-I với J-B để kiểm tra cải tiến trong mô hình chung.

**Để trả lời RQ3:** so J-B với L-B/R-B, và J-I với L-I/R-I. Không so mô hình chung đã cải tiến với mô hình riêng chưa cải tiến rồi quy chênh lệch cho học chung.

Đây là 6 hệ thống, không phải 6 kiến trúc: một seed cần 3 checkpoint B và 3 head I trên các encoder tương ứng. Không fine-tune lại bộ sinh cho I. Đánh giá trước/sau hậu xử lý và MeanVA tái sử dụng output. Nếu đủ tài nguyên, chạy cùng bộ 3 seed cho các hệ thống dùng để kết luận chính. Nếu một seed, công bố giới hạn và không suy rộng về tính ổn định.

## 6. Huấn luyện và so sánh công bằng

### 6.1. Input và lấy mẫu

Mọi mô hình đều dùng một template có domain, ví dụ:

```text
Domain: laptop
Extract aspect-category-opinion-valence-arousal tuples.
Text: ...
```

Mô hình chung lấy mẫu train theo domain với xác suất khởi đầu 50/50 để tránh miền lớn chi phối. Chỉ lấy mẫu từ train, không cân bằng bằng cách sao chép dev/test. Lưu seed của sampler, số lượt câu/tuple mỗi domain thực sự được thấy và mức lặp dữ liệu.

### 6.2. Ngân sách và checkpoint

- Giữ cùng backbone khởi tạo, optimizer, lịch learning rate, batch hiệu dụng, giới hạn token và decoding cho các bộ sinh B đối chiếu. I tái sử dụng đúng checkpoint B; ghi riêng optimizer và ngân sách fit head.
- Sau benchmark, đặt cùng ngân sách tối đa **U optimizer updates** và cùng số lựa chọn siêu tham số cho các run; U được chọn trước khi đọc test.
- Chọn giới hạn token chung từ train của hai miền; đo tỷ lệ cắt riêng cho mỗi miền và input hồi quy theo tuple.
- Mô hình riêng chọn checkpoint theo cF1 dev của miền đó. Mô hình chung chọn **một checkpoint duy nhất** theo trung bình hai cF1 dev: `(cF1_laptop + cF1_restaurant) / 2`.
- Đánh giá dev theo cùng lịch bước train; lưu bước của checkpoint được chọn, thời gian và bộ nhớ thực tế.

Với I, giữ bộ sinh đã chọn rồi fit head; chọn head bằng cF1 dev pipeline đầy đủ, không chỉ loss trên gold tuple. I chung dùng một head checkpoint theo trung bình hai cF1 dev. Báo chi phí bổ sung, latency theo số tuple và kiểm tra F1 `(A,C,O)` bằng B để xác nhận phép so sánh chỉ thay VA.

Ở cùng U, mô hình chung chia số lượt học cho hai domain, trong khi mô hình riêng dành chúng cho một domain. Vì vậy cần báo cáo số mẫu đã thấy và diễn giải đây là so sánh dưới giới hạn huấn luyện, không phải tách hoàn toàn ảnh hưởng của lượng dữ liệu khỏi chuyển giao kiến thức. Nếu còn tài nguyên, một đối chứng bổ sung cho J với ngân sách lớn hơn có thể kiểm tra liệu kết quả giảm chỉ do thiếu lượt học mỗi miền.

Hai mô hình riêng có tổng chi phí huấn luyện/lưu trữ khác một mô hình chung. Báo cáo cả chất lượng và tổng tài nguyên; không suy ra mô hình chung suy luận nhanh hơn chỉ vì có một checkpoint.

### 6.3. Khóa đánh giá

Train dùng để học; dev để chọn cấu hình/checkpoint và quyết định quy tắc. Khóa cả sáu cấu hình, parser và hậu xử lý trước khi đánh giá test. Không sửa hệ thống theo lỗi test trong cùng vòng nghiên cứu. Không dùng test gold để lấy ví dụ, ước lượng VA hay sinh dữ liệu huấn luyện.

## 7. Đánh giá sâu riêng từng domain

Chấm cF1, cPrecision và cRecall bằng [script chính thức](https://github.com/DimABSA/DimABSA2026/blob/main/evaluation_script/metrics_subtask_1_2_3.py); giữ revision và mã chấm nguyên bản. Mỗi file dự đoán phải đủ ID của đúng split/domain.

Các phân tích bổ sung:

| Nhóm | Phân tích |
| --- | --- |
| Trích xuất | F1 `(A,C,O)`, thiếu/thừa tuple, sai span, ghép nhầm aspect–opinion |
| Cảm xúc | MAE-V/A trên tuple khớp kèm số tuple khớp; so với MeanVA; nhóm VA cực trị |
| Category | Nhãn thường/hiếm, các nhóm dễ nhầm, nhãn chưa thấy trong train |
| Độ phức tạp | Một/nhiều tuple, câu ngắn/dài, phủ định và cảm xúc trái chiều |
| Kỹ thuật | Parse hợp lệ, output bị cắt, tuple bị loại, latency và bộ nhớ |

Với so sánh sai số VA giữa hai mô hình, thêm phân tích trên **cùng tập gold tuple được cả hai khớp đúng** để giảm sai lệch do mỗi mô hình khớp một tập khác nhau; vẫn báo cáo coverage và cF1 toàn bộ. Khi không có tuple khớp, ghi N/A.

Đọc khoảng 30 câu dev có lỗi **mỗi miền**, nếu đủ mẫu, và lưu raw prediction, kết quả sau xử lý, gold cùng nhận xét. Laptop tập trung nhầm linh kiện/category; nhà hàng tập trung món ăn/phục vụ/giá cả và ghép nhiều nhận xét. Đây là nhóm lỗi dự kiến, phải xác nhận từ dữ liệu.

Bảng kết quả chính để trả lời RQ3:

| Phương pháp | Train riêng: laptop cF1 | Train chung: laptop cF1 | Δ laptop | Train riêng: nhà hàng cF1 | Train chung: nhà hàng cF1 | Δ nhà hàng |
| --- | --- | --- | --- | --- | --- | --- |
| B | Chưa chạy | Chưa chạy | — | Chưa chạy | Chưa chạy | — |
| I | Chưa chạy | Chưa chạy | — | Chưa chạy | Chưa chạy | — |

Δ = cF1 chung − cF1 riêng trên cùng domain. Nêu rõ thang điểm 0–1 hoặc 0–100. Có thể thêm trung bình không trọng số hai domain để tóm tắt nội bộ, nhưng không thay bảng riêng từng miền hoặc gọi là xếp hạng chính thức.

## 8. Demo và sản phẩm bàn giao

Demo dùng chung giao diện:

1. Chọn laptop hoặc nhà hàng.
2. Nhập một câu hoặc tải file đánh giá.
3. Chọn mô hình riêng/chung trong các checkpoint đã đánh giá.
4. Hiển thị bảng Aspect, Category, Opinion, V, A; tô sáng span nếu khớp và cho tải JSONL.

Domain do người dùng chọn, nên chưa cần xây bộ tự nhận diện domain. Giao diện demo phải dùng cùng parser/hậu xử lý với thí nghiệm. Giới hạn batch theo tài nguyên đo được.

Bộ bàn giao gồm mã nguồn, cấu hình tái lập, manifest dữ liệu, checkpoint hoặc cách tạo lại, bảng thí nghiệm, phân tích lỗi hai miền, báo cáo, slide và demo. Dẫn tới nguồn tải chính thức thay vì phân phối lại dữ liệu gốc.

Tổ chức dự kiến: `configs/{laptop,restaurant,joint}/`, `data/{raw,processed}/`, `src/`, `scripts/`, `outputs/<run_id>/<domain>/`, `reports/` và `app/`. Module dùng chung; không nhân bản code thành hai project. Cấu hình category, domain prefix và split nằm ngoài logic mô hình.

## 9. Lộ trình và ưu tiên

| Mốc | Công việc | Điều kiện hoàn thành |
| --- | --- | --- |
| Tuần 1 | Audit hai miền, chính sách `NULL`, taxonomy, benchmark tài nguyên | Dữ liệu đọc được, manifest, chốt ngân sách U và cấu hình |
| Tuần 2–3 | Pipeline chung; L-B/R-B rồi L-I/R-I | Chấm được cả hai domain, có so sánh baseline/cải tiến |
| Tuần 4 | J-B/J-I, domain sampling và chọn checkpoint chung | Có bảng dev riêng/chung với cùng phương pháp |
| Tuần 5 | Phân tích lỗi, ablation hậu xử lý/MeanVA; chạy thêm seed nếu khả thi | Bằng chứng trả lời RQ1–3; khóa hệ thống |
| Tuần 6 | Test cuối, demo và báo cáo | Kết quả, demo và hướng dẫn nhất quán |
| Tuần 7–8 nếu có | Lặp seed, đối chứng ngân sách, hoàn thiện báo cáo | Kiểm tra độ ổn định và củng cố kết luận |

Nếu thiếu tài nguyên, giảm backbone, số lựa chọn siêu tham số và số seed trước; giữ ma trận 3 chế độ train × 2 phiên bản để bảo toàn cả chiều sâu từng miền và câu hỏi học chung. Không mở thêm augmentation, RAG, kiến trúc hồi quy riêng hoặc ngôn ngữ mới trước khi hoàn thành ma trận chính.

## 10. Checklist nghiệm thu

- [ ] Đúng Subtask 3, hai domain tiếng Anh, dự đoán đủ quadruplet từ văn bản.
- [ ] Có audit, chính sách nhãn và taxonomy riêng mỗi miền.
- [ ] Có baseline/cải tiến cho cả laptop và nhà hàng, với đối chứng rõ ràng.
- [ ] Có J-B/J-I và một checkpoint chung mỗi run, được chọn bằng cả hai dev.
- [ ] Báo cáo riêng từng domain và cả trường hợp học chung làm giảm điểm.
- [ ] Kiểm soát ID khi gộp/tách; đầu ra chấm được bằng script chính thức.
- [ ] Ghi ngân sách train, số mẫu thấy, seed và giới hạn so sánh.
- [ ] Có phân tích trích xuất, category, VA và ví dụ lỗi cho mỗi miền.
- [ ] Có demo, log, cấu hình, hướng dẫn và báo cáo tái lập.

Thành công của đồ án là trả lời RQ1–3 bằng thí nghiệm đúng và có thể kiểm tra. Không đặt yêu cầu mọi cải tiến hoặc mô hình học chung đều phải thắng baseline.
