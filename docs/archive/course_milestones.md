# Mốc giữa kỳ và cuối kỳ cho đồ án DimASQP hai domain

Cập nhật: **30/10/2026**. Áp dụng cho Subtask 3, tiếng Anh, laptop và nhà hàng; kế thừa [kế hoạch hai domain](two_domain_plan.md) và [đề xuất pipeline](midterm_pipelines.md).

## 1. Yêu cầu môn học và cách hiểu phạm vi

Theo thông tin giảng viên được cung cấp:

- Nhóm tự chọn chủ đề phù hợp.
- Giữa kỳ: slide giới thiệu chủ đề, các phương pháp hiện có và mục tiêu/mức độ giải quyết của nhóm.
- Cuối kỳ: slide trình bày và báo cáo nêu rõ những gì đã triển khai, đánh giá mức độ giải quyết.
- Báo cáo cuối kỳ tối thiểu 15 trang, có phần nêu rõ mức/phần đóng góp của từng thành viên vào báo cáo.

Thông báo này **không nêu yêu cầu giữa kỳ phải có mô hình hoàn chỉnh, cuối kỳ phải vượt SOTA hoặc bản improved nhất thiết thắng baseline**. Các mục tiêu thực nghiệm dưới đây là đề xuất để bài tập lớn có bằng chứng rõ ràng, không phải yêu cầu bổ sung của giảng viên.

Ngày báo cáo, thời lượng trình bày, số thành viên và tài nguyên chưa được cung cấp. Các mốc dùng thứ tự công việc, chưa gán ngày tuyệt đối. Số slide và số trang theo chương bên dưới là gợi ý.

## 2. Giữa kỳ: hiểu bài toán, có cơ sở lựa chọn và kế hoạch khả thi

### 2.1. Phần cần thể hiện theo yêu cầu đã nhận

| Nội dung | Nhóm cần trình bày được |
| --- | --- |
| Chủ đề | Vì sao chọn DimASQP; đầu vào/đầu ra; ví dụ một câu có nhiều tuple |
| Phương pháp hiện có | So sánh hướng sinh cấu trúc và hướng encoder/trích xuất + hồi quy; dẫn tài liệu gốc |
| Dữ liệu | Laptop và nhà hàng tiếng Anh; cấu trúc nhãn; split và đặc điểm train/dev |
| Mục tiêu/mức độ giải quyết | Xây baseline, kiểm chứng cải tiến VA, so sánh học riêng/chung; nêu giới hạn |

Khi giới thiệu phương pháp hiện có, phân biệt điều bài báo/starter kit đã làm với thiết kế nhóm đề xuất. Không gọi pipeline dự định triển khai là một phương pháp đã được chứng minh.

### 2.2. Mức nên đạt để giảm rủi ro cuối kỳ

- [ ] Chốt phạm vi, hai pipeline B/I và ba chế độ train: laptop, nhà hàng, chung.
- [ ] Có tài liệu đọc và bảng so sánh khoảng 3–5 nghiên cứu/phương pháp liên quan, đủ giải thích quyết định thiết kế.
- [ ] Có audit train/dev, hiểu `NULL`, category hiếm/chưa thấy và chính sách xử lý dự kiến.
- [ ] Có script đọc dữ liệu, chuyển target và xuất JSONL đúng schema.
- [ ] Chạy thử pipeline chấm trên mẫu kiểm tra để xác nhận cách dùng metric; không gọi kiểm tra này là kết quả mô hình.
- [ ] Benchmark phần cứng; theo phương án đã thống nhất, train thử baseline laptop L-B, fit head L-I và so sánh trên cùng laptop dev để có kết quả sơ bộ.
- [ ] Có phân công, thứ tự triển khai và phương án giảm tải.

**Mức nhóm đã chọn:** trình bày được thiết kế và dữ liệu, có luồng đọc–train–predict–chấm chạy được cho **L-B và L-I**, kèm checkpoint baseline, head VA, dự đoán dev và kết quả sơ bộ. Nhà hàng/học chung và đánh giá test thuộc mốc cuối kỳ. Đây là mục tiêu của nhóm, không phải yêu cầu code được nêu thêm bởi giảng viên.

Nếu có kết quả pilot, ghi rõ dùng bao nhiêu train, bao nhiêu epoch và tập đánh giá nào. Không so kết quả trên một tập con với kết quả full dataset như thể cùng thiết lập. Không dùng dự đoán minh họa tự viết để thay kết quả thật.

### 2.3. Dàn ý slide giữa kỳ gợi ý: 8–10 slide

1. Tên đề tài, thành viên và lý do chọn.
2. DimASQP và ví dụ đầu vào/đầu ra.
3. Hai domain và kết quả khảo sát dữ liệu.
4. Các phương pháp hiện có và hạn chế liên quan.
5. Pipeline baseline.
6. Pipeline improved và giả thuyết cần kiểm chứng.
7. Câu hỏi nghiên cứu, ma trận riêng/chung và metric.
8. Tiến độ thật, kết quả pilot nếu có.
9. Phân công, tài nguyên và kế hoạch đến cuối kỳ.

Có thể gộp/tách tùy thời lượng giảng viên cho phép. Phần kết quả sơ bộ là bổ sung có ích, không thay nội dung giới thiệu phương pháp và mục tiêu.

## 3. Cuối kỳ: có triển khai, kết quả và đánh giá giới hạn

Theo yêu cầu môn học, cần slide cuối kỳ và báo cáo tối thiểu 15 trang kèm đóng góp thành viên. Để đáp ứng tốt phần “đã triển khai, đánh giá mức độ giải quyết”, đề xuất hoàn thành bộ thực nghiệm sau.

### 3.1. Bộ thực nghiệm mục tiêu

| Hệ thống | Thành phần | Kết quả cần có |
| --- | --- | --- |
| L-B | Bộ sinh baseline học laptop | cF1/cPrecision/cRecall laptop |
| L-I | L-B + head hồi quy VA laptop | So với L-B trên cùng tuple |
| R-B | Bộ sinh baseline học nhà hàng | cF1/cPrecision/cRecall nhà hàng |
| R-I | R-B + head hồi quy VA nhà hàng | So với R-B trên cùng tuple |
| J-B | Một bộ sinh học cả hai domain | Kết quả tách theo domain |
| J-I | J-B + một head hồi quy chung | So với J-B và với các mô hình riêng |

Đây là 6 hệ thống đánh giá, ứng với 3 lần fine-tune bộ sinh và 3 lần fit head nhẹ cho một seed. Improved tái sử dụng đúng tuple baseline, chỉ thay VA; F1 phần rời rạc phải giữ nguyên trong phép so sánh chính.

Giữ nguyên split chính thức, dùng dev chọn cấu hình/checkpoint; khóa hệ thống trước khi mở test gold để chấm cuối. Báo số seed và chi phí bổ sung của improved. Khi học chung, dùng một checkpoint/head chung được chọn bằng trung bình hai cF1 dev.

### 3.2. Các câu hỏi báo cáo phải trả lời được

1. **Baseline giải quyết được đến đâu?** Có điểm và các lỗi còn lại ở từng domain.
2. **Improved có giúp không?** Có chênh lệch cF1 và sai số VA trên cùng các tuple khớp; có đối chứng VA trung bình train nếu thực hiện.
3. **Học chung có giúp không?** Có so sánh cùng phiên bản phương pháp trên cùng test của từng domain.
4. **Giới hạn là gì?** Nhãn hiếm, sai trích xuất, lệch phân bố, tài nguyên và độ ổn định giữa các lần chạy.

Kết quả âm vẫn trả lời được câu hỏi nghiên cứu. Nếu improved hoặc học chung kém hơn, cần đưa bằng chứng và phân tích nguyên nhân khả dĩ, không sửa bảng hoặc tiếp tục tuning theo test để tạo kết luận tích cực.

### 3.3. Sản phẩm nên có

- [ ] Mã dữ liệu, train, predict và gọi chấm điểm chạy được.
- [ ] Bảng kết quả đầy đủ, có nguồn log và cấu hình đi kèm.
- [ ] Phân tích lỗi riêng laptop/nhà hàng, có ví dụ đúng và sai.
- [ ] Checkpoint hoặc hướng dẫn tái tạo; ghi phiên bản dữ liệu, mô hình và môi trường.
- [ ] Slide cuối kỳ và báo cáo đủ độ dài, có phần đóng góp từng thành viên.
- [ ] Demo đơn giản hoặc notebook chạy dự đoán để minh họa nếu kịp.

Demo web là sản phẩm bổ sung; thông báo giảng viên chưa yêu cầu. Nếu thiếu thời gian, ưu tiên thí nghiệm, báo cáo và hướng dẫn chạy trước việc làm giao diện.

## 4. Cấu trúc báo cáo cuối kỳ gợi ý

Đề xuất viết khoảng **17–20 trang nội dung chính** để có dư địa cho hình và phân tích; mức chính thức được cung cấp là tối thiểu 15 trang. Việc chủ động dành đủ trang nội dung là khuyến nghị, không phải quy định đã xác nhận về cách tính bìa, mục lục hoặc tài liệu tham khảo.

| Phần | Trang dự kiến | Nội dung chính |
| --- | ---: | --- |
| Giới thiệu và mục tiêu | 1 | Vấn đề, phạm vi, câu hỏi nghiên cứu |
| Cơ sở và nghiên cứu liên quan | 3 | ABSA/VA/DimASQP, các hướng hiện có và vị trí đề tài |
| Dữ liệu và tiền xử lý | 2 | Hai domain, thống kê, NULL, nhãn hiếm và split |
| Phương pháp triển khai | 3 | Baseline, improved, head hồi quy, học riêng/chung |
| Thiết lập thực nghiệm | 2 | Cấu hình, ngân sách, metric, cách chọn checkpoint |
| Kết quả và phân tích | 4 | Bảng so sánh, VA, lỗi từng miền, kết quả âm và giới hạn |
| Kết luận và hướng phát triển | 1 | Mức đạt được so với mục tiêu |
| Đóng góp thành viên | 1 | Phần báo cáo, công việc triển khai và bằng chứng |
| **Tổng dự kiến** | **17** | Chưa tính bìa, mục lục và tài liệu tham khảo |

Không tăng độ dài bằng ảnh code hoặc lý thuyết sao chép. Dành đủ chỗ cho điều nhóm thực sự làm, kết quả đo được và phân tích.

## 5. Ghi nhận đóng góp thành viên từ sớm

Bắt đầu ghi ngay trước giữa kỳ, không chờ cuối kỳ mới ước lượng. Yêu cầu giảng viên nhấn mạnh phần đóng góp **vào báo cáo**, vì vậy không chỉ ghi ai viết code.

Mẫu bảng:

| Thành viên | Phần báo cáo phụ trách | Phần triển khai/thí nghiệm | Phần rà soát | Bằng chứng/mức hoàn thành |
| --- | --- | --- | --- | --- |
| Điền tên | Chương/mục cụ thể | Module hoặc run ID cụ thể | Mục đã kiểm tra | Commit, log, bản thảo và kết quả đã bàn giao |

Nếu nhóm dùng tỷ lệ phần trăm, thống nhất rõ tỷ lệ áp dụng cho công sức báo cáo hay toàn dự án, tránh trộn hai loại. Mỗi bạn nên trình bày được phần mình phụ trách và các kết luận chính của nhóm.

## 6. Thứ tự ưu tiên sau giữa kỳ

1. Hoàn thiện baseline laptop, thử head improved và kiểm tra phép so sánh.
2. Áp dụng cùng code cho nhà hàng; có kết quả riêng hai miền.
3. Chạy mô hình chung và head chung; phân tích tăng/giảm ở từng domain.
4. Khóa cấu hình, chấm test, hoàn thiện log và phân tích.
5. Viết báo cáo, slide, hướng dẫn; thêm demo nếu còn thời gian.

Khởi tạo báo cáo từ giai đoạn giữa kỳ: phần vấn đề, phương pháp liên quan và dữ liệu có thể viết trước, rồi cập nhật phần triển khai/kết quả. Đề xuất dành khoảng 20–25% quỹ thời gian còn lại trước hạn cuối kỳ cho báo cáo, slide và kiểm tra tái lập.

Nếu thiếu tài nguyên, giảm số mô hình ứng viên, tuning và số seed trước; chưa mở thêm ngôn ngữ, domain hoặc kiến trúc mới. Nếu không kịp hoàn thành ma trận đã đề xuất, báo đúng các hệ thống đã chạy và giới hạn kết luận; không coi phần dự định làm là phần đã giải quyết.

## 7. Tiến độ hiện tại của project

**Đã có:** tổng quan bài toán, kế hoạch hai domain, đề xuất baseline/improved; đã tải bốn file train/dev, lưu manifest và chạy audit dữ liệu.

**Chưa có:** triển khai train/predict/chấm mô hình, checkpoint baseline, head improved, kết quả cF1, mô hình chung và slide/báo cáo trình bày.

Vì vậy, việc tiếp theo phù hợp nhất cho giữa kỳ là chuẩn bị phần giới thiệu/phương pháp từ tài liệu hiện có, đồng thời xây pilot L-B/L-I trên laptop và quy trình đánh giá. Không cần chạy đủ sáu hệ thống trước giữa kỳ. Thiết kế chi tiết training/inference và các đối chứng bổ sung nằm ở mục 9–11 của tài liệu pipeline.
