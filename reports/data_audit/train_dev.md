# Audit dữ liệu phục vụ đề xuất pipeline

Chỉ đọc bốn file train/dev từ manifest; không tải hoặc đọc test. Category, VA và số câu nhiều tuple dưới đây tính trên các tuple có Aspect/Opinion khác NULL khi có ghi explicit.

| Domain | Split | Câu | Tuple gốc | Tuple có NULL | Tuple explicit | Category explicit | Câu nhiều tuple explicit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| laptop | train | 4076 | 5773 | 2496 | 3277 | 109 | 703 |
| laptop | dev | 200 | 317 | 0 | 317 | 49 | 93 |
| restaurant | train | 2284 | 3659 | 1229 | 2430 | 13 | 663 |
| restaurant | dev | 200 | 408 | 0 | 408 | 14 | 131 |

NULL được nhận diện bằng so sánh chuỗi không phân biệt hoa/thường sau strip. Trùng văn bản dùng casefold và gộp whitespace; chưa có kiểm tra trùng ngữ nghĩa. Độ dài là số từ tách bằng whitespace, không phải token của mô hình.

## laptop

- Category train explicit có <=10 tuple: 67 / 109.
- Câu train không còn tuple sau lọc NULL: 1792.
- VA trung bình train explicit: V=6.2851, A=7.0741.
- Độ lệch chuẩn VA train explicit: V=1.8433, A=0.8211.
- Dev có văn bản trùng train sau chuẩn hóa: 1.
- ID dev xuất hiện ở train: 0.
- Category explicit dev chưa thấy trong train explicit: ['BATTERY#PORTABILITY', 'GRAPHICS#QUALITY', 'MOUSE#OPERATION_PERFORMANCE'].

## restaurant

- Category train explicit có <=10 tuple: 1 / 13.
- Câu train không còn tuple sau lọc NULL: 836.
- VA trung bình train explicit: V=6.5535, A=7.208.
- Độ lệch chuẩn VA train explicit: V=1.8534, A=0.9236.
- Dev có văn bản trùng train sau chuẩn hóa: 0.
- ID dev xuất hiện ở train: 0.
- Category explicit dev chưa thấy trong train explicit: ['AMBIENCE#STYLE_OPTIONS', 'RESTAURANT#STYLE_OPTIONS', 'SERVICE#PRICES', 'SERVICE#QUALITY'].
