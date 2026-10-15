# Tổng quan SemEval 2026 Task 3 — DimABSA

Ngày đối chiếu nguồn: **26/10/2026**. Tài liệu ghi mô tả bài toán và các lựa chọn ban đầu. Nhóm đã chốt DimASQP tiếng Anh cho Laptop và Restaurant. [Kế hoạch thực nghiệm cuối kỳ](final_protocol.md)

## 1. Phân biệt Task 3 và Subtask 3

**SemEval 2026 Task 3** gồm Track A — DimABSA và Track B — DimStance. Liên kết bạn cung cấp trỏ đến **Track A**, là trọng tâm tài liệu này. **Subtask 3 — DimASQP** chỉ là một bài toán con trong Track A.

Theo lịch công bố, giai đoạn đánh giá diễn ra **20–30/01/2026**; nhãn test đã được phát hành ngày **10/02/2026**. Dự án hiện có thể thực nghiệm lại trên dữ liệu công bố. [Nguồn: mô tả và thông báo chính thức](https://github.com/DimABSA/DimABSA2026)

## 2. Bài toán giải quyết điều gì?

DimABSA phân tích cảm xúc **theo từng khía cạnh**, sử dụng hai chiều liên tục:

| Thành phần | Ý nghĩa |
| --- | --- |
| Aspect (A) | Đối tượng được nhận xét, ví dụ `battery` |
| Category (C) | Nhóm khía cạnh, ví dụ `BATTERY#QUALITY` |
| Opinion (O) | Cụm từ thể hiện nhận xét, ví dụ `excellent` |
| Valence (V) | Mức độ tiêu cực đến tích cực |
| Arousal (A trong VA) | Mức độ kích hoạt cảm xúc: thấp đến cao |

V và A thuộc **[1, 9]**. Arousal cao có thể tích cực hoặc tiêu cực. Ký hiệu A trong tuple là Aspect, trong VA là Arousal.

### Ba subtask của Track A

| Subtask | Tên | Đầu vào → Đầu ra | Thước đo chính |
| --- | --- | --- | --- |
| 1 | DimASR | Văn bản + aspect cho trước → VA cho từng aspect | RMSE, thấp hơn tốt hơn |
| 2 | DimASTE | Văn bản → các bộ `(Aspect, Opinion, VA)` | cF1, cao hơn tốt hơn |
| 3 | DimASQP | Văn bản → các bộ `(Aspect, Category, Opinion, VA)` | cF1, cao hơn tốt hơn |

DimASQP kết hợp trích xuất, phân loại và hồi quy. [Nguồn: bài báo dữ liệu DimABSA, mục 1–4](https://arxiv.org/html/2601.23022v1)

## 3. Ví dụ đầu vào và đầu ra của DimASQP

**Ví dụ tự tạo**; các điểm VA chỉ để minh họa định dạng, không phải nhãn của ban tổ chức.

Đầu vào:

```json
{
  "ID": "demo_001",
  "Text": "The food was excellent, but the service was slow."
}
```

Đầu ra:

```json
{
  "ID": "demo_001",
  "Quadruplet": [
    {
      "Aspect": "food",
      "Category": "FOOD#QUALITY",
      "Opinion": "excellent",
      "VA": "8.00#7.00"
    },
    {
      "Aspect": "service",
      "Category": "SERVICE#GENERAL",
      "Opinion": "slow",
      "VA": "3.00#4.00"
    }
  ]
}
```

Mỗi dòng JSONL chứa một bản ghi. Giữ đúng `ID`, chữ hoa/thường của Aspect và Opinion; Category dùng `ENTITY#ATTRIBUTE` viết hoa. VA dùng chuỗi `V#A`, hai chữ số thập phân. Khi làm Subtask 2, dùng trường `Triplet` và bỏ Category; Subtask 1 dùng `Aspect_VA`. [Nguồn: quy định đầu ra](https://github.com/DimABSA/DimABSA2026#task-description)

## 4. Dữ liệu

Track A có **42.590 câu, 76.958 aspect instances**, bao phủ **sáu ngôn ngữ**: Anh, Trung, Nhật, Nga, Tatar và Ukraina; cùng **bốn miền**: nhà hàng, laptop, khách sạn và tài chính. Đây là quy mô tổng thể, không phải số mẫu của riêng một subtask. Tiếng Việt không nằm trong danh sách này.

Repository cũng cung cấp phiên bản cảm xúc phân loại. Khi thực hiện DimABSA, cần chọn dữ liệu chứa VA để giữ đúng mục tiêu dự đoán liên tục. [Nguồn: README dữ liệu](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset)

Các thư mục Track A được tổ chức thành `subtask_1`, `subtask_2`, `subtask_3` và `categorical`. [Nguồn: cấu trúc dữ liệu](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset/track_a)

**Đề xuất quản lý dữ liệu cho đồ án:** tải từ nguồn chính thức, ghi lại phiên bản, thống kê từng tập train/dev/test và kiểm tra trùng ID trước khi huấn luyện. Chọn cấu hình bằng dev; chỉ dùng nhãn test cho đánh giá cuối. Khi trình bày kết quả, ghi rõ ngôn ngữ, miền và subtask.

## 5. Đánh giá kết quả

### Subtask 1: sai số VA

Script chính thức tính:

```text
RMSE_VA = sqrt(sum_i[(V_pred_i - V_gold_i)^2
                    + (A_pred_i - A_gold_i)^2] / N)
```

N là số cặp VA được đánh giá. Tùy chọn `--do_norm` chia kết quả cho `sqrt(128)`; cần ghi rõ có dùng chuẩn hóa hay không.

### Subtask 2 và 3: continuous F1

cF1 yêu cầu khớp `(Aspect, Opinion)` ở Subtask 2 hoặc `(Aspect, Category, Opinion)` ở Subtask 3. Với tuple khớp, phần điểm nhận được là:

```text
distance = sqrt((V_pred - V_gold)^2 + (A_pred - A_gold)^2) / sqrt(128)
cTP = 1 - distance
cPrecision = tổng cTP / số tuple dự đoán
cRecall    = tổng cTP / số tuple gold
cF1        = 2 * cPrecision * cRecall / (cPrecision + cRecall)
```

Tuple sai phần rời rạc không nhận điểm cTP. VA ngoài khoảng hợp lệ và tuple dự đoán trùng bị xử lý là không hợp lệ. Script hiện chuyển các trường văn bản sang chữ thường trước khi so khớp; đầu ra vẫn nên tuân thủ định dạng ở mục 3. [Nguồn: mã chấm điểm chính thức](https://github.com/DimABSA/DimABSA2026/blob/main/evaluation_script/metrics_subtask_1_2_3.py)

**Ví dụ tính tay:** một tuple có phần rời rạc đúng, gold VA là `(8, 7)`, dự đoán `(7, 7)` thì cTP xấp xỉ `0,912`. Nếu đó là tuple duy nhất của cả hai tập, cF1 cũng xấp xỉ `0,912`.

README đánh giá hướng dẫn cài phụ thuộc và chạy script với `-t` chọn subtask, `-p` là dự đoán, `-g` là gold. Ví dụ dưới đây giả định đã tải mã chính thức vào `evaluation_script/` và chuẩn bị hai file tương ứng:

```powershell
python -m pip install -r evaluation_script/requirements.txt
python evaluation_script/metrics_subtask_1_2_3.py -t 3 -p predictions.jsonl -g gold.jsonl
```

Đây là hướng dẫn tham khảo; tài liệu này không tải dữ liệu hoặc chạy đánh giá. [Nguồn: hướng dẫn evaluation](https://github.com/DimABSA/DimABSA2026/tree/main/evaluation_script)

## 6. Phạm vi đề xuất cho dự án môn học

Phần này là **đề xuất triển khai**, không phải yêu cầu bắt buộc của ban tổ chức.

**Đề xuất ban đầu, chưa chốt:** chọn **Track A, Subtask 3 — DimASQP, tiếng Anh, miền nhà hàng** nếu mục tiêu môn học là xây dựng hệ thống NLP có đầu ra cấu trúc. Nếu thời gian hoặc tài nguyên hạn chế, chọn Subtask 1 để tập trung vào hồi quy cảm xúc. Chưa cần cam kết làm cả ba subtask. Các phương án ngoài nhà hàng và hướng tiếng Việt được bổ sung ở mục 8–9.

Tên đề tài gợi ý: **“Trích xuất khía cạnh, ý kiến và dự đoán cảm xúc liên tục trong đánh giá nhà hàng theo SemEval 2026 Task 3”**.

### Hướng tiếp cận

Starter kit chính thức cho Subtask 2–3 có hai nhánh: **LLM-based method** và **pipeline-based method**. [Nguồn: starter kit](https://github.com/DimABSA/DimABSA2026/tree/main/starter_kit/task2task3)

Có thể tổ chức thí nghiệm môn học như sau:

| Phương án | Cách làm dự kiến | Điểm cần kiểm chứng |
| --- | --- | --- |
| Baseline | Sinh JSON từ prompt cố định | Đúng schema, trích xuất đúng và VA hợp lệ |
| Cải tiến | Thêm ví dụ từ train, ràng buộc category và kiểm tra đầu ra | Có tăng cF1 trên dev hay không |
| Mở rộng nếu đủ tài nguyên | Fine-tune mô hình hoặc xây pipeline trích xuất rồi hồi quy VA | Mức cải thiện so với chi phí triển khai |

Để so sánh có ý nghĩa, dùng cùng tập dữ liệu và script chấm. Ghi lại cấu hình, prompt, seed nếu áp dụng, số lần chạy và tài nguyên sử dụng. Không chọn mô hình cụ thể trước khi biết GPU, thời hạn và yêu cầu môn học.

### Lộ trình và sản phẩm

1. **Khảo sát:** thống kê dữ liệu, phân bố VA, số tuple/câu và category.
2. **Baseline:** tạo dự đoán JSONL hợp lệ và chấm bằng script chính thức.
3. **Cải tiến:** thay đổi từng yếu tố, chọn bằng dev và ghi nhận kết quả.
4. **Phân tích lỗi:** tách lỗi aspect, opinion, category, VA và lỗi định dạng.
5. **Bàn giao:** mã chạy được, hướng dẫn tái lập, bảng kết quả test, ví dụ lỗi và báo cáo.

Những tình huống nên khảo sát gồm câu chứa nhiều đối tượng, phủ định, từ tăng/giảm mức độ và cách ghép aspect với opinion. Đặc biệt, cần kiểm tra liệu lỗi nằm ở trích xuất hay dự đoán VA: chỉ nhìn cF1 tổng sẽ khó xác định hướng cải tiến.

## 7. Tài nguyên bắt đầu

- [Mô tả Track A và ba subtask](https://github.com/DimABSA/DimABSA2026#track-a-dimabsa)
- [Danh sách category hợp lệ](https://github.com/DimABSA/DimABSA2026#full-list-of-aspect-categories)
- [Dữ liệu Track A](https://github.com/DimABSA/DimABSA2026/tree/main/task-dataset/track_a)
- [Starter kit](https://github.com/DimABSA/DimABSA2026/tree/main/starter_kit)
- [Script và hướng dẫn đánh giá](https://github.com/DimABSA/DimABSA2026/tree/main/evaluation_script)
- [Bài báo dữ liệu DimABSA](https://arxiv.org/abs/2601.23022)

## 8. Cân nhắc các miền ngoài nhà hàng

### 8.1. Các lựa chọn có dữ liệu DimABSA chính thức

| Miền | Ngôn ngữ | Subtask hỗ trợ |
| --- | --- | --- |
| Laptop | Anh, Trung | 1, 2, 3 |
| Khách sạn | Nhật | 1, 2, 3 |
| Tài chính | Nhật, Trung | Chỉ 1 |

Không phải mọi tổ hợp miền–ngôn ngữ đều có dữ liệu. Tiếng Việt không nằm trong Track A. [Nguồn: bảng dữ liệu chính thức](https://github.com/DimABSA/DimABSA2026#datasets)

**Đánh giá lựa chọn cho đồ án — nhận định đề xuất:**

| Miền | Khía cạnh minh họa | Ưu điểm cho đồ án | Công việc cần lưu ý |
| --- | --- | --- | --- |
| Laptop | Pin, màn hình, bàn phím, hiệu năng | Gần chuyên ngành CNTT; dễ xây demo giải thích từng nhận xét | Thuật ngữ kỹ thuật, nhiều linh kiện và category cần phân biệt |
| Khách sạn | Phòng, vệ sinh, vị trí, nhân viên | Dễ hiểu giá trị ứng dụng; phù hợp nếu quan tâm du lịch | Với benchmark này, cần đọc và phân tích lỗi tiếng Nhật |
| Tài chính | Lợi nhuận, doanh thu, chi phí | Có hướng nghiên cứu khác biệt về cảm xúc trong thông tin kinh tế | Cần kiến thức ngữ cảnh; chỉ phù hợp Subtask 1 trong dữ liệu chính thức |

**Ưu tiên đề xuất: laptop tiếng Anh** nếu muốn đổi miền và vẫn làm DimASQP trên benchmark có sẵn. Khách sạn phù hợp khi nhóm có người đọc tiếng Nhật; tài chính phù hợp nếu chấp nhận tập trung hồi quy VA.

### 8.2. Các miền có thể mở rộng ngoài benchmark

Những ý tưởng sau cần khảo sát hoặc tạo dữ liệu phù hợp; tài liệu chưa xác nhận có sẵn bộ nhãn DimASQP đầy đủ cho chúng.

| Miền mở rộng | Ví dụ khía cạnh | Định hướng đồ án |
| --- | --- | --- |
| Điện thoại | Pin, camera, màn hình, hiệu năng | Ứng viên ưu tiên nếu muốn làm tiếng Việt; gần miền laptop |
| Thương mại điện tử | Chất lượng hàng, đóng gói, giao hàng, hậu mãi | Nên giới hạn một nhóm hàng để kiểm soát category |
| Ứng dụng/phần mềm | Giao diện, độ ổn định, tính năng, quảng cáo | Phù hợp demo phân tích phản hồi người dùng; cần định nghĩa taxonomy riêng |
| Giáo dục | Nội dung, giảng dạy, bài tập, cơ sở vật chất | Gần bối cảnh môn học; cần kiểm tra dữ liệu có nhãn theo khía cạnh hay chỉ nhãn toàn câu |

## 9. Có nên dùng tiếng Việt?

**Có thể, nếu xác định đây là phần mở rộng nghiên cứu của dự án.** Để ưu tiên tiến độ và so sánh kết quả rõ ràng, đề xuất giữ benchmark tiếng Anh làm phần chính, rồi thêm thực nghiệm tiếng Việt nếu đủ nguồn lực.

### 9.1. Nguồn tiếng Việt có thể tham khảo

- **UIT-ViSFD:** bộ phản hồi điện thoại tiếng Việt của nhóm tác giả, gồm 11.122 bình luận được gán nhãn, phục vụ nghiên cứu ABSA. [Repository tác giả](https://github.com/LuongPhan/UIT-ViSFD), [bài báo SA2SL](https://arxiv.org/abs/2105.15079).
- **VLSP 2018:** ABSA nhà hàng và khách sạn với cặp category–polarity; polarity gồm positive, negative, neutral. Đây không phải schema quadruplet–VA của DimASQP. [Mô tả chính thức](https://vlsp.org.vn/node/82). Trang tài nguyên hướng dẫn thủ tục xin quyền truy cập. [Hướng dẫn VLSP](https://vlsp.org.vn/index.php/resources).
- **UIT-ViSD4SA:** có nhãn span phục vụ ABSA, đáng khảo sát nếu chọn hướng trích xuất. Nhãn span không đồng nghĩa đã có đủ bộ `(Aspect, Category, Opinion, VA)`. [Bài báo của tác giả](https://arxiv.org/abs/2110.07833).

Trong các nguồn vừa đối chiếu, **chưa xác nhận một bộ tiếng Việt sẵn dùng có đầy đủ nhãn DimASQP và điểm VA tương thích**. Điều này không chứng minh rằng không tồn tại bộ dữ liệu khác; cần khảo sát thêm trước khi chốt đề cương tiếng Việt.

### 9.2. Phần công việc tăng thêm

1. **Định nghĩa nhãn:** thống nhất category, cách đánh dấu aspect/opinion và hướng dẫn chấm V, A.
2. **Tạo gold đáng tin cậy:** người gán nhãn cần đánh giá độc lập, kiểm tra bất đồng và đối chiếu hướng dẫn.
3. **Giữ cấu trúc trích xuất:** tiếng lóng, viết tắt, thiếu dấu và từ đa âm tiết có thể làm khó xác định đúng chuỗi cần trích xuất. Nếu chuẩn hóa văn bản, phải giữ ánh xạ về văn bản gốc.
4. **Tách riêng đánh giá:** không so trực tiếp cF1 trên tập tiếng Việt tự tạo với cF1 trên tập tiếng Anh khác dữ liệu để kết luận mô hình tốt hơn.

Không thể suy ra hai điểm VA đáng tin cậy chỉ bằng phép đổi `positive → 8`, `negative → 2`, hoặc đổi sao đánh giá. Cách đó tự đặt thêm thông tin về cường độ và arousal mà nhãn gốc không cung cấp.

Nếu dịch dữ liệu chính thức sang tiếng Việt, phải căn chỉnh lại aspect/opinion và kiểm tra cảm xúc sau dịch. Nhãn VA giữ nguyên chỉ là nhãn chuyển giao, cần thẩm định. Nếu dùng LLM để hỗ trợ gán nhãn, tách rõ nhãn đề xuất và nhãn đã được người kiểm tra; không dùng chính mô hình tạo nhãn làm bằng chứng duy nhất cho chất lượng của nó.

### 9.3. Ba phương án để quyết định

| Phương án | Phù hợp khi | Phạm vi đề xuất |
| --- | --- | --- |
| Laptop tiếng Anh | Cần kết quả benchmark và tiến độ chắc chắn | DimASQP với dữ liệu chính thức, baseline, cải tiến và phân tích lỗi |
| Tiếng Anh chính + tiếng Việt mở rộng | Muốn có ứng dụng tiếng Việt nhưng vẫn giữ mốc đánh giá | Hoàn thành baseline chính trước; làm một tập pilot tiếng Việt có người kiểm tra |
| Tiếng Việt là trọng tâm | Giảng viên chấp nhận đóng góp về dữ liệu và nhóm có người gán nhãn | Điện thoại là miền ưu tiên khảo sát; cân nhắc Subtask 1 trước khi mở rộng sang trích xuất đầy đủ |

Nếu chọn phương án cuối, nên làm pilot khoảng **50–100 câu** để đo thời gian gán nhãn và mức bất đồng trước khi cam kết quy mô. Đây là đề xuất thử tính khả thi, chưa phải quy mô đủ cho benchmark hoặc huấn luyện.

Ở giai đoạn chọn đề tài, nhóm đã cân nhắc Laptop tiếng Anh và khả năng mở rộng sang tiếng Việt. Phạm vi thực nghiệm đã chọn gồm Laptop và Restaurant tiếng Anh. [Thiết kế và lộ trình hiện hành](final_protocol.md)
