# Huấn luyện riêng và chung trên Laptop và Restaurant

Trên dev tiếng Anh của DimASQP, **I chung đạt 53,50 cF1 trên 400 câu**, cao hơn I riêng 0,64 điểm. Laptop đóng góp phần tăng chính. Trên Restaurant, I riêng có điểm cao nhất trong bốn cấu hình. [Gói kết quả Kaggle, gồm dự đoán, log chấm và `metrics.json`](../../outputs/experiments/joint_training/runs/joint_full_plain_seed42/comparison/dev_results.zip)

## Bốn cấu hình trên cùng 400 câu

**B** dùng FLAN‑T5-base sinh bộ rồi dùng BM25 để xét lại Attribute với các câu train cùng miền. **I** dùng đúng các bộ của B và học lại hai giá trị Valence, Arousal bằng một đầu hồi quy. Khi huấn luyện riêng, mỗi miền có một checkpoint và một đầu VA. Khi huấn luyện chung, hai miền dùng cùng một checkpoint và một đầu VA. FLAN‑T5 học trên 2.284 câu Laptop và 1.448 câu Restaurant sau bước lọc. [Notebook 04](../../notebooks/04_joint_training_dev.ipynb) · [Checkpoint chung và thông tin chọn checkpoint](../../outputs/experiments/joint_training/runs/joint_full_plain_seed42/baseline/)

| Dev | B riêng | B chung | ΔB chung − riêng | I riêng | I chung | ΔI chung − riêng |
|---|---:|---:|---:|---:|---:|---:|
| Laptop, 200 câu | 31,05 | 33,26 | +2,21 | 31,85 | **33,97** | +2,12 |
| Restaurant, 200 câu | 67,17 | 67,47 | +0,30 | **69,06** | 68,67 | −0,39 |
| Gộp 400 câu (micro) | 51,44 | 52,51 | +1,07 | 52,86 | **53,50** | +0,64 |
| Trung bình hai miền (macro) | 49,11 | 50,37 | +1,25 | 50,46 | **51,32** | +0,86 |

cF1 tính theo thang 100. Micro dùng scorer Subtask 3 trên toàn bộ 400 ID, gồm 725 bộ chuẩn. Macro cho hai miền trọng số bằng nhau. Các chênh lệch dùng điểm trước khi làm tròn.

## Tác động của từng thay đổi

| Chênh lệch cF1 và khoảng tin cậy 95% | Laptop | Restaurant | Gộp 400 câu |
|---|---:|---:|---:|
| B chung − B riêng | +2,21 [+0,35 đến +4,23] | +0,30 [−2,09 đến +2,64] | +1,07 [−0,46 đến +2,63] |
| I chung − I riêng | +2,12 [+0,20 đến +4,22] | −0,39 [−2,82 đến +1,94] | +0,64 [−0,92 đến +2,23] |
| I chung − B chung | +0,71 [+0,38 đến +1,06] | +1,20 [+0,69 đến +1,73] | +0,99 [+0,67 đến +1,33] |

- **Huấn luyện chung giúp tìm bộ trên Laptop.** Số bộ khớp đủ Aspect, Category và Opinion tăng từ 100 lên 108 trên 317 bộ chuẩn. Ở Restaurant, số bộ đúng tăng từ 282 lên 283 trên 408 bộ chuẩn, còn số bộ dự đoán tăng từ 345 lên 351. Vì vậy F1 cấu trúc của Restaurant giảm từ 74,90 xuống 74,57.
- **Đầu VA vẫn giúp cả hai miền khi huấn luyện chung.** Trên 108 bộ khớp của Laptop, sai số tuyệt đối trung bình (MAE) của Valence giảm từ 0,637 xuống 0,523 và của Arousal từ 0,756 xuống 0,562. Trên 283 bộ khớp của Restaurant, hai sai số lần lượt giảm từ 0,666 xuống 0,537 và từ 0,796 xuống 0,668.
- **Phạm vi kết luận.** Khoảng tin cậy dùng 10.000 lần lấy mẫu lại ghép cặp theo câu, với cùng checkpoint ở seed 42. Khoảng của I chung − I riêng ở Laptop nằm trên 0. Khoảng của Restaurant và của 400 câu gộp đều chứa 0, nên mức giảm nhẹ ở Restaurant và mức tăng micro vẫn có thể thay đổi theo mẫu đánh giá. Checkpoint sinh bộ được chọn theo điểm dev.
