# Lộ trình đã thống nhất: train full, kiểm tra A/C/O, thử beam và span

Tài liệu lưu phương án thử nghiệm tháng 10. Hướng cú pháp và BM25 được mô tả trong [kế hoạch cú pháp đã lưu](syntax_bm25_plan.md).

Cập nhật: **31/10/2026**. Đề tài: **DimASQP: Cảm xúc đa chiều**, Nhóm 13. Đây là quyết định về thứ tự thực nghiệm; chưa bổ sung code beam/span hoặc chạy train full trong bước ghi nhận này.

## 1. Giữ phương pháp B/I hiện tại

- **B:** fine-tune FLAN-T5-base để sinh danh sách `(Aspect, Category, Opinion, VA)`.
- **I-VA:** dùng cùng các bộ A/C/O của B, encoder B đóng băng và MLP hồi quy để dự đoán lại VA.
- Dùng cùng dữ liệu, parser, kiểm tra đầu ra và script chấm chính thức khi so B/I. I-VA giữ nguyên số bộ và A/C/O của B.
- Giữa kỳ giữ phương án này. Chưa đổi sang mô hình lớn hơn hoặc thay hẳn bộ sinh bằng kiến trúc span.

Pilot laptop hiện có: 256 câu train, 338 bộ bốn; dev 200 câu, 317 bộ bốn. cF1 B = 18,63%, I-VA = 19,86%, MeanVA = 18,36%; F1 A/C/O = 21,72% ở cả B/I. Đây là kết quả một seed, đã dùng dev chọn mô hình, chưa phải kết quả train full hoặc test.

## 2. Bước đầu: huấn luyện đầy đủ và phân tích lỗi

Laptop có **2.284 câu / 3.264 bộ bốn train** sau tiền xử lý. B học toàn bộ tập này, I-VA fit head bằng toàn bộ tuple train tương ứng. Giữ nguyên 200 câu dev và nhãn chuẩn. Không gộp dev vào train.

Chạy và lưu B-full, I-VA-full, MeanVA-full với greedy decoding làm mốc. Ghi checkpoint, raw output, cấu hình, số tuple bị loại và điểm chính thức. Không quy chênh lệch giữa pilot và full hoàn toàn cho thay đổi phương pháp: lượng dữ liệu cũng khác.

Trước khi bổ sung span, phân loại lỗi trên dev:

| Dấu hiệu | Hướng cần xem xét |
| --- | --- |
| Aspect hoặc Opinion sai ranh giới / không khớp cụm gốc | Dự đoán span hoặc ràng buộc sao chép cụm từ |
| Tìm đúng các cụm nhưng nối nhầm cặp | Học quan hệ Aspect–Opinion |
| Cặp Aspect–Opinion đúng nhưng Category sai | Cải thiện Category; span đơn thuần chưa giải quyết lỗi này |
| Bỏ sót các bộ trong câu nhiều ý kiến | Kiểm tra cách sinh, độ dài đầu ra, rồi thử hướng span/quan hệ nếu phù hợp |
| Định dạng sai hoặc đầu ra bị cắt | Kiểm tra parser, token kết thúc và giới hạn độ dài |

Đo F1 Aspect/Opinion, F1 cặp A–O, F1 A/C/O, cPrecision/cRecall/cF1 và ví dụ lỗi. Category trên các cặp A–O khớp chỉ là chỉ số chẩn đoán. Không chọn một ngưỡng F1 tùy ý để tự động quyết định đổi kiến trúc.

## 3. Thử beam trước khi thêm thành phần phải huấn luyện

Beam là thử nghiệm tùy chọn, nên làm sau mốc full-greedy vì nhẹ hơn việc xây bộ tìm span mới:

- Cùng checkpoint B-full, thử `num_beams` trong `{1, 2, 4}`, `do_sample=False`, trả một chuỗi cho mỗi câu.
- Giữ cùng giới hạn đầu ra, tokenizer và parser. Đo chất lượng và thời gian thực tế.
- Với mỗi cấu hình decoding, B và I-VA nhận cùng các bộ A/C/O vừa sinh. Có thể giữ head VA cố định để đo ảnh hưởng của decoding trước.
- Chọn bằng dev; beam lớn hơn không mặc định tốt hơn. Tạo tên run/cache khác để không dùng lẫn output greedy và beam.

[Tài liệu beam search của Transformers](https://huggingface.co/docs/transformers/v4.57.1/en/generation_strategies#beam-search).

## 4. Bổ sung tìm A/O khi lỗi trích xuất còn là nút thắt

Giữ định hướng FLAN-T5 sinh bộ bốn và hồi quy VA. Nếu phân tích lỗi ủng hộ, nghiên cứu thêm mô-đun nhận diện vị trí bắt đầu/kết thúc của Aspect và Opinion để hỗ trợ hoặc ràng buộc bộ sinh.

Phân biệt rõ:

1. **Tìm lại chuỗi A/O đã sinh trong câu:** hậu xử lý, có thể phục hồi chuỗi gốc khi ánh xạ được xác định. Không tự tìm thêm A/O bị bỏ sót. Notebook hiện đã kiểm tra span sau sinh.
2. **Dự đoán A/O từ câu trước hoặc cùng lúc sinh:** thành phần học mới, cần nhãn vị trí và huấn luyện thêm. Có thể tận dụng encoder T5; chưa cần đổi backbone.

Chốt cách đưa ứng viên span vào bộ sinh sau khi biết lỗi thực tế. Chỉ kiểm tra rồi loại thêm tuple có thể giảm recall. Giới hạn cứng theo span dự đoán cũng có thể bỏ mất bộ đúng nếu bộ tìm span bỏ sót.

Phải học/kiểm soát ghép cặp Aspect–Opinion và dự đoán Category. Không mặc định nối với Opinion gần nhất. Tạo nhãn vị trí từ các bộ bốn train, xử lý cụm xuất hiện nhiều lần và ánh xạ token sang văn bản gốc. Dev/test chỉ nhận span dự đoán, không nhận span gold.

Nếu cập nhật encoder của bộ sinh, phải fit lại head VA tương ứng; không dùng cache đặc trưng hoặc head sai checkpoint. Nếu chuyển sang T5 encoder với toàn bộ các head span–quan hệ–category–VA và bỏ decoder, ghi nhận đây là một kiến trúc khác, vượt mức bổ sung nhẹ cho pipeline sinh hiện tại.

[Tham khảo Span-ASTE](https://aclanthology.org/2021.acl-long.367/): nghiên cứu span và quan hệ A–O cho ASTE; việc bổ sung Category và VA cho DimASQP là phần thiết kế cần thực nghiệm của nhóm.

## 5. Tách tác dụng của từng thay đổi

| Cấu hình bộ trích xuất trên cùng full train | Mục đích |
| --- | --- |
| FLAN-T5, greedy | Mốc đối chứng |
| FLAN-T5, beam | Đo tác dụng của cách giải mã |
| FLAN-T5 có hỗ trợ span, greedy | Đo tác dụng của thành phần span |
| FLAN-T5 có hỗ trợ span, beam | Tùy chọn, kiểm tra khả năng kết hợp |

Chấm F1 A/C/O để đánh giá trích xuất, rồi cF1 với VA sinh và VA hồi quy. Trong mỗi cấu hình, phép so B/I-VA vẫn giữ cùng ứng viên. Nếu kết hợp span và beam có tăng điểm, chỉ phân tách đóng góp khi đã có các đối chứng riêng ở trên. Không khẳng định VA tốt hơn từ MAE của hai hệ thống khớp các tập tuple khác nhau mà không kiểm tra thêm trên tập khớp chung.

Thử mở rộng trước trên **laptop**, giữ ma trận chính laptop / nhà hàng / chung hai miền ở quy mô phù hợp. Không bắt buộc nhân toàn bộ lựa chọn span/beam cho cả ba chế độ train. Khóa cấu hình bằng dev trước khi chấm test. Báo cả trường hợp không cải thiện và chi phí tăng thêm.
