# IT5411 · Bảo vệ kết quả huấn luyện 20 epoch

**E13 · E11 + vị trí và độ dài** được chọn bằng MRR@100 validation. Trên 180 câu test nội bộ, cấu hình này đạt MRR@100 0,6861, Recall@10 77,35%, có 100 câu tìm đúng đoạn ở vị trí đầu tiên.

[Mở báo cáo HTML](reports/ket_qua_v2.html) · [Xem số liệu đầy đủ](results/v2/test/comparison.csv) · [Lịch sử MiniLM](checkpoints/v2/dense/epochs.json) · [Lịch sử Cross-Encoder](checkpoints/v2/cross/epochs.json)

## Vì sao cần mẫu âm cùng bài?

Trên 165 câu validation, MiniLM gốc đưa đúng bài Wikipedia lên đầu 148 lần nhưng chỉ 66 lần có đoạn được gán nhãn ở hạng 1. Nhóm dùng cả đoạn dễ nhầm trong cùng bài và đoạn ở bài khác. MiniLM học phân biệt tối đa 36 ứng viên mỗi batch. Cross-Encoder học xếp 1 đoạn dương trên 3 đoạn âm.

## Chọn trọng số theo validation

| Mô hình | Epoch đã chạy | Epoch chọn | MRR val tốt nhất | MRR val ở epoch 20 |
|---|---:|---:|---:|---:|
| MiniLM | 20 | 11 | 0,5743 | 0,5578 |
| Cross-Encoder | 20 | 7 | 0,6515 | 0,6333 |

Mỗi mô hình chạy 20 epoch cộng dồn trong ba giai đoạn. Khi đổi giai đoạn, nhóm nạp lại trọng số tốt nhất, tạo lại AdamW và hạ learning rate. Chọn checkpoint theo MRR@100 validation. Số epoch tăng không bảo đảm điểm tăng. Mức chênh lệch còn chịu ảnh hưởng của lịch học và cách xoay đoạn âm.

## Phần nào đến từ fine-tuning?

Chỉ xét MiniLM, số câu có đoạn đúng ở hạng 1 tăng từ 60/180 lên 88/180.

### MiniLM truy xuất trực tiếp (E2 → E7)

- MRR@100 từ 0,5017 đến 0,6311. Chênh lệch +0,1294 (KTC 95% từ +0,0801 đến +0,1789, toàn bộ khoảng trên 0).
- Recall@10 từ 69,30% đến 73,94%. Chênh lệch tính theo điểm phần trăm +4,64 (KTC 95% từ +0,88 đến +8,38, toàn bộ khoảng trên 0).
- Đoạn dương đầu tiên tăng hạng ở 77 câu, giữ hạng ở 67 câu và giảm hạng ở 36 câu.

### Cross-Encoder trên top 40 của E2 (E8 → E9)

- MRR@100 từ 0,6148 đến 0,6629. Chênh lệch +0,0481 (KTC 95% từ +0,0076 đến +0,0880, toàn bộ khoảng trên 0).
- Recall@10 từ 72,73% đến 75,44%. Chênh lệch tính theo điểm phần trăm +2,71 (KTC 95% từ -0,10 đến +5,62, khoảng chứa 0).
- Đoạn dương đầu tiên tăng hạng ở 56 câu, giữ hạng ở 97 câu và giảm hạng ở 27 câu.

### Cross-Encoder trên top 40 của E7 (E10 → E11)

- MRR@100 từ 0,6214 đến 0,6639. Chênh lệch +0,0425 (KTC 95% từ +0,0001 đến +0,0840, toàn bộ khoảng trên 0).
- Recall@10 từ 74,30% đến 75,33%. Chênh lệch tính theo điểm phần trăm +1,04 (KTC 95% từ -2,27 đến +4,07, khoảng chứa 0).
- Đoạn dương đầu tiên tăng hạng ở 52 câu, giữ hạng ở 99 câu và giảm hạng ở 29 câu.

### Fine-tune cả hai tầng (E8 → E11)

- MRR@100 từ 0,6148 đến 0,6639. Chênh lệch +0,0491 (KTC 95% từ +0,0052 đến +0,0926, toàn bộ khoảng trên 0).
- Recall@10 từ 72,73% đến 75,33%. Chênh lệch tính theo điểm phần trăm +2,60 (KTC 95% từ -1,99 đến +6,95, khoảng chứa 0).
- Đoạn dương đầu tiên tăng hạng ở 56 câu, giữ hạng ở 90 câu và giảm hạng ở 34 câu.

### Hai tầng cùng dùng thêm vị trí và độ dài (E15 → E13)

- MRR@100 từ 0,6535 đến 0,6861. Chênh lệch +0,0326 (KTC 95% từ -0,0058 đến +0,0716, khoảng chứa 0).
- Recall@10 từ 74,59% đến 77,35%. Chênh lệch tính theo điểm phần trăm +2,76 (KTC 95% từ -0,31 đến +5,83, khoảng chứa 0).
- Đoạn dương đầu tiên tăng hạng ở 42 câu, giữ hạng ở 105 câu và giảm hạng ở 33 câu.

## Khi được hỏi về độ tin cậy

Mức thay đổi được đo theo từng câu, lấy mẫu lại theo bài Wikipedia 10.000 lần. Nếu khoảng tin cậy chứa 0, chỉ trình bày chênh lệch quan sát được. Các so sánh có tính thăm dò, chưa hiệu chỉnh cho nhiều phép thử. Chỉ chạy một seed huấn luyện. Tập kiểm thử nội bộ đã được sử dụng nhiều lần. Không dùng điểm test để chọn epoch. Cần một mẫu độc lập mới để xác nhận khả năng tổng quát hóa. Nhãn long answer có thể bỏ sót đoạn đúng.

## Trình diễn trên lớp

Chạy demo theo [README](README.md), chọn E7 để so với E2. Mở ví dụ đầu tiên và ví dụ thứ hai trong báo cáo để minh họa cả tăng và giảm hạng. Chuyển sang E11 để so với E10 trên cùng danh sách ứng viên. Không gán toàn bộ chênh lệch giữa E2 và hệ thống cuối cho fine-tune MiniLM.
