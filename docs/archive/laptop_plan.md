# Kế hoạch dự án: DimASQP cho đánh giá laptop

> Phương án Laptop ban đầu được mở rộng sang hai miền vào ngày 29/10/2026. [Kế hoạch hai miền tháng 10](two_domain_plan.md) · [Kế hoạch thực nghiệm cuối kỳ](../final_protocol.md)

Ngày lập: **28/10/2026**. Trạng thái: **kế hoạch triển khai, chưa huấn luyện hoặc chạy thí nghiệm**.

## 1. Phạm vi và mục tiêu

**Phạm vi đã chọn:** SemEval 2026 Task 3 → Track A → Subtask 3 — Dimensional Aspect Sentiment Quad Prediction (DimASQP) → miền **laptop**.

**Giả định để lập kế hoạch:** dùng **tiếng Anh**, theo đề xuất trước; thời lượng tham khảo **6 tuần**. Số thành viên, GPU, ngân sách và hạn môn học chưa được xác định. Các mốc dưới đây tính từ ngày bắt đầu thực tế, không phải lịch thi SemEval.

Tên đề tài đề xuất: **“Trích xuất bộ bốn khía cạnh–loại khía cạnh–ý kiến–cảm xúc liên tục trong đánh giá laptop”**.

Mục tiêu đồ án:

1. Xây dựng quy trình từ dữ liệu đến dự đoán JSONL có thể tái lập.
2. Có một baseline học có giám sát và ít nhất một cải tiến được kiểm chứng.
3. Đánh giá bằng cF1 chính thức; phân tích riêng lỗi trích xuất và lỗi VA.
4. Có demo nhập đánh giá laptop và hiển thị kết quả theo từng khía cạnh.

Tiếng Việt, thu thập đánh giá mới, triển khai dịch vụ công khai và mô hình quy mô lớn là các hướng mở rộng sau khi hoàn thành phạm vi chính.

## 2. Yêu cầu đầu vào và đầu ra

Hệ thống nhận văn bản, tự dự đoán tất cả các bộ `(Aspect, Category, Opinion, VA)`. Aspect/opinion không được cung cấp sẵn khi suy luận. VA gồm Valence và Arousal thuộc [1, 9], định dạng hai chữ số thập phân. Category theo `ENTITY#ATTRIBUTE`; giữ cách viết Aspect/Opinion từ văn bản gốc. [Nguồn: mô tả Subtask 3](https://github.com/DimABSA/DimABSA2026#subtask-3-dimensional-aspect-sentiment-quad-prediction-dimasqp)

Ví dụ **tự tạo**, điểm VA chỉ minh họa:

```json
{
  "ID": "demo_laptop_001",
  "Text": "The keyboard is comfortable, but the battery is disappointing."
}
```

```json
{
  "ID": "demo_laptop_001",
  "Quadruplet": [
    {
      "Aspect": "keyboard",
      "Category": "KEYBOARD#USABILITY",
      "Opinion": "comfortable",
      "VA": "7.00#5.00"
    },
    {
      "Aspect": "battery",
      "Category": "BATTERY#GENERAL",
      "Opinion": "disappointing",
      "VA": "3.00#6.00"
    }
  ]
}
```

Trong file JSONL thực tế, mỗi bản ghi nằm trên một dòng. Một câu có thể chứa nhiều tuple; hệ thống phải giữ quan hệ đúng giữa aspect và opinion.

## 3. Dữ liệu và khảo sát ban đầu

### 3.1. Nguồn và phiên bản

Các file chính thức trong `task-dataset/track_a/subtask_3/eng/`:

| Tập | Tên file |
| --- | --- |
| Train | `eng_laptop_train_alltasks.jsonl` |
| Dev | `eng_laptop_dev_task3.jsonl` |
| Test | `eng_laptop_test_task3.jsonl` |

README lưu ý train giữ nhãn `NULL` cho aspect/opinion ẩn, còn test được mô tả không có chúng. Cần xác minh bản tải thực tế vì README có thông tin lịch phát hành cũ. [Nguồn: thư mục dữ liệu tiếng Anh và README](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset/track_a/subtask_3/eng)

Bài báo liệt kê laptop tiếng Anh có **4.076 câu train, 200 câu dev, 1.000 câu test**. Đây là số tham chiếu để đối chiếu, chưa phải thống kê đã chạy tại project. Không dùng quy mô tổng sáu ngôn ngữ làm quy mô của đồ án này. [Nguồn: Bảng 2 của bài báo dữ liệu](https://arxiv.org/html/2601.23022v1)

Khi tải dữ liệu và mã đánh giá, ghi lại URL, commit/revision, ngày tải và SHA-256. Lưu dữ liệu gốc riêng, không chỉnh sửa tại chỗ. Repository quy định dữ liệu phục vụ nghiên cứu và không được phân phối lại; khi bàn giao mã, dẫn người dùng tới nguồn chính thức. [Nguồn: điều khoản dữ liệu](https://github.com/DimABSA/DimABSA2026#competition-rules-and-terms)

### 3.2. Checklist khảo sát

- [ ] Kiểm tra JSONL, schema, ID duy nhất và số bản ghi của từng tập.
- [ ] Thống kê train/dev: số tuple, tuple/câu, độ dài token, tần suất category, phân bố V và A.
- [ ] Đếm tuple có `NULL`, chuỗi rỗng, VA ngoài khoảng và tuple lặp.
- [ ] Kiểm tra aspect/opinion tường minh có khớp chuỗi trong `Text` không; đọc mẫu lỗi trước khi sửa.
- [ ] Kiểm tra trùng văn bản giữa train/dev bằng văn bản đầu vào; ghi nhận thay vì âm thầm đổi split.
- [ ] Đọc khoảng 30–50 câu train/dev để hiểu phủ định, nhiều tuple và cách gán category.
- [ ] Đối chiếu số mẫu thực tế với số tham chiếu; ghi rõ mọi chênh lệch.

Nhãn test không được dùng để chọn mô hình, thiết kế quy tắc, thống kê phân bố nhãn phục vụ cải tiến hoặc tìm ví dụ few-shot. Để test gold ngoài luồng phát triển, chỉ mở cho đánh giá cuối và phân tích sau khi khóa hệ thống.

### 3.3. Chính sách `NULL` và category

Đề xuất mặc định cho nhánh trích xuất tường minh: tạo một bản train dẫn xuất loại **tuple** có Aspect hoặc Opinion bằng `NULL`, không xóa cả câu nếu còn tuple hợp lệ. Nếu không còn tuple, giữ câu với danh sách rỗng trong bản dẫn xuất và báo cáo số lượng. Chỉ khóa chính sách sau khi kiểm tra hướng dẫn và phân bố train/dev; không tùy ý áp dụng lên gold dev/test.

Giữ bản train đầy đủ để có thể làm thí nghiệm bổ sung về `NULL`. Công bố chính sách xử lý vì nó thay đổi tập huấn luyện và ảnh hưởng khả năng so sánh.

Tạo cấu hình category từ taxonomy chính thức và các tổ hợp được xác nhận. Nếu chỉ dùng category quan sát trong train làm tập nhãn cho baseline, ghi rõ giới hạn đối với nhãn chưa thấy. Không tự tạo mọi tổ hợp entity × attribute rồi xem tất cả là hợp lệ. [Tham chiếu taxonomy laptop](https://github.com/DimABSA/DimABSA2026#full-list-of-aspect-categories)

**Đầu ra giai đoạn:** `data_audit.md`, manifest dữ liệu và quyết định tiền xử lý có thể tái lập.

## 4. Phương án mô hình

### 4.1. Hướng chính: mô hình sinh có giám sát

Đề xuất dùng mô hình encoder–decoder để ánh xạ văn bản thành danh sách quadruplet. **Ứng viên khởi đầu: `google/flan-t5-base`**, một checkpoint text-to-text có thể nạp bằng Transformers. Đây là lựa chọn thực nghiệm, chưa có khẳng định về điểm DimASQP hoặc tốc độ trên máy của nhóm. [Model card](https://huggingface.co/google/flan-t5-base)

Quy trình dự kiến:

```text
Text + chỉ dẫn cố định
    → tokenizer
    → mô hình sinh target có cấu trúc
    → parser
    → kiểm tra category, span, VA và tuple trùng
    → JSONL gồm ID và Quadruplet
    → script cF1 chính thức
```

Baseline sinh trực tiếp danh sách object JSON. `ID` lấy từ input khi xuất file, không bắt mô hình học lại ID. Target huấn luyện có thứ tự tuple ổn định để giảm nhiều cách biểu diễn cho cùng đáp án; quy tắc sắp xếp phải được lưu trong cấu hình.

Mô hình tối ưu loss sinh token, bao gồm các token số VA. **Đây không phải một đầu hồi quy VA riêng**. Sai số liên tục được đo ở bước đánh giá; cần phân tích xem mô hình chỉ sinh điểm gần trung bình hay phân biệt được cường độ cảm xúc.

### 4.2. Cải tiến bắt buộc và mở rộng

**Cải tiến thứ nhất:** hậu xử lý xác định, so với cùng checkpoint chưa hậu xử lý. Không dùng gold dev/test để quyết định giữ từng dự đoán.

**Cải tiến thứ hai nếu còn thời gian:** target gọn hơn, chẳng hạn danh sách `[Aspect, Category, Opinion, V, A]`, sau đó chuyển về JSON chuẩn. Giữ nguyên backbone, dữ liệu và ngân sách tuning để đánh giá tác động của cách biểu diễn.

Starter kit chính thức có nhánh LLM và pipeline để tham khảo. Có thể bổ sung baseline prompting bằng một mô hình instruction phù hợp tài nguyên, nhưng không đưa nó thành điều kiện để hoàn thành đồ án. [Nguồn: starter kit Subtask 2–3](https://github.com/DimABSA/DimABSA2026/tree/main/starter_kit/task2task3)

Pipeline trích xuất `(A,C,O)` rồi hồi quy VA riêng, hoặc fine-tune LLM lớn bằng adapter, là mở rộng khi mô hình chính và đánh giá đã ổn định.

## 5. Huấn luyện và suy luận

### 5.1. Thiết lập khởi đầu để thử

Các giá trị sau là **đề xuất cấu hình**, chưa phải kết quả tối ưu hoặc cam kết tài nguyên:

| Hạng mục | Điểm bắt đầu |
| --- | --- |
| Backbone | FLAN-T5-base; ghi model revision khi tải |
| Max input/output tokens | Chọn từ phân bố độ dài train; khởi đầu kiểm tra 256/256 |
| Learning rate | Thử `5e-5` và `1e-4` nếu ngân sách cho phép |
| Số epoch tối đa | 10; early stopping theo cF1 dev, patience 2 |
| Batch hiệu dụng | Mục tiêu 16; điều chỉnh batch vật lý và gradient accumulation theo bộ nhớ |
| Suy luận ban đầu | Greedy, không sampling; đặt giới hạn output và ghi nhận khi bị cắt |
| Seed | 42 cho vòng phát triển; 13, 42, 2026 cho các cấu hình cuối nếu đủ tài nguyên |

Không đặt giới hạn token chỉ theo trung bình. Thống kê tỷ lệ đầu vào/đầu ra bị cắt; nếu mất tuple, tăng giới hạn hoặc thiết kế cách xử lý trước khi so sánh. Checkpoint tốt nhất được chọn bằng **cF1 dev**, không chỉ training loss.

### 5.2. Kiểm tra trước khi chạy toàn bộ

1. Chạy vài batch trên tập train nhỏ để đo bộ nhớ, thời gian/batch và tốc độ sinh.
2. Thử overfit khoảng 32 câu train để phát hiện lỗi ánh xạ input–target; đây là kiểm tra kỹ thuật, không báo cáo như kết quả benchmark.
3. Chạy dự đoán khoảng 20 câu dev để kiểm tra parser, ID và pipeline chấm.
4. Từ thời gian đo được, ước lượng chi phí cho toàn bộ các cấu hình rồi khóa số lần thử.

### 5.3. Kiểm tra đầu ra

- `ID` giữ nguyên; xuất đúng một bản ghi cho mọi câu, kể cả khi không có tuple.
- Category tuân theo tập nhãn đã định nghĩa; Aspect/Opinion giữ đúng chuỗi trích xuất.
- V và A phải hữu hạn, đúng khoảng; serialize về hai chữ số thập phân.
- Loại tuple trùng theo khóa phần rời rạc. Quy tắc chọn khi VA khác nhau phải cố định trước và không nhìn gold; khởi đầu giữ lần xuất hiện đầu tiên.
- Lỗi parse hoặc tuple bị loại phải được ghi log; không âm thầm bỏ cả ID.

Tách lỗi cú pháp có thể sửa xác định khỏi nội dung suy đoán. Không tự điền aspect/opinion thiếu hoặc tạo điểm VA thay thế rồi xem là dự đoán gốc. Chính sách khởi đầu là loại tuple không hợp lệ, giữ ID và báo cáo tỷ lệ; kiểm tra ảnh hưởng precision/recall trên dev. Không clip VA về [1,9] một cách âm thầm.

## 6. Thiết kế thí nghiệm

### 6.1. Câu hỏi nghiên cứu

1. Mô hình sinh có giám sát thực hiện DimASQP cho laptop tiếng Anh ở mức nào?
2. Hậu xử lý định dạng và ràng buộc hợp lệ ảnh hưởng cF1, precision và recall ra sao?
3. VA được sinh theo ngữ cảnh có tốt hơn thay bằng trung bình train trên cùng các tuple hay không?
4. Nếu thực hiện: cách biểu diễn target gọn có giảm lỗi sinh và cải thiện chất lượng không?

### 6.2. Ma trận tối thiểu

| ID | Cấu hình | Mục đích | Mức ưu tiên |
| --- | --- | --- | --- |
| E0 | Fine-tune sinh JSON, parser tối thiểu | Baseline đầy đủ Subtask 3 | Bắt buộc |
| E1 | Cùng checkpoint E0 + hậu xử lý xác định | Đo riêng tác động hậu xử lý | Bắt buộc |
| E1-MeanVA | Giữ tuple E1, thay VA bằng trung bình V/A của train đã xử lý | Đối chứng khả năng dự đoán VA | Bắt buộc |
| E2 | Cùng backbone, target gọn + cùng chính sách hậu xử lý | Đo tác động biểu diễn target | Nếu đủ thời gian |
| E3 | Prompting hoặc pipeline VA riêng | So sánh thêm hướng kiến trúc | Mở rộng |

E1-MeanVA là đối chứng chẩn đoán, không phải mô hình trích xuất độc lập. Trung bình phải được tính từ train sau chính sách `NULL`, không lấy từ dev/test. Khi đánh giá E0, output hỏng vẫn được chuyển thành bản ghi rỗng có log để giữ đầy đủ ID; không cho parser tối thiểu tự sửa nội dung.

Khóa tập lựa chọn siêu tham số nhỏ. Mỗi cải tiến thay một yếu tố; không quy mọi khác biệt cho hậu xử lý nếu đã đổi cả mô hình hoặc dữ liệu.

### 6.3. Nguyên tắc dev/test

- Train để học; dev để chọn checkpoint, siêu tham số và chính sách hậu xử lý.
- Khóa code, cấu hình, checkpoint và các đối chứng trước khi chạy test.
- Có thể đánh giá baseline và biến thể đã khóa trên cùng test; không tiếp tục tối ưu dựa vào lỗi test.
- Nếu chạy nhiều seed, báo cáo trung bình và độ lệch chuẩn; nếu chỉ một seed, ghi rõ giới hạn.
- Khi dùng dữ liệu hoặc kết quả bài báo để so sánh, kiểm tra cùng split, metric và chính sách `NULL`; tránh gọi là tái lập nếu thiết lập khác.

## 7. Đánh giá và phân tích lỗi

### 7.1. Chấm chính thức

**Metric chính: cF1**, kèm cPrecision và cRecall. Subtask 3 khớp khóa `(Aspect, Opinion, Category)` rồi giảm điểm theo khoảng cách VA chuẩn hóa bởi `sqrt(128)`. Script hiện chuyển chuỗi sang chữ thường khi đọc và xử lý dự đoán trùng. Giữ mã chấm nguyên bản và lưu revision. [Nguồn: script đánh giá](https://github.com/DimABSA/DimABSA2026/blob/main/evaluation_script/metrics_subtask_1_2_3.py)

Lệnh dự kiến sau khi đã tải script, cài phụ thuộc và xuất dự đoán:

```powershell
python external/DimABSA2026/evaluation_script/metrics_subtask_1_2_3.py -t 3 -p outputs/E1/dev_predictions.jsonl -g data/raw/eng_laptop_dev_task3.jsonl
```

Các đường dẫn ở lệnh này thuộc cấu trúc dự kiến trong mục 9, chưa tồn tại sẵn. Đây không phải kết quả đã thực thi.

### 7.2. Chỉ số chẩn đoán tự bổ sung

| Chỉ số | Cách sử dụng |
| --- | --- |
| F1 phần rời rạc `(A,C,O)` | Tách chất lượng trích xuất/phân loại khỏi VA |
| MAE hoặc RMSE riêng V và A trên tuple khớp | Đo sai số cảm xúc khi trích xuất đúng |
| Số và tỷ lệ tuple khớp được dùng để đo VA | Tránh hiểu nhầm sai số thấp khi chỉ khớp ít tuple |
| Tỷ lệ output parse được trước/sau hậu xử lý | Đo lỗi định dạng |
| Tỷ lệ tuple ngoài taxonomy, sai span, sai VA, trùng | Theo dõi tác động từng quy tắc |
| Thời gian/câu, bộ nhớ GPU tối đa | Đánh giá tính khả thi khi demo |

Không gọi RMSE trên tập tuple khớp là metric chính thức của Subtask 3. Khi không có tuple khớp, ghi N/A thay vì 0. Ghi rõ quy tắc chuẩn hóa chuỗi và matching để so sánh nhất quán với script.

### 7.3. Phân tích lỗi

Đọc tối thiểu khoảng 30 câu dev có lỗi, nếu đủ mẫu; mỗi câu có thể mang nhiều loại lỗi:

- Thiếu/thừa tuple, sai biên aspect hoặc opinion.
- Ghép nhầm aspect–opinion trong câu có nhiều đối tượng.
- Sai category giữa linh kiện, hệ điều hành, phần mềm, hỗ trợ hoặc vận chuyển.
- Sai phủ định, so sánh và từ tăng/giảm mức độ.
- Valence hợp lý nhưng arousal lệch; dự đoán VA tập trung quanh trung bình.
- JSON hỏng, output bị cắt hoặc hậu xử lý làm mất tuple đúng.

Lưu input, gold, raw prediction, output sau xử lý và nhận xét. Phân tích test chỉ thực hiện sau khi khóa hệ thống và không đưa ngược lại vào vòng tuning hiện tại.

## 8. Lộ trình tham khảo 6 tuần

| Tuần | Công việc | Đầu ra và điều kiện chuyển bước |
| --- | --- | --- |
| 1 | Tải đúng dữ liệu/script; khảo sát train/dev; quyết định `NULL` và taxonomy; benchmark tài nguyên | Manifest, `data_audit.md`, cấu hình và ước lượng thời gian; dữ liệu đọc được |
| 2 | Xây reader, serializer/parser, vòng train/predict; kiểm tra tập nhỏ; chạy E0 | Có checkpoint và dự đoán dev đầy đủ ID, chấm được cF1 |
| 3 | Chạy E1, đối chứng MeanVA; chọn siêu tham số trong phạm vi đã định | Bảng dev, log lỗi định dạng, quyết định cải tiến dựa trên bằng chứng |
| 4 | Làm E2 nếu khả thi; phân tích lỗi; chạy thêm seed cho cấu hình cuối | Bảng ablation, danh sách lỗi tiêu biểu, chọn hệ thống cuối bằng dev |
| 5 | Khóa hệ thống; đánh giá test; làm demo | Test predictions, kết quả khóa, demo dùng cùng checkpoint và hậu xử lý |
| 6 | Hoàn thiện báo cáo, hướng dẫn tái lập và slide; chạy lại quy trình cần thiết | Bộ bàn giao hoàn chỉnh, bảng kết quả đúng log, hướng dẫn có thể làm theo |

**Nếu chỉ có 3–4 tuần:** giữ E0, E1, E1-MeanVA; giảm tuning và số seed, bỏ E2/E3 trước. Vẫn giữ kiểm tra dữ liệu, chấm chính thức và phân tích lỗi. Nếu đã qua tuần 2 mà chưa có dự đoán dev chấm được, dừng mở rộng để sửa pipeline.

## 9. Cấu trúc project dự kiến

Đây là cấu trúc đề xuất khi triển khai; hiện tại file kế hoạch không tạo các module này.

```text
Cacvandehiendai_Subject/
├── README.md
├── laptop_plan.md
├── task_overview.md
├── requirements.txt
├── configs/
│   ├── baseline.yaml
│   └── categories.json
├── data/
│   ├── raw/                   # Dữ liệu gốc, không đưa vào repository công khai
│   ├── processed/             # Dữ liệu dẫn xuất có ghi chính sách xử lý
│   └── manifest.json
├── external/DimABSA2026/      # Script/tài nguyên chính thức, ghi revision
├── src/
│   ├── data.py
│   ├── serialization.py
│   ├── train.py
│   ├── predict.py
│   ├── postprocess.py
│   └── diagnostics.py
├── scripts/
│   ├── audit_data.py
│   └── evaluate.py            # Gọi script chính thức; không đổi công thức
├── tests/                    # Parser, matching, ID và các lỗi ảnh hưởng điểm
├── outputs/                  # Checkpoint, dự đoán, log theo run ID
├── reports/
│   ├── data_audit.md
│   ├── experiments.csv
│   └── error_analysis.md
└── app/                      # Demo sau khi mô hình chính ổn định
```

Stack dự kiến: Python, PyTorch, Transformers, công cụ cấu hình/log đơn giản và Streamlit cho demo. Chốt phiên bản môi trường sau smoke test; chọn bản PyTorch phù hợp hệ điều hành/CUDA. Không thêm vector database, backend hoặc dịch vụ ngoài nếu chưa có nhu cầu thực tế.

Mỗi run lưu: tên thí nghiệm, code revision, checksum dữ liệu, model revision, cấu hình, seed, prompt/template, checkpoint, thời gian, phần cứng và metric. Bảng kết quả tối thiểu có cF1/cPrecision/cRecall, F1 rời rạc, MAE-V/A kèm số tuple khớp và tỷ lệ parse hợp lệ.

## 10. Tài nguyên và phương án giảm tải

| Điều kiện | Cách triển khai |
| --- | --- |
| Có GPU phù hợp sau benchmark | Fine-tune backbone đề xuất; điều chỉnh batch và độ dài theo số đo |
| Bộ nhớ hạn chế | Giảm batch vật lý, tích lũy gradient, thử checkpoint nhỏ hơn; kiểm tra ảnh hưởng tốc độ/chất lượng |
| Chỉ có CPU | Làm audit/parser/evaluation trước; đo vòng train nhỏ, thu hẹp mô hình hoặc dùng tài nguyên GPU sẵn có của nhóm/trường |
| Muốn dùng API | Xem là nhánh bổ sung sau khi xác định giới hạn chi phí và điều kiện dữ liệu; không mặc định là yêu cầu |

Không thể cam kết VRAM hoặc số giờ train trước khi biết GPU, token length và batch. Nếu đổi backbone vì tài nguyên, dùng cùng backbone cho các ablation để giữ so sánh công bằng.

Phân công theo vai trò, có thể một người kiêm nhiều phần: dữ liệu/đánh giá; mô hình/thí nghiệm; demo/báo cáo. Ưu tiên có người kiểm tra độc lập bảng metric và cách chia tập trước khi bàn giao.

## 11. Rủi ro và tiêu chí hoàn thành

| Rủi ro | Dấu hiệu | Cách xử lý dự kiến |
| --- | --- | --- |
| Chính sách `NULL` không phù hợp | Tập dẫn xuất thay đổi mạnh hoặc dev khác giả định | Rà lại schema/hướng dẫn; giữ bản gốc, ghi rõ phương án |
| Sinh sai cấu trúc | Nhiều bản ghi parse hỏng | Kiểm tra target/parser trước; so sánh E1 và E2 |
| Dự đoán category sai hoặc thiếu nhãn hiếm | F1 rời rạc thấp, recall thấp ở nhóm hiếm | Phân tích train/dev; cải thiện taxonomy hoặc chỉ dẫn với ablation |
| VA chỉ gần trung bình | E1 không tốt hơn E1-MeanVA | Báo cáo hạn chế; thử nhánh VA riêng nếu còn thời gian |
| Thiếu tài nguyên | Benchmark dự báo vượt thời lượng | Giảm backbone, tuning và seed; giữ luồng Subtask 3 đầy đủ |
| Cải tiến không tăng cF1 | E1/E2 kém baseline | Giữ kết quả âm và giải thích; chọn cấu hình tốt nhất bằng dev |
| Rò rỉ test | Quy tắc được sửa sau khi đọc lỗi test | Khóa hệ thống, phân biệt rõ vòng phát triển mới nếu có |

Checklist nghiệm thu:

- [ ] Phạm vi là laptop tiếng Anh, Subtask 3, dự đoán đủ bốn thành phần từ văn bản.
- [ ] Dữ liệu, chính sách `NULL`, taxonomy và phiên bản được ghi lại.
- [ ] Có E0, E1, đối chứng MeanVA và bảng so sánh công bằng.
- [ ] File dự đoán đầy đủ ID, VA hợp lệ, không có tuple trùng sau xử lý.
- [ ] Kết quả cF1/cPrecision/cRecall lấy từ script chính thức đã khóa revision.
- [ ] Có phân tích lỗi và giới hạn của metric VA trên tuple khớp.
- [ ] Có cấu hình, checkpoint hoặc hướng dẫn tái tạo và log hỗ trợ kết quả.
- [ ] Demo nhận văn bản mới, dùng đúng hệ thống đã đánh giá, hiển thị Aspect/Category/Opinion/V/A và JSON tải xuống.
- [ ] Báo cáo, hướng dẫn và slide nhất quán; dữ liệu gốc không bị phân phối lại.

Không đặt trước ngưỡng cF1 tùy ý khi chưa có baseline. Mục tiêu nghiên cứu là kiểm chứng cải tiến; điều kiện hoàn thành là quy trình đúng, thí nghiệm có đối chứng và báo cáo trung thực, kể cả khi cải tiến không tăng điểm.

## 12. Việc cần làm ngay khi bắt đầu triển khai

1. Ghi thông tin GPU/CPU/RAM, hạn môn học và số thành viên vào phần cấu hình dự án.
2. Tải ba file laptop tiếng Anh và script chính thức; tạo manifest.
3. Làm audit train/dev, quyết định `NULL`, taxonomy và độ dài token.
4. Xây parser/serializer và chạy thử luồng dự đoán–chấm trên mẫu nhỏ.
5. Benchmark tài nguyên, khóa phạm vi thử nghiệm rồi mới train baseline đầy đủ.

## 13. Tài liệu tham chiếu

- [Mô tả Task 3 và Track A](https://github.com/DimABSA/DimABSA2026#track-a-dimabsa)
- [Dữ liệu tiếng Anh của Subtask 3](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset/track_a/subtask_3/eng)
- [Bài báo DimABSA](https://arxiv.org/abs/2601.23022)
- [Starter kit Subtask 2–3](https://github.com/DimABSA/DimABSA2026/tree/main/starter_kit/task2task3)
- [Script chấm điểm](https://github.com/DimABSA/DimABSA2026/blob/main/evaluation_script/metrics_subtask_1_2_3.py)
- [FLAN-T5-base model card](https://huggingface.co/google/flan-t5-base)
