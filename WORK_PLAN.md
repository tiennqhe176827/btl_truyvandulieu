# Phân công giả lập và kế hoạch sáu tuần

Đây là phân công đề xuất cho Tiến, Long, Đăng, Kì Anh và Toàn. Không xác nhận các thành viên đã tự thực hiện các kết quả pilot do AI hỗ trợ tạo trong phiên làm việc này. Nhóm phải kiểm chứng, chỉnh sửa và tuân thủ quy định sử dụng AI của học phần trước khi nộp.

| Thành viên | Công việc và module | Đầu ra kiểm chứng được | Thí nghiệm | Phụ thuộc |
|---|---|---|---|---|
| Tiến | `src/data/acquire.py`, `prepare.py` | Snapshot, manifest, corpus, qrels, thống kê, kiểm tra offset và leakage | Dữ liệu dùng chung E1–E6 | Thống nhất giao thức với Toàn |
| Long | `src/retrieval/bm25.py`, `dense.py` | BM25, embeddings, FAISS, cache có fingerprint, đo thời gian | E1, E2 | Corpus ổn định của Tiến |
| Đăng | `src/training/train.py`, `configs/` | Random run, checkpoint, loss, validation, GPU memory, tái lập seed | E3; đối chiếu công bằng E4 | Triplets và hạ tầng encoder |
| Kì Anh | `src/data/negatives.py`, CrossReranker | BM25 hard negatives, bộ lọc false negative, Hard run, reranker | E4, E6 | BM25 của Long; training của Đăng |
| Toàn | `hybrid.py`, `src/evaluation/`, `src/demo/` | RRF, E1–E6 CSV/JSONL, phân tích lỗi, Gradio, tài liệu | E5; tổng hợp E1–E6 | Checkpoint, corpus và qrels đã khóa |

| Tuần | Tiến | Long | Đăng | Kì Anh | Toàn | Mốc nghiệm thu |
|---|---|---|---|---|---|---|
| 1 | Khảo sát schema và offset | Benchmark nhỏ BM25/FAISS | Kiểm tra CUDA 4 GB | Định nghĩa bộ lọc âm giả | Khóa metric, chia tài liệu | Pilot có corpus và qrels |
| 2 | Mở rộng dữ liệu có giới hạn | Lưu E1/E2 trước khi học | Kiểm thử loop và checkpoint | Xây Random/Hard paired | Đánh giá baseline, hash corpus | Mốc 1 dữ liệu và baseline |
| 3 | Rà soát passage và phân bố | Tối ưu cache, Unicode path | Chạy E3, theo dõi memory | Chạy E4 cùng cấu hình | Tổng hợp validation, chưa chỉnh theo test | Mốc 2 hai run thực |
| 4 | Kiểm tra mẫu và negative | Tích hợp retrieval engine | Phân tích loss và overfitting | Chạy E6, kiểm tra ứng viên | E5, bảng test, 20 lỗi, demo | Mốc 3 E1–E6 cùng corpus |
| 5 | Thẩm định thủ công dữ liệu | Tái chạy từ README | Nhiều seed nếu đủ tài nguyên | Ablation mining nếu đủ thời gian | Hoàn thiện báo cáo và slide | Mốc 4 bàn giao kiểm thử |
| 6 | Kiểm toán nguồn dữ liệu | Chuẩn bị máy demo | Kiểm tra checkpoint cuối | Chuẩn bị câu hỏi phản biện | Diễn tập 12–15 phút, đóng gói | Bảo vệ và sửa theo nhận xét |

Nếu chỉ có bốn tuần, gộp tuần 5–6 vào tuần 4 và giữ nguyên ưu tiên fine-tuning bắt buộc. Cross-Encoder chỉ dùng pretrained; fine-tuning Cross-Encoder, nhiều seed và mining dense lặp là mở rộng, chưa được chạy trong pilot.

Mọi lần mở rộng corpus phải sinh lại toàn bộ chỉ số E1–E6. Không ghép bảng pilot với bảng full như thể cùng một benchmark. Kết quả test được đọc để phân tích sau khi cấu hình đã khóa; không dùng test để chọn epoch, learning rate, RRF k hoặc rerank depth.
