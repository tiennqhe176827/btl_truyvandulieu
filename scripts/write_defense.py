import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
notes=json.loads((ROOT/'.build/speaker_notes.json').read_text(encoding='utf-8'))
metrics=[json.loads((ROOT/f'results/test/E{i}_metrics.json').read_text(encoding='utf-8')) for i in range(1,7)]
analysis=json.loads((ROOT/'results/analysis_summary.json').read_text(encoding='utf-8'))
qa=[
('Đề tài có đóng góp gì khi vẫn dùng MiniLM và BM25 có sẵn?',
 'Đóng góp là pipeline NQ giữ offset, thiết kế corpus/qrels và chống leakage, tạo hai bộ triplets có đối chứng, thực sự cập nhật backbone, và đánh giá E1–E6 có log và error cases. Nhóm không nhận đã tạo kiến trúc mới. Hãy mở mã prepare, negatives, train và một query ID để chỉ rõ phần tự triển khai có AI hỗ trợ.'),
('Làm sao chứng minh mô hình đã fine-tune và phù hợp GPU 4 GB?',
 'Có checkpoint best/last, training_loss, epochs, run_config, optimizer state và parameter delta L2 khác không so với pretrained. Cả hai arm dùng microbatch 4, max length 192, FP16, gradient checkpointing. Training_summary ghi allocated/reserved peak; đó là PyTorch allocator của run gồm validation, không phải tổng VRAM toàn tiến trình. Có thể nạp checkpoint và so hash trọng số gốc.'),
('Vì sao so sánh Random và Hard được coi là công bằng?',
 'Hai bộ giữ cùng 650 query và cùng positive, cùng initialization, seed, optimizer, loss, max length và ba epochs; thay explicit negative. Nếu không có negative an toàn thì loại khỏi cả hai bộ. Cùng tiêu chí validation MRR chọn best; epoch được chọn có thể khác và phải báo cáo. Chỉ có một training seed nên chưa đánh giá được toàn bộ biến thiên do huấn luyện.'),
('Gradient accumulation 8 có tạo thêm in-batch negatives không?',
 'Không. Loss chỉ có hai ứng viên positive/negative của từng query. Accumulation cộng gradient qua tám microbatch trước optimizer step, tối đa 32 triplets. Nó không mở rộng mẫu số softmax cho từng query và không tương đương batch 32 trong MultipleNegativesRankingLoss.'),
('Làm sao tránh leakage giữa train và test?',
 'Tách theo document key, loại train documents có trong development, cách ly exact normalized text hash xuất hiện ở nhiều split, loại query trùng; mining chỉ dùng train passages và train annotations. Validation chọn checkpoint, test chỉ đánh giá cuối. Corpus đánh giá có cả held-out text nhưng không gradient hoặc nhãn held-out. Audit không loại được mọi paraphrase hoặc khả năng mô hình pretrained từng gặp Wikipedia/NQ.'),
('Recall@K và Hit@K khác nhau thế nào?',
 'Nếu query có ba positive mà top 5 chứa hai thì Recall@5 = 2/3, còn Hit@5 = 1. Dự án báo cả hai, không gọi hit rate là recall khi nhiều chunks positive. MRR và MAP cắt ở 100; AP chia cho tổng positive đã biết, nDCG@10 dùng relevance nhị phân.'),
('NQ là QA dataset, tại sao đánh giá passage retrieval như vậy?',
 'Dự án chuyển long-answer spans thành nhãn cho chunks nằm hoàn toàn bên trong span. Đây là partial long-answer evidence qrels, không phải official QA exact match hay answer-string retrieval benchmark. Query không có positive được lưu riêng và loại khỏi metric. Internal test lấy từ development theo tài liệu, không phải hidden test NQ. Các passages đúng khác có thể chưa có nhãn, nên metric có thể đánh giá thấp một hệ thống.'),
('Hard negative có thể là passage chứa đáp án đúng không?',
 'Có. Bộ lọc loại known positive, cùng tài liệu, text trùng, exact short-answer phrase và Jaccard quá cao với positive. Đây chỉ là heuristic, có thể bỏ sót paraphrase hoặc đáp án chưa được ghi nhãn. Không dùng nhãn test để hoàn thiện bộ lọc train. Muốn chắc hơn cần thẩm định thủ công và ghi nhãn bổ sung thành một phiên bản dữ liệu riêng.'),
('RRF và Cross-Encoder có bảo đảm cải thiện, FAISS có phải ANN không?',
 'Không bảo đảm. RRF kết hợp thứ hạng chứ không cộng thang điểm khác nhau; Cross-Encoder chỉ đổi thứ tự top 30 nên không tìm lại positive nằm ngoài tập ứng viên. Cần xem cả chất lượng lẫn latency. FAISS ở đây là IndexFlatIP chính xác trên CPU, dùng cosine sau L2 normalization; không triển khai ANN hoặc GPU FAISS và không fine-tune Cross-Encoder.'),
('Kết quả có đủ chứng minh Hard tốt hơn và tổng quát trên NQ không?',
 f'Chưa thể khẳng định tổng quát. Trên test pilot, MRR@100 pretrained = {metrics[1]["MRR@100"]:.4f}, Random = {metrics[2]["MRR@100"]:.4f}, Hard = {metrics[3]["MRR@100"]:.4f}. Đọc delta và khoảng bootstrap theo tài liệu trong analysis_summary, đồng thời có query được cải thiện và query xấu đi. Pilot chỉ có 650 triplets/arm, prefix sampling và một seed. Cấu hình 10k–20k hợp lệ chưa chạy. Không biến mục tiêu cải thiện thành kết luận nếu bằng chứng không ủng hộ.')
]
text=['# Kịch bản bảo vệ khoảng 14 phút','',
 'Phân công dưới đây là giả lập. AI hỗ trợ triển khai và bản thảo; sinh viên cần tự hiểu, tái chạy và diễn tập. Speaker notes trong PowerPoint chứa cùng nội dung. Các đoạn là lời dẫn gợi ý, không bắt buộc đọc nguyên văn.','',
 '| Thành viên | Nội dung | Thời lượng dự kiến |','|---|---|---|',
 '| Tiến | Mở đầu, mục tiêu, NQ, xử lý dữ liệu, hướng phát triển | Khoảng 4 phút |',
 '| Long | Bài toán, kiến trúc, BM25 và Dense | Khoảng 2 phút 40 giây |',
 '| Đăng | Fine-tuning, cấu hình, kết luận và giới hạn | Khoảng 2 phút 55 giây |',
 '| Kì Anh | Hard mining, Hybrid và re-ranking | Khoảng 1 phút 40 giây |',
 '| Toàn | Kết quả, phân tích lỗi và demo | Khoảng 2 phút 45 giây |','']
for i,n in enumerate(notes,1): text.extend([f'## Slide {i}',n,''])
text.extend(['## Chuẩn bị và thao tác demo','',
 'Trước buổi bảo vệ: chạy `python -m src.demo.app --port 7860`, mở localhost:7860 và warmup E2/E4/E6. Mở sẵn comparison.csv, error_analysis.md và một checkpoint selection.json. Không thay cấu hình theo câu hỏi test trong lúc demo.','',
 'Trong phần 10:45–12:00: lấy một query ID từ error_cases.jsonl; nhập đúng câu hỏi, chọn E4 và bật so sánh E2. Đọc title, một câu trong passage, URL và thứ hạng. Chuyển E6 nếu còn thời gian và giải thích chi phí re-ranking. Nếu máy demo lỗi, dùng ranking JSONL cùng ID làm bằng chứng đã lưu, ghi rõ đang xem kết quả lưu thay vì giả làm live demo.','',
 '## Mười câu hỏi phản biện và trả lời gợi ý',''])
for i,(q,a) in enumerate(qa,1): text.extend([f'### {i} {q}',a,''])
(ROOT/'slides').mkdir(exist_ok=True)
(ROOT/'slides/DEFENSE_SCRIPT.md').write_text('\n\n'.join(text),encoding='utf-8')
print('Wrote 15 speaker scripts and 10 questions')
