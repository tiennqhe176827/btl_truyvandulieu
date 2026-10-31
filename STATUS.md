# Trạng thái bàn giao pilot

Cập nhật 2026-10-27T16:18:06.749723+07:00. Dấu hoàn thành chỉ áp dụng quy mô pilot, không áp dụng full experiment.

- [x] Dữ liệu xử lý, corpus và relevance labels
- [x] BM25 baseline trên validation/test
- [x] Pretrained MiniLM baseline
- [x] Fine-tuning Random thật
- [x] Fine-tuning Hard thật
- [x] So sánh E1–E6 cùng corpus
- [x] Hybrid và Cross-Encoder re-ranking
- [x] Phân tích ít nhất 20 lỗi và biểu đồ thật
- [x] Demo được kiểm thử giao diện và API
- [x] README và hướng dẫn tái lập
- [x] Báo cáo DOCX và PDF
- [x] PowerPoint và PDF
- [x] Kịch bản và 10 câu hỏi phản biện
- [x] Mở file, render, kiểm tra và xác minh cuối

## Chưa hoàn thành ở quy mô đầy đủ

- Chưa huấn luyện trên 10.000–20.000 triplets hợp lệ; pilot có 650/arm.
- Chưa chạy nhiều training seeds hoặc kiểm toán nhãn/negative thủ công toàn bộ.
- Chưa fine-tune Cross-Encoder; E6 dùng checkpoint pretrained.
- Đường scale-up Google shards đã lập trình nhưng chưa chạy full; không ghép metric của corpus khác với pilot.
- Nhãn là partial long-answer chunk evidence; test nội bộ từ development, không phải official hidden NQ test.

## Bằng chứng định lượng

| ID | Recall@10 | MRR@100 | Latency ms |
|---|---:|---:|---:|
| E1 | 0.4888 | 0.3371 | 127.51 |
| E2 | 0.6930 | 0.5017 | 31.77 |
| E3 | 0.7102 | 0.5204 | 31.90 |
| E4 | 0.6914 | 0.5521 | 33.81 |
| E5 | 0.6408 | 0.5133 | 291.87 |
| E6 | 0.7083 | 0.6037 | 427.04 |

Đối chiếu README, reports/error_analysis.md, results/verification.json và results/milestones. Không suy ra phương pháp nào tốt hơn nếu chưa có bằng chứng tương ứng.