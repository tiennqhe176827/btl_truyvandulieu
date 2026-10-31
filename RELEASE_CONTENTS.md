# Bộ đóng gói pilot

`BTL_IT5411_NaturalQuestions_Pilot.zip` được tạo sau khi kiểm tra bàn giao đạt. Gói gồm mã nguồn, cấu hình, raw snapshot pilot, corpus/qrels, triplets, các trọng số pretrained và **best checkpoint của cả hai nhánh**, log/metric/rankings, báo cáo, slide, kịch bản và hướng dẫn.

Không đóng gói `.venv`, `.venv_ml`, wheel CUDA, HTTP range cache, embeddings/FAISS trùng lặp, hoặc checkpoint last/resume. Các tệp này vẫn có trong thư mục làm việc cục bộ; gói zip có đủ dữ liệu và trọng số để xây lại index, huấn luyện lại và chạy demo. Vì không có index trong zip, lần đầu chạy mỗi dense model trên máy mới sẽ mã hóa corpus, có thể mất vài phút. Cần tạo môi trường Python theo README. `--resume` cần `resume.pt` của run cục bộ; gói zip không chứa optimizer state.

SHA-256, số tệp và kích thước archive ghi ở `results/release_manifest.json` bên ngoài archive để tránh tự tham chiếu hash. Slide IT5411 gốc của học phần nằm ngoài project và không được đóng gói lại.
