# Đề xuất baseline và improved từ dữ liệu GitHub thực tế

Tài liệu lưu thiết kế giữa kỳ dùng hồi quy VA. Xem [kế hoạch cú pháp đã lưu](syntax_bm25_plan.md) cho các pipeline cú pháp và BM25.

Ngày đối chiếu dữ liệu: **29/10/2026**. Cập nhật thiết kế: **30/10/2026**. Phạm vi: DimASQP, laptop + nhà hàng, tiếng Anh. Người dùng đã đồng ý lộ trình giữa kỳ triển khai L-B/L-I, cuối kỳ bổ sung nhà hàng và học chung. Chưa huấn luyện mô hình hoặc có kết quả cF1.

Đặc tả training/inference, code dùng chung và các đề xuất bổ sung được làm rõ ở mục 9–11. B/I chính vẫn là sinh trực tiếp và thay VA bằng hồi quy, không thay cả cấu trúc cùng lúc.

## 1. Dữ liệu nào đã được kiểm tra?

Đã tải **bốn file train/dev**, không tải hoặc đọc test, tại commit **`bdc93be1224106ae7d3eb95739c02a76ed4ae8a1`** của [repository chính thức](https://github.com/DimABSA/DimABSA2026/tree/bdc93be1224106ae7d3eb95739c02a76ed4ae8a1/task-dataset/track_a/subtask_3/eng).

Các số dưới đây là thống kê chạy tại project, không phải ước lượng từ README. “Explicit” nghĩa là Aspect và Opinion đều khác chuỗi `NULL`; số tuple chưa loại trùng.

| Thuộc tính | Laptop | Nhà hàng |
| --- | ---: | ---: |
| Câu train gốc | 4.076 | 2.284 |
| Tuple train gốc | 5.773 | 3.659 |
| Tuple train có ít nhất một trường NULL | 2.496 | 1.229 |
| Tuple train explicit | 3.277 | 2.430 |
| Câu train còn ít nhất một tuple explicit | 2.284 | 1.448 |
| Category trong train explicit | 109 | 13 |
| Category train explicit có ≤10 tuple | 67 | 1 |
| Câu dev / tuple dev | 200 / 317 | 200 / 408 |
| Câu dev có nhiều tuple | 93 | 131 |
| Tuple NULL trong dev | 0 | 0 |
| Category dev chưa thấy trong train explicit | 3 | 4 |

Chi tiết và cách đếm: [audit Markdown](../../reports/data_audit/train_dev.md), [audit JSON](../../reports/data_audit/train_dev.json), [script tái lập](../../scripts/audit_dataset.py). Nguồn và checksum: [manifest](../../data/manifests/official_train_dev.json).

**Hàm ý thiết kế — suy luận từ thống kê:**

- Laptop có nhiều nhãn ít mẫu: không nên khởi đầu bằng một classifier phẳng chỉ nhận các nhãn đã thấy trong train explicit.
- Không hard-mask Category chỉ theo tập nhãn xuất hiện trong train: ngay dev đã có tổ hợp mới. Dùng cấu trúc `Entity#Attribute` và taxonomy từ tài liệu độc lập với nhãn dev/test; việc kiểm tra hợp lệ phải phân biệt với nhãn đã từng thấy.
- Nhiều câu có nhiều tuple: cần sinh cả danh sách và giữ đúng ghép cặp Aspect–Opinion, không gán một cảm xúc duy nhất cho cả câu.
- VA là nhãn số có sẵn cho từng tuple: có thể huấn luyện hồi quy theo tuple mà không cần gán nhãn bổ sung.
- Lọc NULL sẽ làm 1.792 câu laptop và 836 câu nhà hàng không còn tuple. Cần lựa chọn chính sách rõ ràng thay vì mặc định coi mọi câu này là câu không có ý kiến.

Audit còn thấy 1 câu laptop dev có văn bản trùng train sau casefold/gộp whitespace; có 24/8 dòng train lặp văn bản ở laptop/nhà hàng. Giữ split chính thức để báo cáo chính, ghi nhận trùng lặp và có thể thêm phân tích độ nhạy trên dev không trùng. Không âm thầm thay benchmark.

## 2. Chuẩn bị dữ liệu dùng chung

```text
JSONL gốc
  → đọc ID, Text, Quadruplet; gắn domain
  → tạo bản dẫn xuất cho trích xuất tường minh
  → giữ các tuple Aspect/Opinion khác NULL
  → kiểm tra tuple trùng và nhãn mâu thuẫn
  → train riêng laptop / riêng nhà hàng / lấy mẫu chung hai miền
```

Đề xuất sau audit: với nhánh explicit, chỉ dùng câu còn ít nhất một tuple hợp lệ trong train. Câu chỉ có NULL không phải bằng chứng đáng tin rằng văn bản không có ý kiến. Giữ nguyên dữ liệu gốc; thử giữ câu rỗng như một ablation nếu cần. Không lọc hoặc thay gold dev/test.

Có 13/5 tuple explicit lặp theo `(Aspect,Category,Opinion)` trong cùng câu train laptop/nhà hàng. Kiểm tra xem VA có mâu thuẫn trước khi chốt quy tắc gộp; ghi số thay đổi và dùng cùng bản dẫn xuất cho baseline/improved. Không nhân đôi gold tuple chỉ vì nó lặp trong nguồn.

Giữ văn bản gốc để phục hồi đúng span; không xóa phủ định hoặc từ tăng/giảm mức độ. Input dùng cùng template có `domain`. Gộp nội bộ bằng khóa `(domain,ID)` và xuất lại đúng ID gốc, tách file theo miền.

## 3. Pipeline baseline B: sinh trực tiếp quadruplet

**Ứng viên backbone:** `google/flan-t5-base`, cùng lựa chọn trong kế hoạch trước. Đây là checkpoint text-to-text, có thể fine-tune để sinh cấu trúc. [Model card](https://huggingface.co/google/flan-t5-base)

```mermaid
flowchart LR
    A[Text + Domain] --> B[FLAN-T5 đã fine-tune]
    B --> C[Danh sách Aspect, Category, Opinion, VA]
    C --> D[Parser và kiểm tra chung]
    D --> E[Quadruplet JSONL]
    E --> F[cF1 chính thức]
```

Huấn luyện:

1. Input là chỉ dẫn cố định, domain và toàn bộ văn bản.
2. Target là danh sách object JSON gồm Aspect, Category, Opinion, VA. Không đưa ID vào target học.
3. Sắp xếp tuple bằng quy tắc ổn định và escape chuỗi đúng chuẩn JSON.
4. Fine-tune bằng loss sinh token; chọn checkpoint bằng cF1 dev.

Suy luận: chỉ nhận Text/Domain, sinh tất cả thành phần, parse, phục hồi chuỗi theo văn bản gốc khi ánh xạ được xác định, kiểm tra nhãn hợp lệ/VA hữu hạn trong [1,9], loại trùng rồi xuất định dạng chính thức. Log raw output và số tuple bị loại; không bỏ bản ghi ID.

**Vì sao chọn:** đủ mạnh để làm mốc thực tế, xử lý một câu nhiều tuple trong một lần sinh, không cần tự xây nhiều bộ gán nhãn và nối quan hệ ngay từ đầu. Category được sinh bằng văn bản nên không bị giới hạn cứng vào classifier của các tổ hợp đã thấy.

**Hạn chế cần đo:** sai span/category/ghép cặp; output hỏng; VA được sinh dưới dạng token. Loss token không trực tiếp biểu diễn việc dự đoán 7,1 gần 7,2 hơn 2,0 trong không gian cảm xúc.

## 4. Pipeline improved I: giữ cấu trúc baseline, học VA bằng hồi quy

Đề xuất cải tiến chính là **thay bộ dự đoán VA**, tái sử dụng checkpoint và các tuple hợp lệ của baseline. Cách làm này tiết kiệm công huấn luyện bộ trích xuất mới và cho phép xác định nguồn cải thiện.

```mermaid
flowchart LR
    A[Text + Domain] --> B[Checkpoint baseline và parser chung]
    B --> C[Ứng viên Aspect, Category, Opinion cố định]
    C --> D[Ghép Text + Domain + từng ứng viên]
    D --> E[T5 encoder của baseline, đóng băng]
    E --> F[Pooling + MLP hồi quy hai đầu ra]
    F --> G[V và A trong khoảng 1 đến 9]
    C --> H[Ghép quadruplet]
    G --> H
    H --> I[JSONL và cF1]
```

### 4.1. Tạo mẫu huấn luyện hồi quy

Mỗi tuple gold explicit trong **train** trở thành một mẫu:

```text
Input: Domain + toàn bộ Text + Aspect + Category + Opinion
Label: (V, A) từ chính tuple đó
```

Laptop có tối đa 3.277 mẫu tuple trước loại trùng, nhà hàng 2.430. Không phải dùng cả câu với một VA chung. Giữ toàn bộ ngữ cảnh để không bỏ phủ định hoặc các từ bổ nghĩa nằm ngoài Opinion.

### 4.2. Mô hình hồi quy nhẹ

Đóng băng encoder của checkpoint B, lấy biểu diễn input bằng masked mean pooling, rồi huấn luyện MLP nhỏ có 2 đầu ra. Không cần fine-tune thêm một backbone lớn. Công thức chặn khoảng có thể dùng:

```text
V_pred = 1 + 8 × sigmoid(z_V)
A_pred = 1 + 8 × sigmoid(z_A)
```

Đây là lựa chọn thiết kế đề xuất. Hàm sigmoid nhận giá trị bên trong khoảng; các điểm biên 1/9 được xấp xỉ rồi làm tròn khi xuất. Khởi đầu dùng SmoothL1 trên nhãn chuẩn hóa `(VA−1)/8`, lấy trung bình hai chiều; chọn epoch/head bằng cF1 dev của pipeline đầy đủ. Có thể đối chứng loss khoảng cách Euclid vì cF1 phạt theo khoảng cách này, nhưng chưa cần đưa thành yêu cầu chính.

Đầu hồi quy được train bằng gold tuple train, nhưng **khi dev/test phải nhận tuple do B dự đoán**. Đây là nguồn lệch train–inference cần báo cáo. Không báo cF1 toàn hệ thống bằng cách cấp gold tuple cho mô hình.

### 4.3. So sánh sạch với baseline

Trong thí nghiệm chính, I dùng **đúng các tuple đã qua kiểm tra của B**, chỉ thay VA. Không thêm/xóa/đổi Aspect, Category hoặc Opinion; không dùng confidence của regressor để lọc tuple. Cả hai giữ đầy đủ ID.

Vì vậy F1 phần `(A,C,O)` phải bằng nhau. Chênh lệch cF1 đo tác động của dự đoán VA. Nếu chúng khác F1 phần rời rạc, cần kiểm tra code hoặc giải thích thay đổi ngoài thiết kế.

Chưa dùng I để cứu tuple B có VA không parse được trong phép so sánh chính. Khả năng cứu output có cấu trúc đúng nhưng VA hỏng là ablation riêng để tránh trộn tác động tăng recall với tác động hồi quy.

**Lợi ích kỳ vọng:** học khoảng cách số trực tiếp, dự đoán cảm xúc riêng theo từng tuple và bảo đảm VA đúng khoảng bằng thiết kế. Không bảo đảm cF1 tăng: encoder đóng băng có thể chưa đủ thông tin, dữ liệu ít có thể gây dự đoán gần trung bình, và tuple trích xuất sai vẫn không được điểm.

**Giới hạn rõ ràng:** I chưa sửa lỗi trích xuất/category của B; cần phân tích xem sai VA có đủ lớn để việc cải tiến này đáng làm. Đây là cải tiến phương pháp cho đồ án, không tuyên bố kiến trúc mới trên thế giới.

## 5. Hai lựa chọn phụ và khi nào dùng

| Lựa chọn | Pipeline | Khi phù hợp |
| --- | --- | --- |
| I-lite | B sinh target array gọn thay object JSON, giữ cùng kiểu dự đoán VA bằng token | Thời gian rất ngắn hoặc lỗi chủ yếu là định dạng/cắt output; đây là phương án cải tiến trong plan trước |
| I-structure | Sinh riêng `(A, Entity, Attribute, O)` rồi ghép Category, sau đó dự đoán VA | Sau baseline thấy sai category/nhãn hiếm mới là nút thắt; cần ablation riêng vì thay cả phần rời rạc |

Không đồng thời bật mọi cải tiến rồi quy tăng điểm cho một thành phần. Đề xuất ưu tiên **B + I hồi quy**, I-lite là đối chứng nếu đủ thời gian; I-structure là phương án chuyển hướng nếu audit lỗi mô hình chỉ ra cần cải thiện extraction/category hơn VA.

Starter kit chính thức không chỉ có LLM: `DimABSAModel.py` dùng BERT với các head start/end cho trích xuất theo hai chiều, category và hồi quy Valence/Arousal. Có thể dùng nó làm baseline tham khảo thêm; không nên gọi pipeline FLAN-T5 ở đây là bản sao baseline chính thức. [Mã mô hình](https://github.com/DimABSA/DimABSA2026/blob/bdc93be1224106ae7d3eb95739c02a76ed4ae8a1/starter_kit/task2task3/pipeline-based%20method/DimABSAModel.py), [tiền xử lý](https://github.com/DimABSA/DimABSA2026/blob/bdc93be1224106ae7d3eb95739c02a76ed4ae8a1/starter_kit/task2task3/pipeline-based%20method/DataProcess.py).

## 6. Vẫn trả lời được câu hỏi học riêng và học chung

| Chế độ train | B | I |
| --- | --- | --- |
| Laptop | Checkpoint L-B | L-B + head hồi quy học từ train laptop |
| Nhà hàng | Checkpoint R-B | R-B + head hồi quy học từ train nhà hàng |
| Chung hai miền | Checkpoint J-B | J-B + một head chung học từ tuple train hai miền, có domain trong input |

Như vậy có **6 hệ thống đánh giá**, nhưng chỉ **3 lần fine-tune bộ sinh + 3 lần fit head nhẹ** cho một seed. Đầu hồi quy chung dùng cùng nguyên tắc cân bằng domain; không cân bằng ngầm bằng số tuple của từng câu.

Mỗi regressor dùng encoder của đúng checkpoint B tương ứng, không khởi tạo lại encoder ngẫu nhiên. Tổng số tham số backbone được dùng chung, chỉ thêm head nhỏ. Chi phí suy luận I vẫn tăng vì phải encode từng tuple; batch các tuple và báo thời gian/câu.

So L-I với L-B và R-I với R-B để đo cải tiến VA; so J-B với L-B/R-B và J-I với L-I/R-I để đo học chung. J-B chọn một checkpoint bằng trung bình hai cF1 dev, J-I chọn một head checkpoint bằng cùng nguyên tắc; không chọn checkpoint riêng cho từng test của hệ thống chung.

## 7. Chứng minh improved có ích như thế nào?

1. Chấm cF1/cPrecision/cRecall bằng script chính thức, tách theo domain. Script chỉ nhận điểm liên tục khi phần rời rạc khớp; nếu trích xuất sai, VA tốt không cứu được tuple. [Mã chấm](https://github.com/DimABSA/DimABSA2026/blob/bdc93be1224106ae7d3eb95739c02a76ed4ae8a1/evaluation_script/metrics_subtask_1_2_3.py)
2. Kiểm tra F1 `(A,C,O)` của B và I bằng nhau như thiết kế.
3. So sai số V/A trên cùng tập tuple khớp; báo số tuple và nhóm VA cực trị.
4. Thêm đối chứng thay VA bằng trung bình **train của đúng domain**. Nếu regressor không tốt hơn mức này, chưa có bằng chứng nó học được cảm xúc theo ngữ cảnh.
5. Giữ nguyên chính sách dữ liệu/hậu xử lý giữa B và I. Ghi rõ I có thêm ngân sách fit head, không tuyên bố bằng chi phí hoàn toàn.
6. Chọn cấu hình bằng dev, khóa rồi mới đánh giá test. Nếu nhiều seed, giữ cùng seed cho các đối chiếu; nếu một seed, ghi giới hạn.

Kết quả mong muốn là I giảm sai số VA và tăng cF1 ở từng miền hoặc cải thiện trung bình mà vẫn báo rõ miền bị giảm. Chưa có kết quả nào được chứng minh ở giai đoạn đề xuất này.

## 8. Việc làm tiếp theo

1. Chốt chính sách NULL/tuple trùng trên bản dẫn xuất, tạo train/dev loader và serializer dùng chung.
2. Fine-tune B cho laptop trước, đo lỗi trích xuất, category, VA và output.
3. Fit head I trên encoder B đóng băng, so với B và MeanVA bằng dev.
4. Nếu VA không phải nút thắt, cân nhắc I-structure theo bằng chứng lỗi; nếu có lợi, giữ I hồi quy và mở sang nhà hàng/học chung.
5. Sau pilot, chốt cấu hình và tổng thời gian cho cả ba chế độ train.

## 9. Đặc tả cụ thể để bắt đầu viết code

### 9.1. B là mô hình nào, I là mô hình nào?

| Thành phần | B | I chính |
| --- | --- | --- |
| Mô hình sinh | FLAN-T5 fine-tuned trên train | Tái sử dụng đúng checkpoint B |
| Aspect/Category/Opinion | Do bộ sinh dự đoán | Giữ nguyên các ứng viên hợp lệ từ B |
| Điểm V/A | Do bộ sinh dự đoán bằng token | Do encoder B đóng băng + MLP dự đoán dưới dạng số |
| Phần được train thêm | Toàn bộ bộ sinh khi fine-tune B | Chỉ MLP hồi quy |
| Đầu vào chạy thực tế | Domain và Text | Domain và Text; tự gọi B rồi head hồi quy |
| Đầu ra | JSONL chính thức | Cùng schema JSONL chính thức |

I là **một pipeline hai bước**, không phải chỉ một hàm MLP nhận dữ liệu đã có sẵn aspect từ người dùng. Người dùng cuối không phải cung cấp A/C/O. Bộ sinh B vẫn sinh cả VA để làm baseline; I chủ động thay điểm của cùng các tuple đó để có phép đối chứng rõ ràng. Vì vậy chưa tuyên bố I tiết kiệm chi phí sinh token hoặc tăng tốc.

### 9.2. Training B

1. Tạo bản train dẫn xuất theo chính sách chung đã khóa.
2. Serialize input bằng một template cố định có Domain/Text. Target là danh sách quadruplet gold, không có ID.
3. Tokenize input và target. Padding target không tham gia loss; đo và ghi nhận mọi mẫu bị cắt theo giới hạn token.
4. Fine-tune encoder và decoder bằng token cross-entropy với teacher forcing: decoder học chuỗi target gold ở train.
5. Ở dev, dùng `generate` từ Text/Domain rồi chấm pipeline đầy đủ; không dùng target gold để dẫn decoder khi đo cF1.
6. Lưu checkpoint được chọn theo cF1 dev, tokenizer, template, cấu hình và log.

Khởi đầu với greedy decoding để dễ tái lập. Không chọn checkpoint chỉ theo loss vì output parse được, đúng span và đúng category mới tạo được tuple có điểm.

### 9.3. Training I

**Bước 1:** khóa checkpoint B, đặt encoder ở chế độ evaluation, tắt gradient. Không cập nhật encoder/decoder khi fit head; dropout của MLP được bật riêng ở train.

**Bước 2:** tạo một input hồi quy cho từng tuple gold train explicit. Ví dụ tự tạo về template, không phải bản ghi thật:

```text
Domain: laptop
Text: The battery is disappointing, but the screen looks excellent.
Aspect: battery
Category: BATTERY#GENERAL
Opinion: disappointing
```

Nhãn là V/A thật của tuple train; không tự suy ra điểm từ từ `disappointing`. Các trường A/C/O chỉ được cung cấp như gold ở bước train head, tương tự supervised learning thông thường.

**Bước 3:** encoder tạo hidden states; masked mean pooling lấy trung bình các vị trí không phải padding. MLP khởi đầu:

```text
h: vector chiều d_model
  → LayerNorm
  → Linear(d_model, 128)
  → GELU
  → Dropout(0.1)
  → Linear(128, 2)
  → Sigmoid
```

Đặt `y = (VA_gold − 1) / 8`, `y_pred = sigmoid(z)`; loss khởi đầu là trung bình SmoothL1 hai chiều. Khi xuất, chuyển về `VA_pred = 1 + 8 × y_pred` và làm tròn hai chữ số. Đây là giá trị thiết kế để pilot, chưa phải cấu hình tối ưu đã thực nghiệm.

**Bước 4:** fit MLP từ train, có thể cache biểu diễn encoder để giảm số lần chạy lặp. Cache phải gắn với checksum dữ liệu, tokenizer, template và checkpoint B cụ thể; không dùng lẫn encoder laptop, nhà hàng và joint.

**Bước 5:** đánh giá head trên các **tuple B đã dự đoán từ dev**. Chọn head bằng cF1 pipeline đầy đủ; không chỉ chọn bằng loss trên gold tuple dev. Mọi lựa chọn siêu tham số ở dev phải được ghi log.

Gold tuple ở dev có thể dùng cho chẩn đoán riêng nếu cần, nhưng không được dùng làm ứng viên input khi báo điểm toàn hệ thống. Không đưa VA gold hoặc VA của mẫu dev gần nhất vào input head.

### 9.4. Inference B/I trên cùng một câu

```text
Nhận Domain, ID, Text
  → B.generate(Text, Domain)
  → parser/hậu xử lý chung
  → lưu danh sách Q_B = [(Aspect, Category, Opinion, V_B, A_B)]
       ├─ B: xuất Q_B
       └─ I: với từng tuple trong Q_B:
              tạo input hồi quy từ Text/Domain/A/C/O
              encoder B đóng băng → MLP → (V_I, A_I)
              thay VA; giữ nguyên A/C/O và số tuple
              xuất Q_I
```

Cả hai xuất một bản ghi cho mỗi ID, kể cả danh sách rỗng. Khi so sánh chính, không chạy lại B theo cấu hình decoding khác cho I, không sửa category của riêng I và không lọc riêng tuple theo confidence. Tái sử dụng cùng output B đã lưu giúp bảo đảm điều đó.

### 9.5. Ranh giới khả năng của phương pháp

- Nếu B ghép sai aspect–opinion hoặc category sai, I vẫn sai phần cấu trúc.
- Nếu B bỏ sót một tuple, I không tự tạo lại nó trong thiết kế chính.
- Nếu B đã dự đoán VA rất tốt, head đóng băng có thể không giúp hoặc có thể làm giảm chất lượng.
- Nếu dữ liệu train ít hoặc lệch, head có thể dự đoán gần trung bình; phải kiểm tra bằng đối chứng MeanVA và nhóm cảm xúc cực trị.

Do đó tên đề tài/phần đóng góp nên nhấn mạnh **kiểm chứng hồi quy VA trên cấu trúc cố định và khả năng học đa miền**, không mô tả I như cải tiến toàn diện tất cả thành phần DimASQP.

## 10. Đề xuất bổ sung có thứ tự ưu tiên

### 10.1. Bắt buộc: đối chứng MeanVA

Giữ cấu trúc B, thay VA bằng hai trung bình train của đúng domain. Đây là đối chứng rất nhẹ, không cần huấn luyện mô hình. Nếu I không tốt hơn nó, cần xem lại biểu diễn input, pooling hoặc khả năng học ngữ cảnh. Trung bình phải tính trên bản train dẫn xuất cuối cùng sau xử lý trùng/NULL, không lấy con số audit trước xử lý làm mặc định cứng.

### 10.2. Nên thử sau I chính: pha trộn VA

Có thể kết hợp điểm do B sinh và điểm do head hồi quy:

```text
VA_mix = (1 − alpha) × VA_B + alpha × VA_I
alpha ∈ {0, 0.25, 0.5, 0.75, 1}
```

Hai điểm đầu vào đều hợp lệ nên phép pha trộn vẫn trong khoảng. Dùng một alpha cho cả V và A để hạn chế số tham số chọn trên dev. Chọn bằng dev, khóa rồi mới đánh giá test. Với mô hình chung, dùng một alpha chung chọn theo trung bình cF1 của hai dev.

Giữ **I chính = alpha 1** để đo hiệu quả hồi quy; báo I-mix thành cột/ablation riêng. Alpha 0 tái tạo baseline, nên việc tìm được cấu hình không kém B trên dev không tự chứng minh head có ích hoặc bảo đảm test không giảm. Alpha được chọn về 0 phải được diễn giải là chưa có bằng chứng cần dùng head.

Đây là mở rộng ưu tiên vì không cần backbone hoặc lần fine-tune bộ sinh mới. Nó vẫn dùng đúng cấu trúc chung và giúp kiểm tra hai cách dự đoán VA có bổ sung thông tin cho nhau hay không.

### 10.3. Khi còn thời gian: input/pooling hướng vào tuple

So sánh head cùng kiến trúc với input có/không có A/C/O, hoặc pooling toàn input với pooling tập trung vào các vị trí của tuple. Mục tiêu là kiểm tra head có dùng đối tượng đang đánh giá hay chỉ học cảm xúc chung của câu. Giữ cùng tập tuple B, ngân sách fit và loss để diễn giải khác biệt.

Nếu dùng pooling theo span, phải xử lý trường hợp cụm từ xuất hiện nhiều lần, sai lệch subword và trường hợp không xác định duy nhất vị trí. Không âm thầm chọn lần xuất hiện đầu nếu điều đó làm sai đối tượng.

Chưa ưu tiên mở khóa encoder, đổi backbone lớn hơn hoặc thêm RAG ở giữa kỳ. Các hướng đó tăng chi phí và làm khó xác định phần nào gây cải thiện. Nếu lỗi chính là cấu trúc, I-structure ở mục 5 là một nghiên cứu khác, cần tách khỏi phép đối chứng VA này.

## 11. Tổ chức code và mốc thực hiện đã thống nhất

Một project dùng chung các module. Cấu trúc dưới đây là **dự kiến**, chưa phải code mô hình đã được tạo:

```text
src/
  data.py              # reader, chính sách train, tạo mẫu theo domain
  serialization.py     # input/target, parser và hậu xử lý chung
  baseline.py          # nạp/fine-tune/generate bằng FLAN-T5
  va_regressor.py      # frozen encoder, pooling, head VA
  evaluation.py        # gọi metric chính thức + chẩn đoán
scripts/
  train_baseline.py
  train_va_head.py
  predict.py           # chọn B hoặc I, cùng đường xuất JSONL
  evaluate.py
configs/
  laptop.yaml
  restaurant.yaml
  joint.yaml
```

Quy trình giữa kỳ: chuẩn bị train/dev laptop → train L-B → lưu dự đoán L-B dev → fit L-I → so L-B/L-I/MeanVA → lấy ví dụ lỗi và kết quả thật cho slide. Output gồm bộ code chung, checkpoint L-B, head L-I, dự đoán dev và bảng metric. Dữ liệu nhà hàng đã audit nhưng chưa bắt buộc train ở mốc này.

Sau giữa kỳ: dùng cùng module cho R-B/R-I, rồi J-B/J-I. Với joint, encoder/generator là một checkpoint chung, head là một head chung, domain có trong input. Không thay thành hai head theo domain mà vẫn gọi đó là cùng một thiết lập joint nếu chưa có ablation tương ứng.

Kiểm tra quan trọng khi triển khai: B/I có cùng ID và khóa A/C/O; output rỗng không làm mất ID; encoder B không bị cập nhật khi fit head; head dùng đúng checkpoint; xử lý nhiều tuple/câu; VA hữu hạn/đúng khoảng; không cấp gold dev/test làm ứng viên. Đây là các kiểm tra ảnh hưởng trực tiếp đến độ tin cậy của thí nghiệm.
