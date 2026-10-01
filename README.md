# DimASQP · Nhóm 13

Đồ án SemEval-2026 Task 3, Track A, Subtask 3 trên đánh giá Laptop và Restaurant tiếng Anh. **B** dùng FLAN‑T5-base sinh bộ rồi dùng BM25 sửa Attribute. **I** nhận đúng các bộ đó và dùng một đầu hồi quy để dự đoán lại Valence và Arousal. Nhóm đã chấm full dev ở cả hai chế độ huấn luyện riêng và chung. Bước đánh giá tiếp theo là test. [Tổng quan bài toán](docs/task_overview.md) · [Đề bài chính thức](https://github.com/DimABSA/DimABSA2026#track-a-dimabsa)

## Đọc dự án theo tiến trình nghiên cứu

| Muốn biết | Mở tài liệu |
|---|---|
| Vì sao từ FLAN‑T5 và hồi quy VA giữa kỳ, nhóm quay lại cải thiện bộ trích xuất, chọn BM25, thử cú pháp rồi quay lại VA? | [Lịch sử nghiên cứu, bảng ablation và các nhánh đã thử](docs/research_history.md) |
| B và I khác nhau ở đâu, huấn luyện riêng/chung ra sao, bốn cấu hình nào sẽ chấm trên test? | [Phương pháp và giao thức đã chốt](docs/final_protocol.md) |
| Huấn luyện chung có làm giảm điểm của một miền? Đầu VA còn đóng góp bao nhiêu? | [Kết quả dev đã kiểm tra](reports/final/joint_training_dev.md) |
| Phương pháp nào của các đội đã được tham khảo, ý tưởng nào mới dừng ở đề xuất? | [Danh mục phương pháp và nguồn](docs/references/methods.md) |

## Kết quả chính trên dev

| cF1, thang 100 | B riêng | I riêng | B chung | I chung |
|---|---:|---:|---:|---:|
| Laptop, 200 câu | 31,05 | 31,85 | 33,26 | **33,97** |
| Restaurant, 200 câu | 67,17 | **69,06** | 67,47 | 68,67 |
| Gộp 400 câu (micro) | 51,44 | 52,86 | 52,51 | **53,50** |
| Trung bình hai miền (macro) | 49,11 | 50,46 | 50,37 | **51,32** |

Đầu VA cải thiện cF1 ở cả hai miền trong cả hai chế độ. Ở seed 42, chuyển từ I riêng sang I chung tăng 2,12 điểm trên Laptop và giảm 0,39 điểm trên Restaurant. [Sai số VA, số bộ khớp và khoảng tin cậy](reports/final/joint_training_dev.md)

## Chạy lại và tìm kết quả

| Notebook | Vai trò |
|---|---|
| [01 · Huấn luyện FLAN‑T5](notebooks/01_train_flan_t5.ipynb) | Tạo checkpoint plain hoặc cú pháp và dự đoán trước BM25. |
| [02 · Thử bộ sửa Category](notebooks/02_category_repair_dev.ipynb) | Tái lập thí nghiệm sửa nhãn sau BM25. |
| [03 · Hồi quy VA theo miền](notebooks/03_va_regression_dev.ipynb) | So B riêng, VA trung bình của train và I riêng. |
| [04 · Huấn luyện chung](notebooks/04_joint_training_dev.ipynb) | So B, I chung với các dự đoán riêng miền đã lưu trên cùng 400 câu. |
| [05 · Chấm test cuối kỳ](notebooks/05_final_test.ipynb) | Nạp ba checkpoint đã chốt, chấm B/I riêng và chung trên 2.000 câu test, xuất bảng so sánh với ban tổ chức và các đội. |

Cấu hình Kaggle, gói đầu vào và cách lưu kết quả của từng notebook nằm trong [hướng dẫn tái lập](docs/guides/kaggle.md). Lượt full chung đã lưu [gói kết quả và đầu VA](outputs/experiments/joint_training/runs/joint_full_plain_seed42/comparison/dev_results.zip) cùng [checkpoint sinh bộ](outputs/experiments/joint_training/runs/joint_full_plain_seed42/baseline/).

## Bản đồ thư mục

| Vị trí | Nội dung |
|---|---|
| [data/raw/](data/raw/) · [data/manifests/](data/manifests/) | Dữ liệu train, dev và test giữ tên do BTC phát hành, kèm nguồn và SHA-256. |
| [docs/](docs/) | Giao thức hiện tại, lịch sử nghiên cứu, hướng dẫn trong `guides/`, nguồn trong `references/` và kế hoạch cũ trong `archive/`. |
| [notebooks/](notebooks/) · [notebooks/archive/](notebooks/archive/) | Notebook 01–04 cho các lượt phát triển, notebook 05 cho lượt test cuối. Notebook giữa kỳ ở `archive/midterm/`, preset cú pháp Restaurant ở `archive/syntax/`. |
| [scripts/](scripts/) | Kiểm tra dữ liệu, hậu xử lý BM25, chuẩn bị đầu vào và chấm kết quả. |
| [outputs/dimabsa/runs/](outputs/dimabsa/runs/) · [outputs/midterm/](outputs/midterm/) | Checkpoint sinh bộ, dự đoán gốc và bản xuất giữa kỳ. Các file cũ mang tên `B_<domain>_dev.jsonl` tại đây là đầu ra **trước BM25**. |
| [outputs/experiments/](outputs/experiments/) · [outputs/kaggle/](outputs/kaggle/) | Kết quả theo phương pháp. `attribute_refinement/` chứa đầu ra BM25, `category_repair/` và `plain_syntax_ensemble/` chứa thử nghiệm sửa hoặc bổ sung bộ, `va_regression/` chứa kết quả riêng miền, `joint_training/` chứa kết quả chung. Gói đầu vào Kaggle nằm ở `outputs/kaggle/`. |
| [reports/](reports/) | `data_audit/` cho kiểm tra dữ liệu, `midterm/` cho giữa kỳ, [experiments/](reports/experiments/) cho chuỗi ablation và [final/](reports/final/) cho so sánh B/I cuối kỳ. |
| [slides/](slides/) | Bản trình bày đã dùng nằm ở `midterm/`, mẫu trình bày nằm ở `templates/`. |

Tên thư mục và file do nhóm quản lý dùng tiếng Anh, dạng `snake_case`. Tên dữ liệu chính thức và tên file do Kaggle, Transformers hoặc scorer sinh được giữ để tái lập. Các thư mục `.venv/`, `.cache/` và `.build/` dành cho môi trường chạy, cache và kiểm tra cục bộ.
