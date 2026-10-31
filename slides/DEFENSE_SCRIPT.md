# Kịch bản bảo vệ khoảng 14 phút



Phân công dưới đây là giả lập. AI hỗ trợ triển khai và bản thảo; sinh viên cần tự hiểu, tái chạy và diễn tập. Speaker notes trong PowerPoint chứa cùng nội dung. Các đoạn là lời dẫn gợi ý, không bắt buộc đọc nguyên văn.



| Thành viên | Nội dung | Thời lượng dự kiến |

|---|---|---|

| Tiến | Mở đầu, mục tiêu, NQ, xử lý dữ liệu, hướng phát triển | Khoảng 4 phút |

| Long | Bài toán, kiến trúc, BM25 và Dense | Khoảng 2 phút 40 giây |

| Đăng | Fine-tuning, cấu hình, kết luận và giới hạn | Khoảng 2 phút 55 giây |

| Kì Anh | Hard mining, Hybrid và re-ranking | Khoảng 1 phút 40 giây |

| Toàn | Kết quả, phân tích lỗi và demo | Khoảng 2 phút 45 giây |



## Slide 1

Tiến · 0:00–0:40. Giới thiệu đề tài IT5411 tại Đại học Bách khoa Hà Nội. Nêu rõ đây là pilot đã chạy trên dữ liệu thật với GPU 4 GB. Báo cáo gồm xử lý NQ, hai bộ triplets, hai run fine-tuning, đối chứng E1 đến E6 và demo. Các tên Tiến, Long, Đăng, Kì Anh và Toàn là phân công giả lập, không phải xác nhận tác giả đã tự thực hiện mọi phần. AI hỗ trợ triển khai và tài liệu, sinh viên cần tự kiểm chứng trước khi nộp.



## Slide 2

Long · 0:40–1:30. Bắt đầu từ một câu hỏi tiếng Anh. Hệ thống cần xếp hạng các passages trong một corpus cố định và đưa người dùng đến bằng chứng trên Wikipedia. Đây là bài toán retrieval chứ chưa sinh câu trả lời cuối cùng. BM25 có ưu thế khớp từ; dense retrieval có thể biểu diễn quan hệ ngữ nghĩa. Điểm cần kiểm chứng là liệu fine-tuning với negative khó có mang lại lợi ích trên dữ liệu chưa dùng để học hay không. Không suy luận rằng phương pháp phức tạp luôn tốt hơn. Nguồn: https://aclanthology.org/2020.emnlp-main.550/



## Slide 3

Tiến · 1:30–2:20. Mục tiêu thứ nhất là tự xử lý dữ liệu với vị trí đáp án còn kiểm toán được. Mục tiêu thứ hai là thực sự cập nhật trọng số MiniLM trong hai run có đối chứng. Hai nhánh dùng cùng 650 câu hỏi và positive passage; chỉ thay cách lấy negative. Mục tiêu cuối là đánh giá sáu phương pháp trên cùng 93984 passages và 180 câu hỏi test. Đây là đóng góp triển khai và thực nghiệm cho học phần, chưa phải đề xuất một kiến trúc mới. Việc mở rộng 10.000–20.000 mẫu hợp lệ vẫn là phần chưa chạy.



## Slide 4

Tiến · 2:20–3:10. Natural Questions gồm câu hỏi thực và một trang Wikipedia có gán long answer, short answer hoặc nhãn không có đáp án. Mirror được chỉ định lưu train trong gzip của Arrow, còn validation là Arrow không nén. Pipeline đọc có giới hạn qua HTTP Range, giữ bản snapshot JSONL và SHA-256. Pilot lấy prefix 1.500 train và 500 development, nên không phải mẫu ngẫu nhiên đại diện toàn bộ NQ. Tập test trong dự án được tách từ development theo tài liệu, không phải official hidden test của NQ. Nguồn: https://research.google/pubs/natural-questions-a-benchmark-for-question-answering-research/ và https://huggingface.co/datasets/rongzhangibm/NaturalQuestionsV2



## Slide 5

Tiến · 3:10–4:10. Đầu tiên lấy top-level candidates mà không dùng nhãn. Sau đó tách theo token nội dung tối đa 160, chồng 32 và giữ khoảng token cùng byte gốc. Chỉ gán positive khi toàn bộ chunk nằm trong một long-answer span được gán nhãn. Như vậy các chunk là bằng chứng long answer một phần; chúng không chắc chứa short answer. Tách tài liệu theo URL đã chuẩn hóa, đồng thời cách ly văn bản trùng giữa các split. Negative chỉ lấy từ train và từ tài liệu khác, lọc exact answer phrase và đoạn quá giống positive. Các heuristic giảm nhưng không loại hết âm giả.



## Slide 6

Long · 4:10–5:10. Sơ đồ có hai luồng. Offline: snapshot NQ đi qua bộ xử lý, sinh corpus và các triplets; hai nhánh fine-tuning tạo checkpoint, rồi mã hóa corpus để xây FAISS. Online: câu hỏi được gửi đồng thời theo ý nghĩa thuật toán đến BM25 và encoder đã học; hai bảng xếp hạng được hợp nhất bằng RRF. Cross-Encoder chỉ chấm lại 30 ứng viên đầu, sau đó giao diện hiển thị top-k cùng nguồn Wikipedia. Mã thực tế thực hiện các bước tuần tự để đo latency có đồng bộ GPU, không tuyên bố chạy song song. FAISS IndexFlatIP chạy CPU; GPU dùng cho encoder và reranker.



## Slide 7

Long · 5:10–6:00. BM25 dùng k1 bằng 1,5 và b bằng 0,75, loại một danh sách stopword cố định. Dense baseline dùng all-MiniLM-L6-v2 nguyên bản, mean pooling có attention mask và chuẩn hóa L2 thành vector 384 chiều. Title được nối vào passage trong cả hai hệ thống. FAISS IndexFlatIP trả về inner product, tương đương cosine khi vector đã chuẩn hóa. Cả hai dùng corpus 93984 passages, cùng qrels và cùng cutoff 100. Trên test, MRR@100 của BM25 là 0.3371, của pretrained là 0.5017. Không lấy các số của model card thay cho thực nghiệm. Nguồn mô hình: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2



## Slide 8

Đăng · 6:00–7:00. Mỗi mẫu có query, positive và một explicit negative. Loss là cross-entropy hai ứng viên với cosine chia nhiệt độ 0,05. Nhánh A lấy random negative và nhánh B lấy BM25 hard negative; các query và positive được giữ nguyên. Cấu hình dùng microbatch 4, accumulation 8, tương đương tối đa 32 triplets mỗi optimizer update; sequence length 192, FP16 và gradient checkpointing. Accumulation không tạo thêm in-batch negatives, vì loss ở đây chỉ so sánh hai passage của cùng mẫu. Trọng số được cập nhật thật, log ghi loss và memory; checkpoint tốt nhất chọn bằng validation MRR@100. Test không tham gia lựa chọn checkpoint.



## Slide 9

Kì Anh · 7:00–7:50. BM25 được xây trên corpus train rồi trả về top 200. Chọn ứng viên có điểm dương và thứ hạng cao nhất sau bộ lọc. Bộ lọc loại cùng tài liệu, positive đã biết, exact normalized text, đoạn chứa short answer phrase và Jaccard với positive lớn hơn 0,5. Không dùng nhãn test để lọc negative. Nếu không tìm được hard negative an toàn, loại cặp khỏi cả hai nhánh để giữ đối chứng công bằng. Pilot tạo đủ 650 cặp ở mỗi nhánh. Phương pháp là BM25 mining tĩnh; ANCE chỉ là tài liệu nền và không được nhận là đã triển khai. Nguồn: https://openreview.net/pdf?id=zeFrfgyZln



## Slide 10

Kì Anh · 7:50–8:40. RRF hợp nhất hai danh sách top 100 bằng tổng 1 chia cho 60 cộng thứ hạng. Cách này tránh cộng trực tiếp BM25 score với cosine, vì hai thang điểm khác nhau. E5 dùng nhánh Hard đã fine-tune, một lựa chọn định trước chứ không chọn nhánh theo test. E6 chấm lại 30 kết quả đầu bằng cross-encoder/ms-marco-MiniLM-L6-v2 pretrained. Phần đuôi giữ nguyên thứ tự, vì thế số liệu MRR@100 vẫn có nghĩa với ranking đủ 100. Cross-Encoder không được fine-tune trong dự án và không thể bổ sung passage chưa nằm trong tập ứng viên. Nguồn RRF: https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf ; Cross-Encoder: https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2



## Slide 11

Đăng · 8:40–9:35. Môi trường thực tế là Intel i7-12700H, RAM xấp xỉ 16 GB và RTX 3050 Laptop 4 GB. Tất cả sáu phương pháp được đánh giá trên 180 truy vấn test nội bộ và 93984 passages. Có 165 query validation để chọn checkpoint. Seed là 5411. Recall đo tỷ lệ positive đã biết được truy xuất; Hit đo có ít nhất một positive. MRR và MAP cắt ở 100, nDCG cắt ở 10. Latency là trung bình truy vấn đơn đã warmup và có đồng bộ CUDA; không gồm tải model hay mã hóa corpus. Đây là phép đo trên một máy, không phải SLA hay benchmark latency lặp nhiều vòng.



## Slide 12

Toàn · 9:35–10:45. Đọc biểu đồ như kết quả trên corpus và qrels của pilot. E1 là BM25, E2 pretrained, E3 Random, E4 Hard, E5 Hybrid và E6 re-ranking. Giá trị MRR@100 lần lượt là 0.3371, 0.5017, 0.5204, 0.5521, 0.5133, 0.6037. Không đánh đồng Recall với Hit, vì một query có thể có nhiều chunk positive. Các kết quả chỉ phản ánh nhãn long answer đã biết; một passage chưa được gán nhãn vẫn có thể trả lời đúng. Bảng CSV, ranking từng câu hỏi và khoảng tin cậy bootstrap theo tài liệu được lưu để kiểm tra. Không kết luận generalization trên toàn NQ từ pilot một seed.



## Slide 13

Toàn · 10:45–12:00. Tệp error_cases.jsonl và error_analysis.md lưu 20 trường hợp có query ID, thứ hạng E1–E6, positive mẫu và các đoạn top 1. Các nhóm gồm BM25 tốt hơn Dense, chiều ngược lại, fine-tuning giúp hoặc hại, và reranker đổi thứ tự. Có 64 query có hạng positive đầu tiên tốt hơn sau Hard fine-tuning và 50 query xấu đi so với pretrained. Đây là quan sát theo qrels, các nguyên nhân như từ khóa, cắt văn bản hay âm giả chỉ là giả thuyết cần đọc đoạn để xác nhận. Mở demo ở localhost:7860, nhập một query từ tệp test, chọn E4, bật so sánh E2 và xem nguồn Wikipedia cùng latency. Demo không sinh câu trả lời và không gọi dịch vụ suy luận trả phí.



## Slide 14

Đăng · 12:00–13:00. Đã hoàn thành một pipeline có dữ liệu thật, cập nhật trọng số thật và kết quả có thể đối chiếu đến từng query. Hai nhánh dùng cùng dữ liệu và cùng giao thức giúp so sánh cách lấy negative. Bộ dữ liệu nhỏ và lấy prefix tạo thiên lệch, nhãn không đầy đủ tạo sai số đánh giá, còn short-answer filtering không chứng minh mọi negative đều sai. Chỉ chạy một seed và ba epoch; khoảng bootstrap đo bất định theo query hoặc tài liệu, không thay thế biến thiên giữa các seed huấn luyện. Hai run có memory allocator peak 621 và 622 MiB. Phạm vi 10.000–20.000 mẫu và fine-tune Cross-Encoder chưa được chạy, nên không trình bày như kết quả hoàn thành.



## Slide 15

Tiến · 13:00–14:00. Hướng phát triển đầu tiên là mở rộng dữ liệu theo shard và thiết kế lấy mẫu đại diện hơn. Tiếp đó chạy nhiều seed với cùng corpus, đánh giá bootstrap theo tài liệu và rà soát thủ công negative cùng các kết quả chưa có nhãn. Có thể nghiên cứu mining lặp với dense retriever sau khi baseline tĩnh ổn định; fine-tune Cross-Encoder là phần mở rộng. Phân công giả lập: Tiến phụ trách dữ liệu, Long hạ tầng retrieval, Đăng huấn luyện, Kì Anh mining và reranking, Toàn hybrid, đánh giá và demo. Kế hoạch sáu tuần cùng đầu ra phụ thuộc đã ghi trong WORK_PLAN.md. Kết thúc bằng việc mời giảng viên kiểm tra bất kỳ query ID hoặc checkpoint nào trong bộ bàn giao.



## Chuẩn bị và thao tác demo



Trước buổi bảo vệ: chạy `python -m src.demo.app --port 7860`, mở localhost:7860 và warmup E2/E4/E6. Mở sẵn comparison.csv, error_analysis.md và một checkpoint selection.json. Không thay cấu hình theo câu hỏi test trong lúc demo.



Trong phần 10:45–12:00: lấy một query ID từ error_cases.jsonl; nhập đúng câu hỏi, chọn E4 và bật so sánh E2. Đọc title, một câu trong passage, URL và thứ hạng. Chuyển E6 nếu còn thời gian và giải thích chi phí re-ranking. Nếu máy demo lỗi, dùng ranking JSONL cùng ID làm bằng chứng đã lưu, ghi rõ đang xem kết quả lưu thay vì giả làm live demo.



## Mười câu hỏi phản biện và trả lời gợi ý



### 1 Đề tài có đóng góp gì khi vẫn dùng MiniLM và BM25 có sẵn?

Đóng góp là pipeline NQ giữ offset, thiết kế corpus/qrels và chống leakage, tạo hai bộ triplets có đối chứng, thực sự cập nhật backbone, và đánh giá E1–E6 có log và error cases. Nhóm không nhận đã tạo kiến trúc mới. Hãy mở mã prepare, negatives, train và một query ID để chỉ rõ phần tự triển khai có AI hỗ trợ.



### 2 Làm sao chứng minh mô hình đã fine-tune và phù hợp GPU 4 GB?

Có checkpoint best/last, training_loss, epochs, run_config, optimizer state và parameter delta L2 khác không so với pretrained. Cả hai arm dùng microbatch 4, max length 192, FP16, gradient checkpointing. Training_summary ghi allocated/reserved peak; đó là PyTorch allocator của run gồm validation, không phải tổng VRAM toàn tiến trình. Có thể nạp checkpoint và so hash trọng số gốc.



### 3 Vì sao so sánh Random và Hard được coi là công bằng?

Hai bộ giữ cùng 650 query và cùng positive, cùng initialization, seed, optimizer, loss, max length và ba epochs; thay explicit negative. Nếu không có negative an toàn thì loại khỏi cả hai bộ. Cùng tiêu chí validation MRR chọn best; epoch được chọn có thể khác và phải báo cáo. Chỉ có một training seed nên chưa đánh giá được toàn bộ biến thiên do huấn luyện.



### 4 Gradient accumulation 8 có tạo thêm in-batch negatives không?

Không. Loss chỉ có hai ứng viên positive/negative của từng query. Accumulation cộng gradient qua tám microbatch trước optimizer step, tối đa 32 triplets. Nó không mở rộng mẫu số softmax cho từng query và không tương đương batch 32 trong MultipleNegativesRankingLoss.



### 5 Làm sao tránh leakage giữa train và test?

Tách theo document key, loại train documents có trong development, cách ly exact normalized text hash xuất hiện ở nhiều split, loại query trùng; mining chỉ dùng train passages và train annotations. Validation chọn checkpoint, test chỉ đánh giá cuối. Corpus đánh giá có cả held-out text nhưng không gradient hoặc nhãn held-out. Audit không loại được mọi paraphrase hoặc khả năng mô hình pretrained từng gặp Wikipedia/NQ.



### 6 Recall@K và Hit@K khác nhau thế nào?

Nếu query có ba positive mà top 5 chứa hai thì Recall@5 = 2/3, còn Hit@5 = 1. Dự án báo cả hai, không gọi hit rate là recall khi nhiều chunks positive. MRR và MAP cắt ở 100; AP chia cho tổng positive đã biết, nDCG@10 dùng relevance nhị phân.



### 7 NQ là QA dataset, tại sao đánh giá passage retrieval như vậy?

Dự án chuyển long-answer spans thành nhãn cho chunks nằm hoàn toàn bên trong span. Đây là partial long-answer evidence qrels, không phải official QA exact match hay answer-string retrieval benchmark. Query không có positive được lưu riêng và loại khỏi metric. Internal test lấy từ development theo tài liệu, không phải hidden test NQ. Các passages đúng khác có thể chưa có nhãn, nên metric có thể đánh giá thấp một hệ thống.



### 8 Hard negative có thể là passage chứa đáp án đúng không?

Có. Bộ lọc loại known positive, cùng tài liệu, text trùng, exact short-answer phrase và Jaccard quá cao với positive. Đây chỉ là heuristic, có thể bỏ sót paraphrase hoặc đáp án chưa được ghi nhãn. Không dùng nhãn test để hoàn thiện bộ lọc train. Muốn chắc hơn cần thẩm định thủ công và ghi nhãn bổ sung thành một phiên bản dữ liệu riêng.



### 9 RRF và Cross-Encoder có bảo đảm cải thiện, FAISS có phải ANN không?

Không bảo đảm. RRF kết hợp thứ hạng chứ không cộng thang điểm khác nhau; Cross-Encoder chỉ đổi thứ tự top 30 nên không tìm lại positive nằm ngoài tập ứng viên. Cần xem cả chất lượng lẫn latency. FAISS ở đây là IndexFlatIP chính xác trên CPU, dùng cosine sau L2 normalization; không triển khai ANN hoặc GPU FAISS và không fine-tune Cross-Encoder.



### 10 Kết quả có đủ chứng minh Hard tốt hơn và tổng quát trên NQ không?

Chưa thể khẳng định tổng quát. Trên test pilot, MRR@100 pretrained = 0.5017, Random = 0.5204, Hard = 0.5521. Đọc delta và khoảng bootstrap theo tài liệu trong analysis_summary, đồng thời có query được cải thiện và query xấu đi. Pilot chỉ có 650 triplets/arm, prefix sampling và một seed. Cấu hình 10k–20k hợp lệ chưa chạy. Không biến mục tiêu cải thiện thành kết luận nếu bằng chứng không ủng hộ.

