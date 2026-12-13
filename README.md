# IT5411 · Truy xuất đoạn văn trên Natural Questions

**Bắt đầu từ [báo cáo PDF](reports/IT5411_NaturalQuestions_20epoch.pdf)**. Có thể sửa [bản Word](reports/IT5411_NaturalQuestions_20epoch.docx), mở [bảng kết quả tương tác](reports/ket_qua_v2.html) hoặc xem [gợi ý trả lời phản biện](STATUS.md). Bộ slide 25 trang được lưu riêng trên ChatGPT. Xem [phân công đề xuất](WORK_PLAN.md) và [nguồn dữ liệu](DATA_LICENSE.md).

## Chạy demo

Mở PowerShell tại thư mục project. Máy này đã có Python 3.12, môi trường CUDA, hai chỉ mục FAISS và các mô hình cần thiết. Trên máy mới có Python 3.12, chạy .\scripts\bootstrap.ps1 trước.

~~~powershell
$env:PYTHONUTF8 = '1'
$env:GRADIO_ANALYTICS_ENABLED = 'False'
$env:HF_HUB_OFFLINE = '1'
.\.venv_ml\Scripts\python.exe -m src.demo.app --port 7860
~~~

Mở [Gradio](http://127.0.0.1:7860). Nhập câu hỏi tiếng Anh hoặc chọn ví dụ sẵn có. Bật đối chiếu để xem thứ hạng của cùng một câu hỏi.

| Chọn | Đối chiếu | Ý nghĩa |
|---|---|---|
| E7 | E2 | Tinh chỉnh MiniLM giúp tăng từ 60 lên 88 câu đúng ở hạng 1 trên 180 câu kiểm thử |
| E11 | E10 | Tinh chỉnh Cross-Encoder trên cùng 40 ứng viên của E7 giúp tăng từ 84 lên 94 câu |
| E13 | E11 | Thêm điểm vị trí và độ dài đưa hệ thống từ 94 lên 100 câu đúng |

## Đọc mã nguồn theo luồng xử lý

1. [Chuẩn bị dữ liệu](src/data/prepare.py) tách theo bài Wikipedia, cắt 93.984 đoạn và gán nhãn. Dữ liệu gốc ở data/raw, đầu vào đã xử lý ở data/processed.
2. [Đối chứng](src/evaluation/baselines.py) tạo thứ hạng BM25 và MiniLM gốc. [Khai thác mẫu âm](src/data/mine_v2.py) dùng vector của FAISS trên phần huấn luyện.
3. [Bi-Encoder](src/training/contrastive.py) và [Cross-Encoder](src/training/rerank.py) học trên 650 câu. [Lịch học](src/training/stages.py) chia 20 epoch thành ba giai đoạn theo [v2.yaml](configs/v2.yaml), [extend.yaml](configs/extend.yaml) và [finish.yaml](configs/finish.yaml). [Chọn trọng số](src/training/select.py) theo MRR@100 trên 165 câu validation.
4. [Truy xuất](src/retrieval/pipeline.py) dùng MiniLM lấy 100 đoạn, Cross-Encoder xếp lại 40 đoạn đầu. [Điểm cấu trúc](src/training/structure.py) bổ sung tín hiệu vị trí và độ dài.
5. [Đánh giá](src/evaluation/v2.py) chốt cấu hình trên validation. [Kiểm tra](src/evaluation/audit_v2.py) tính lại chỉ số và khoảng tin cậy. [Demo](src/demo/app.py) dùng cùng cấu hình.

## Tìm kết quả

- Trọng số được chọn nằm trong checkpoints/v2/dense/best và checkpoints/v2/cross/best. Lịch sử [MiniLM](checkpoints/v2/dense/epochs.json) và [Cross-Encoder](checkpoints/v2/cross/epochs.json) ghi đủ 20 epoch, lần lượt chọn epoch 11 và 7.
- [Validation](results/v2/validation/comparison.csv) và [kiểm thử](results/v2/test/comparison.csv) tổng hợp 11 cấu hình. Giữ mã E1, E2 và E7–E15 để đối chiếu với báo cáo. Hai đối chứng E1 và E2 nằm trong results/validation và results/test. Các kết quả còn lại ở results/v2.
- [Kiểm tra dữ liệu](results/v2/audit.json), [so sánh từng cặp](results/v2/paired.json), [ví dụ](results/v2/examples.json) và [cấu hình](results/v2/selection.json) là căn cứ cho phần trình bày. Tập kiểm thử nội bộ đã được sử dụng nhiều lần. Kết quả mới phản ánh một seed và một mẫu con.

## Kiểm tra và chạy lại

~~~powershell
.\.venv_ml\Scripts\python.exe -m pytest -q
.\.venv_ml\Scripts\python.exe -m src.evaluation.audit_v2
.\.venv_ml\Scripts\python.exe -m src.demo.verify_v2
~~~

Các lệnh dưới đây phục vụ từng mục đích riêng. Chạy đánh giá hoặc huấn luyện lại sẽ ghi đè kết quả tương ứng. Huấn luyện cần GPU CUDA và tạo lại các checkpoint trung gian.

~~~powershell
# Chấm lại từ trọng số hiện có
.\scripts\run_v2.ps1 -EvaluateOnly

# Huấn luyện 20 epoch mỗi mô hình rồi đánh giá
.\scripts\run_v2.ps1

# Đóng gói dự án khi cần nộp, bỏ qua môi trường và chỉ mục có thể tạo lại
.\.venv_ml\Scripts\python.exe scripts/build_release.py
~~~

Khi cần tạo lại dữ liệu đã xử lý, chạy lần lượt các mô-đun src.data.prepare và src.evaluation.baselines trước khi huấn luyện. Máy này đã có hai tệp JSONL gốc và hai mô hình gốc. Các lệnh src.data.acquire và scripts/download_models.py chỉ cần khi thiếu dữ liệu nguồn hoặc mô hình. Lần đầu xây lại chỉ mục có thể mất thời gian.

HTML và STATUS.md được tạo bởi src.evaluation.report_v2 và src.evaluation.status_v2. Báo cáo Word là bản cho buổi thuyết trình, được dựng bằng scripts/build_it5411_v2.py với python-docx. Có thể xuất PDF từ Word bằng scripts/word_to_pdf.ps1. Khi đổi dữ liệu hoặc trọng số, hãy kiểm tra lại phần diễn giải và ví dụ trong báo cáo trước khi phát hành.
