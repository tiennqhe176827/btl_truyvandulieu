ĐẠI HỌC BÁCH KHOA HÀ NỘI


TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG


BÁO CÁO BÀI TẬP LỚN
IT5411  TRUY VẤN DỮ LIỆU


Improving Passage Retrieval through Dense Retriever
Fine tuning and Hard Negative Mining on Natural Questions


Nhóm năm thành viên theo phân công giả lập
Tiến  Long  Đăng  Kì Anh  Toàn


Bản pilot đã thực nghiệm trên GPU 4 GB
Ngày 27 tháng 10 năm 2026


# Tóm tắt và phạm vi bàn giao


Báo cáo trình bày một hệ thống passage retrieval được xây dựng và chạy trên tập con Natural Questions. Từ 2.000 bản ghi thô, pipeline tạo 93,984 passages, 650 câu hỏi train, 165 validation và 180 test có relevance labels. Mỗi nhánh huấn luyện dùng 650 triplets, chung query và positive, khác cách lấy negative. Hai run thực sự cập nhật trọng số all-MiniLM-L6-v2 và lưu checkpoint, loss, cấu hình, seed cùng thống kê bộ nhớ GPU.


Sáu cấu hình E1–E6 bao gồm BM25, dense pretrained, dense fine-tuned Random, dense fine-tuned Hard, Hybrid RRF và Hybrid có Cross-Encoder. Mọi số liệu trong báo cáo được đọc từ tệp JSON/CSV của lần chạy thực tế, không sử dụng điểm benchmark ở model card làm kết quả của dự án. Các bảng chỉ mô tả pilot trên một corpus cố định; không thay thế kết quả NQ toàn bộ hoặc official hidden test.


Phạm vi đã thực hiện là pipeline pilot và thí nghiệm một seed. Mục tiêu 10.000–20.000 mẫu train hợp lệ, nhiều seed và fine-tuning Cross-Encoder chưa được chạy. Cấu hình và lệnh tiếp tục được cung cấp riêng. Ghi nhận AI: AI hỗ trợ mã nguồn, vận hành, kiểm thử và bản thảo tài liệu. Phân công năm sinh viên là đề xuất giả lập; không khẳng định các kết quả đã được từng sinh viên tự thực hiện. Nhóm cần tự tái lập, hiểu mã nguồn và khai báo theo quy định học phần trước khi nộp.


| Phần | Nội dung và bằng chứng |
| Chương 1 | Bài toán, mục tiêu và đóng góp triển khai |
| Chương 2 | BM25, Dense, Contrastive, RRF, Cross-Encoder và metric |
| Chương 3 | Schema NQ, xử lý offset, negative mining và training |
| Chương 4 | Kết quả thực, ablation, loss, memory và phân tích 20 trường hợp |
| Chương 5 | Kết luận, giới hạn, phân công và tái lập |
| Phụ lục | 20 case có query ID, tham khảo và tài liệu vận hành |


# Chương 1 Giới thiệu


## 1 1 Bài toán và động cơ


Information Retrieval nghiên cứu cách tìm và xếp hạng thông tin phù hợp với nhu cầu của người dùng. Trong passage retrieval, đơn vị trả về là một đoạn văn thay vì toàn bộ tài liệu. Đầu vào của hệ thống này là câu hỏi tiếng Anh, corpus là các đoạn trích từ những trang Wikipedia xuất hiện trong NQ, đầu ra là danh sách passage được xếp hạng cùng điểm, tiêu đề và URL nguồn. Hệ thống không sinh câu trả lời tự do và không đánh giá exact match của một mô hình hỏi đáp.


Một baseline sparse như BM25 khai thác sự trùng khớp từ và độ hiếm của thuật ngữ. Dense retriever dùng encoder để đưa câu hỏi và passage vào cùng không gian vector. Hai hướng có thể mắc lỗi khác nhau: khớp từ không bảo đảm quan hệ ngữ nghĩa, còn tương đồng ngữ nghĩa không bảo đảm giữ được thực thể hoặc chi tiết cần truy vấn. Vì vậy, việc so sánh thực nghiệm trên cùng corpus quan trọng hơn giả định trước rằng một kiến trúc luôn ưu việt.


Yêu cầu học phần được cụ thể hóa thành ba khối lượng công việc có thể kiểm chứng: tự xây dựng dữ liệu học từ các span có nhãn; cập nhật thật trọng số dense retriever; và đánh giá đối chứng từng cấu hình. Sử dụng checkpoint pretrained chỉ là bước baseline. Điểm bổ sung của bài tập là xây dựng quy trình minh bạch cho hard negative mining và so sánh nó với random negative sampling dưới cùng điều kiện huấn luyện. [1, 3, 4]


## 1 2 Câu hỏi nghiên cứu


Câu hỏi thứ nhất là pretrained MiniLM và BM25 khác nhau thế nào trên tập passages đã xây dựng. Câu hỏi thứ hai là khi giữ nguyên query, positive, số epoch và optimizer, thay random negative bằng BM25 hard negative sẽ làm thay đổi khả năng truy xuất ra sao. Câu hỏi thứ ba là fusion và re-ranking có cải thiện chất lượng xếp hạng đủ để bù chi phí truy vấn trong pilot hay không. Từ “cải thiện” trong tên đề tài là mục tiêu cần kiểm chứng, không phải một kết luận được định sẵn.


## 1 3 Phạm vi đóng góp


Dự án tái sử dụng kiến trúc nhỏ phù hợp GPU 4 GB thay vì đề xuất một encoder mới. Đóng góp của bài tập nằm ở pipeline dữ liệu, bộ lọc âm giả, hai nhánh fine-tuning có đối chứng, hệ đánh giá có truy vết và demo. Mẫu pilot là prefix có chủ đích để kiểm tra khả năng thực thi, nên tính đại diện bị giới hạn. Kết quả không được so sánh trực tiếp với các công bố dùng corpus Wikipedia hàng triệu passages và giao thức answer matching khác.


Bằng chứng bàn giao gồm snapshot và manifest cho khối dữ liệu; checkpoint và loss cho khối huấn luyện; ranking từng query và corpus hash cho khối đánh giá. Demo, unit tests và hướng dẫn tái lập là đầu ra để kiểm tra khả năng vận hành. Mỗi đóng góp đều có tệp đối chiếu thay vì chỉ được mô tả bằng lý thuyết.


# Chương 2 Cơ sở lý thuyết


## 2 1 Sparse Retrieval và BM25


BM25 chấm điểm bằng tổng đóng góp của các từ truy vấn xuất hiện trong passage. Term frequency có độ bão hòa: lặp một từ nhiều lần không làm điểm tăng tuyến tính vô hạn. Thành phần chiều dài điều chỉnh sự khác biệt giữa đoạn ngắn và đoạn dài. IDF ưu tiên các từ hiếm hơn trong corpus. Trong mã nguồn, BM25Okapi của rank-bm25 dùng k1 = 1,5, b = 0,75 và cơ chế floor cho IDF âm của biến thể thư viện; không khẳng định tương đương từng bit với Lucene. [2]


![Công thức 2 1 Hàm điểm BM25 theo biểu diễn tổng quát](bm25.png)


Trong đó f(t,d) là tần suất từ t trong d, |d| là độ dài token của passage và avgdl là chiều dài trung bình corpus. Bộ tách từ chuyển chữ thường, giữ chuỗi chữ số và loại một danh sách stopword cố định. Title được nối vào passage trước khi lập chỉ mục. Không stemming hoặc tuning danh sách stopword trên test. Khi bằng điểm, thứ tự corpus cố định quyết định tie-break để hỗ trợ tái lập.


BM25 vừa là đối chứng retrieval E1 vừa là công cụ mining. Hai index có vai trò khác nhau: index E1 dùng toàn bộ corpus phục vụ đánh giá; index mining chỉ dùng các passages thuộc train. Việc bỏ qua sự phân biệt này có thể đưa văn bản held-out vào bộ triplets dù không trực tiếp dùng qrels test. Thiết kế dự án tách rõ hai nhiệm vụ và kiểm tra ID của cả positive lẫn negative trước khi học.


## 2 2 Dense Retrieval và Bi Encoder


Bi-Encoder mã hóa riêng câu hỏi và passage để tái sử dụng embedding của corpus. Dự án dùng một encoder chia sẻ trọng số cho hai phía, khởi tạo từ sentence-transformers/all-MiniLM-L6-v2. Theo model card, đầu ra có 384 chiều; mô hình dùng mean pooling trên các token không phải padding rồi chuẩn hóa L2. Dùng AutoModel kết hợp đúng pooling là một cách thực thi được model card mô tả, không phải dùng trực tiếp vector CLS để thay thế sentence embedding. [4, 9]


![Công thức 2 2 Mean pooling có attention mask và cosine trên vector chuẩn hóa](pooling.png)


H_i là trạng thái token cuối, m_i là attention mask, h là vector trung bình và e là vector đơn vị. Inner product của hai vector đơn vị bằng cosine. FAISS IndexFlatIP chạy trên CPU và tìm kiếm chính xác theo inner product; dự án không sử dụng ANN hoặc tuyên bố tăng tốc GPU FAISS. Bộ mã hóa câu hỏi và re-ranker chạy CUDA khi có hỗ trợ. [12]


Passage được mã hóa dưới dạng title, token phân tách và nội dung. Mọi dense arm dùng max sequence length 192 để hạn chế bộ nhớ. Số token nội dung gốc và số subword của tokenizer không giống nhau: một passage 160 token gốc có thể bị cắt ở 192 subword, đặc biệt với thực thể hoặc chuỗi ký hiệu. Giới hạn này được xem là một nguồn lỗi cần khảo sát, không được hiểu là mô hình đã đọc toàn bộ mọi passage.


Kiểm toán tokenizer thực tế cho thấy 11,139/93,984 passages (11.85%) vượt 192 subword sau khi nối title và special tokens. Median chiều dài trước cắt là 116, p95 là 210. Các số này được tính trên cùng corpus bằng tokenizer đã ghim, không suy đoán từ độ dài từ gốc.


## 2 3 Contrastive Learning và negative sampling


Học tương phản làm tăng điểm query–positive so với query–negative. Với mỗi triplet, mã nguồn tạo hai logit từ cosine chia nhiệt độ rồi dùng cross-entropy với positive là lớp đúng. Đây là loss hai ứng viên tường minh, không dùng các passage của câu hỏi khác trong batch làm negative. Hai arm dùng cùng công thức, nhiệt độ 0,05 và cùng lịch huấn luyện. Loss nhỏ chỉ cho biết phân biệt tốt hai passage đã lấy mẫu, không bảo đảm xếp hạng tốt trên toàn corpus. [3, 5]


![Công thức 2 3 Contrastive loss hai ứng viên được triển khai](loss.png)


Random negatives thường giúp mô hình phân biệt tài liệu không liên quan rõ rệt nhưng có thể quá dễ đối với một encoder pretrained mạnh. Hard negatives do BM25 tìm được có sự tương đồng từ vựng với query, tạo áp lực học những chi tiết phân biệt. Tuy nhiên, negative càng giống query càng có nguy cơ thực sự chứa đáp án nhưng chưa có nhãn. Vì vậy một bộ lọc và phân tích false negatives là điều kiện cần cho thực nghiệm có ý nghĩa; không thể mặc định tất cả passage chưa có nhãn đều không liên quan.


Nghiên cứu ANCE khai thác negative khó từ index dense được cập nhật trong quá trình học. Dự án chỉ dùng BM25 mining tĩnh, nên tham khảo ANCE để giải thích động cơ chọn negative, không nhận là đã tái hiện đầy đủ ANCE hoặc online mining. Lựa chọn tĩnh đơn giản hơn cho kiểm thử và phù hợp phạm vi tài nguyên của bài tập. [6]


## 2 4 Gradient accumulation và bộ nhớ


Microbatch 4 cùng accumulation 8 cho tối đa 32 triplets trước một optimizer step. Gradient được cộng rồi cập nhật trọng số một lần; số explicit negative mỗi query vẫn bằng một. Điều này khác việc có 32 câu hỏi trong một softmax in-batch negatives. Cuối epoch, cửa sổ tích lũy chưa đủ 8 microbatch được chuẩn hóa theo số microbatch thực tế. Mixed precision dùng FP16 và GradScaler; bước bị scaler bỏ qua không được tính là optimizer update thành công trong log.


Gradient checkpointing đổi một phần bộ nhớ activation lấy thời gian tính lại. Nếu CUDA OOM, chương trình khôi phục trạng thái đầu epoch, giảm microbatch và tăng accumulation rồi chạy lại epoch với seed được đặt lại. Khi microbatch đã bằng một, chương trình dừng với lỗi rõ ràng và yêu cầu giảm max length, thay vì âm thầm bỏ mẫu. Cơ chế OOM đã được cài đặt; pilot không được dùng để tuyên bố đã kiểm thử mọi tình huống OOM trên phần cứng khác.


## 2 5 Hybrid Retrieval bằng RRF


BM25 score và cosine không có cùng thang đo, vì vậy cộng điểm trực tiếp cần một bước hiệu chỉnh hoặc lựa chọn trọng số. RRF chỉ sử dụng vị trí trong danh sách xếp hạng. Dự án dùng c = 60, mỗi nhánh trả top 100, hợp nhất rồi lấy top 100. Passage vắng mặt ở một danh sách không nhận đóng góp từ danh sách đó. c và depth được chọn trước, không dò trên test. [7]


![Công thức 2 4 Reciprocal Rank Fusion với thứ hạng bắt đầu từ một](rrf.png)


E5 ghép BM25 với checkpoint Hard được chọn bằng validation. Nhánh Hard được định trước cho hybrid, không chọn lại giữa Random và Hard dựa trên test. Việc fusion có thể tăng độ bao phủ nếu hai retriever mắc lỗi khác nhau, nhưng cũng có thể đẩy các kết quả đúng của một nhánh xuống. Cần đọc Recall và MRR đồng thời để phân biệt tìm được thêm positive với đặt positive lên cao hơn.


## 2 6 Cross Encoder re ranking


Cross-Encoder nhận query và passage trong cùng một chuỗi token, cho phép attention giữa các từ ở hai phía. Chi phí vì vậy phát sinh cho từng cặp query–passage, khó mã hóa toàn corpus trước như Bi-Encoder. Dự án dùng cross-encoder/ms-marco-MiniLM-L6-v2 pretrained, max length 256, batch suy luận 8 và chỉ chấm lại top 30 từ RRF. Không fine-tune Cross-Encoder trong pilot. [8, 10]


Sau re-ranking, phần đầu được sắp bằng logit và phần đuôi giữ nguyên thứ tự fusion. Điểm của hai phần có ngữ nghĩa khác nhau nên không được đem so sánh trực tiếp hoặc trình bày như xác suất. Cross-Encoder không thể cứu passage đúng chưa có trong tập ứng viên. Đây là lý do cần tách lỗi candidate retrieval khỏi lỗi ordering và cần cân nhắc latency tăng khi dùng thêm bước re-ranking.


## 2 7 Các độ đo và nhãn chưa đầy đủ


Gọi R_q là tập positive đã biết của query q trong corpus sau xử lý. Recall@K là tỷ lệ phần tử của R_q có trong top K, được macro-average trên query. Hit@K chỉ yêu cầu có ít nhất một positive. Hai độ đo trùng nhau khi chỉ có một positive nhưng có thể khác đáng kể khi long answer sinh nhiều chunks. Báo cáo giữ định nghĩa Recall như slide đánh giá IT5411, đồng thời xuất Hit như chẩn đoán bổ sung. [13]


![Công thức 2 5 Phân biệt Recall và Hit](recall.png)


![Công thức 2 6 MRR cắt ở 100 và reciprocal rank bằng không khi miss](mrr.png)


MRR@100 tập trung vào positive đầu tiên. AP@100 cộng precision tại các vị trí positive rồi chia cho tổng số positive đã biết, kể cả những positive nằm ngoài top 100; MAP là trung bình AP trên query. nDCG@10 dùng relevance nhị phân với gain bằng rel và chuẩn hóa theo thứ tự lý tưởng. Đây là thước đo trên qrels không đầy đủ, không phải độ chính xác trả lời câu hỏi theo protocol chính thức của NQ.


![Công thức 2 7 AP cắt ở 100 với mẫu số là tổng positive đã biết](ap.png)


![Công thức 2 8 nDCG nhị phân cắt ở 10](ndcg.png)


Câu hỏi không có nhãn positive bị loại khỏi phép đo tương ứng và được lưu riêng với lý do. Passage chưa được gán nhãn được quy ước relevance bằng không khi tính metric, nhưng không bị khẳng định là sai về ngữ nghĩa. Nhãn long answer có thể bỏ sót đoạn khác cùng trả lời đúng; do đó việc một retriever bị tính miss chưa đủ để kết luận người dùng không tìm thấy thông tin đúng. Phân tích định tính cần đọc văn bản và nếu bổ sung nhãn phải tạo một phiên bản đánh giá mới.


# Chương 3 Phương pháp và triển khai


## 3 1 Khảo sát NaturalQuestionsV2 thực tế


Mirror do đề bài chỉ định không cung cấp các split Parquet nhỏ sẵn sàng cho mọi cách tải. API kho cho thấy train được lưu thành các tệp dataset.arrow.00.gz đến dataset.arrow.19.gz, còn validation là dataset.arrow không nén. Tệp đầu train khoảng 1,62 GB, validation khoảng 3,45 GB. Pipeline kiểm tra header và đọc qua HTTP Range, từ chối nếu máy chủ bỏ qua Range. Giới hạn truyền tải cho mỗi split và cache các khoảng byte giúp tránh tải lại toàn bộ khi kết nối bị ngắt. [11]


Revision mirror được ghim là 440f897b86f89278e310fc28e6f5d57df5fc3039. Pilot dùng 1.500 dòng đầu của train và 500 dòng đầu của development. Vì Arrow đọc theo record batch, số byte nhận có thể lớn hơn dữ liệu của số dòng yêu cầu. Các bản snapshot JSONL giữ HTML, tokens và annotations đầy đủ; manifest ghi nguồn, số dòng, schema, bytes đã nhận và SHA-256. Mô hình được tải theo revision riêng và chỉ sử dụng trọng số cục bộ khi chạy thí nghiệm.


| Trường NQ | Cách sử dụng trong dự án |
| question.text | Query tiếng Anh nguyên gốc |
| document.title và url | Metadata, title prefix và định danh tài liệu |
| document.html | Giữ snapshot để kiểm toán byte offset, không xóa HTML trước khi gán nhãn |
| document.tokens | Token, is_html, start_byte và end_byte gốc |
| long_answer_candidates | Nguồn passage segmentation độc lập với qrels |
| annotations.long_answer | Positive span theo start_token và end_token |
| annotations.short_answers | Lọc negative chứa đáp án đã biết; không dùng nhãn test để học |


## 3 2 Tách passage và bảo toàn span


Bộ xử lý xét mọi top-level candidate có offset hợp lệ, lấy vị trí của các token không phải HTML trong khoảng [start_token, end_token), rồi tạo cửa sổ dài tối đa 160 token nội dung, stride 128. Chunks dưới 20 token hoặc văn bản chuẩn hóa quá ngắn bị bỏ. Cách segmentation không tham khảo long-answer annotation, tránh tạo corpus ưu tiên passage có nhãn. Các candidate không có long answer vẫn góp passage nhiễu cho corpus; chỉ query không đủ nhãn mới bị loại khỏi tập đo.


Mỗi chunk giữ start/end token gốc và byte offset từ token đầu, cuối. HTML entity chỉ được unescape và khoảng trắng chỉ được thu gọn sau khi xác định khoảng gốc. Passage ID kết hợp hash tài liệu, biên token và hash nội dung, giúp phân biệt các phiên bản văn bản có cùng URL hoặc offset. URL dạng index.php?title=... được chuẩn hóa theo tham số title, có xử lý &amp; trong URL; nếu chỉ dùng path /w/index.php thì mọi tài liệu sẽ bị gộp nhầm. Regression test đã bổ sung cho trường hợp thực tế này.


Một chunk được gán positive nếu toàn bộ token span của chunk nằm trong ít nhất một long-answer span hợp lệ. Với development có nhiều annotations, lấy hợp các span đã biết. Điều kiện này xác định bằng chứng long answer một phần và không bảo đảm mọi chunk chứa short answer. Các đoạn quá ngắn, nhãn nested không khớp cửa sổ hoặc mẫu bị cách ly trùng có thể không còn positive. Những query này được loại với lý do no_contained_chunk_after_filtering, không tự thêm passage theo đáp án để làm corpus dễ hơn.


## 3 3 Phân chia và ngăn leakage


Các tài liệu development được chia validation/test bằng hash cố định của seed và document key. Mọi tài liệu train có cùng document key với development bị loại khỏi train. Sau đó các normalized text hash xuất hiện ở nhiều split bị cách ly hoàn toàn; câu hỏi chuẩn hóa trùng cũng không được giữ ở nhiều split. Các kiểm tra được thực thi bằng assert và unit test. Chúng chứng minh không có trùng tài liệu hoặc exact normalized text theo định nghĩa đã chọn, không chứng minh không có paraphrase, thực thể liên quan hoặc near-duplicate chưa nhận diện.


Corpus dùng chung khi đánh giá có cả passages train, validation và test. Đây là index văn bản không nhãn cho retrieval; gradient không được học từ passages held-out và qrels held-out không được dùng để mining. Chỉ các query validation được phép chọn checkpoint. Test được khóa cho đánh giá cuối; không thay learning rate, số epoch, RRF c hoặc rerank depth theo kết quả test. Việc checkpoint pretrained có thể đã gặp nội dung Wikipedia/NQ trong quá trình phát triển bên ngoài dự án là giới hạn không thể kiểm toán hoàn toàn trong pilot.


![Hình 3 1 Kiến trúc offline và online đúng với mã nguồn](slide-06.png)


## 3 4 Hai bộ negative có đối chứng


Nhánh Random chọn ngẫu nhiên bằng seed 5411 trong corpus train, từ tài liệu khác. Nhánh Hard tìm top 200 của BM25 train, chọn passage điểm dương có hạng tốt nhất còn lại. Cả hai dùng cùng bộ lọc: loại ID positive, cùng tài liệu, trùng normalized text, chứa normalized short-answer phrase và Jaccard từ với bất kỳ positive lớn hơn 0,5. Negative vẫn là nhãn yếu; không có phán đoán thủ công đầy đủ về mọi passage còn lại.


Đối với mỗi query, positive được chọn xác định từ cùng tập positive IDs. Nếu một nhánh không tìm được negative qua bộ lọc thì query bị bỏ khỏi cả hai nhánh. Pilot giữ đủ 650 cặp, mỗi nhánh có 650 triplets. Bản ghi JSONL gồm query, positive_passage, negative_passage, negative_type và ID của cả ba thành phần; nhánh Hard thêm mining score và rank để kiểm tra độ khó. Trước huấn luyện, audit xác nhận mọi passage trong triplets thuộc train và không vi phạm bộ lọc đã công bố.


## 3 5 Cấu hình huấn luyện cho GPU 4 GB


| Thông số | Giá trị khóa trước khi chạy |
| Encoder | all-MiniLM-L6-v2, shared weights, toàn bộ backbone được học |
| Training samples | 650 triplets/arm, paired query và positive |
| Seed và epoch | 5411 và 3 epochs |
| Microbatch và accumulation | 4 và 8, tối đa 32 triplets/update |
| Sequence length | 192 subword tokens cho query và passage |
| Optimizer | AdamW, learning rate 2e-5, weight decay 0,01 |
| Loss | Two-candidate softmax, temperature 0,05 |
| Ổn định và VRAM | FP16 GradScaler, gradient clipping 1, gradient checkpointing |
| Chọn checkpoint | MRR@100 trên validation, lưu best và last |
| Khôi phục | resume.pt lưu optimizer và scaler ở cuối epoch; OOM rollback về đầu epoch |


Checkpoint nguồn được tải cục bộ, rồi cả hai arm đều khởi tạo lại từ cùng pretrained weights. Các tệp training_loss.jsonl, epochs.json, run_config.json và training_summary.json ghi bằng chứng chạy thật. Parameter delta L2 đối với pretrained được tính để kiểm chứng trọng số đã thay đổi; chỉ số này không đo chất lượng retrieval. Peak GPU memory là peak của bộ cấp phát PyTorch trong toàn run gồm validation, không phải tổng VRAM tiến trình theo nvidia-smi. Thời gian run cũng bao gồm validation và ghi checkpoint.


## 3 6 Thiết kế triển khai và demo


Các module dữ liệu, retrieval, training, evaluation và demo được tách nhiệm vụ. Cache dense index được ràng buộc bằng corpus hash, thứ tự ID, đường dẫn và hash trọng số cùng max length. Khi một phần thay đổi, index phải được xây lại. Trên Windows, FAISS C API không ghi được đường dẫn có dấu trong thử nghiệm đầu; giải pháp là serialize/deserialize qua byte stream dùng Path của Python. Vectors đã mã hóa được phục hồi sau khi kiểm tra shape, norm và ba mẫu so với encoder, với sai khác nhỏ hơn 10 mũ âm 7.


Demo Gradio chạy localhost, nhập query tiếng Anh, chọn E1–E6, hiển thị top-k passages, title, URL, score và latency. Có chế độ so sánh MiniLM trước/sau fine-tuning. HTML của passage được escape trước khi hiển thị. Điểm giữa các hệ thống có thang khác nhau nên giao diện ghi rõ BM25, cosine, RRF hoặc Cross-Encoder logit. Mô hình và index được cache; latency truy vấn không bao gồm thời gian khởi tạo lần đầu. Không bật public share hoặc sử dụng dịch vụ suy luận trả phí.


# Chương 4 Thực nghiệm và đánh giá


## 4 1 Môi trường và dữ liệu thực tế


Máy thực nghiệm có Intel Core i7-12700H, 14 nhân, 20 luồng logic, RAM vật lý khoảng 16 GB và NVIDIA GeForce RTX 3050 Laptop GPU 4.096 MiB. Khi bắt đầu, ổ C còn khoảng 272 GB trống. Môi trường chạy thành công dùng Python 3.12.14, torch 2.6.0+cu124, transformers 4.51.3, faiss-cpu 1.11.0 và các phiên bản ghi đầy đủ trong requirements-lock.txt. Không dùng toàn bộ NQ; các snapshot chỉ là quy mô pilot.


| Thống kê | Train | Validation | Test |
| Query có qrels | 650 | 165 | 180 |
| Passages | 70281 | 12088 | 11615 |
| Qrel positive | 1371 | 515 | 684 |
| Tài liệu khác nhau | 1440 | 242 | 255 |


Trong 2.000 bản ghi thô, 26 bản ghi train trùng tài liệu development bị loại trước khi thống kê nhãn. Trong các bản ghi còn lại có 1057 câu hỏi với long answer và 917 câu hỏi không có long answer, tương ứng tỷ lệ có long answer 53.55%. Có 62 query có long answer nhưng không còn chunk positive hợp lệ sau lọc. Có 80 normalized text hash xuất hiện qua nhiều split được cách ly. Thống kê “80” là số nhóm hash, không phải số passage; bản audit bổ sung lưu số passage tương ứng nếu cần kiểm toán.


![Hình 4 1 Phân bố số token nội dung gốc của corpus](lengths.png)


Chiều dài passage có min 20, median 97, p95 160 và max 160 token nội dung gốc. Đây không phải số subword tokenizer. Corpus cố định có SHA-256 e81e8f22fdd89e8ff301572204186461ea3e2f2a455d3a25fcf11f1b57875b91. Mọi tệp E1–E6 trong bảng sau đã kiểm tra trùng corpus hash và query hash. Khác hash phải được coi là một thiết lập thí nghiệm khác.


## 4 2 Bảng kết quả E1 đến E6


| ID | R@1 | R@5 | R@10 | MRR@100 | MAP@100 | nDCG@10 |
| E1 | 0.1296 | 0.3969 | 0.4888 | 0.3371 | 0.2897 | 0.3383 |
| E2 | 0.2118 | 0.5484 | 0.6930 | 0.5017 | 0.4503 | 0.5159 |
| E3 | 0.2232 | 0.5783 | 0.7102 | 0.5204 | 0.4767 | 0.5421 |
| E4 | 0.2353 | 0.5784 | 0.6914 | 0.5521 | 0.5011 | 0.5588 |
| E5 | 0.2727 | 0.5406 | 0.6408 | 0.5133 | 0.4677 | 0.5121 |
| E6 | 0.3305 | 0.6225 | 0.7083 | 0.6037 | 0.5396 | 0.5936 |


E1 là BM25; E2 là MiniLM pretrained; E3 là MiniLM fine-tuned Random; E4 là MiniLM fine-tuned Hard; E5 ghép BM25 và E4 bằng RRF; E6 re-ranking top 30 của E5 bằng Cross-Encoder pretrained. Tất cả dùng cùng 180 query test và 93.984 passages. R là macro Recall trên toàn positive đã biết. MRR và MAP có cutoff 100; không gọi đây là MRR hoặc MAP không giới hạn. Các giá trị được làm tròn đến bốn chữ số trong báo cáo; JSON giữ số thực gốc.


Hard fine-tuning E4 thay đổi MRR@100 so với pretrained E2 từ 0.5017 thành 0.5521, delta +0.0504. Tuy nhiên Recall@10 của E4 là 0.6914, so với 0.6930 ở E2. Vì vậy kết quả cho thấy thay đổi vị trí positive đầu tiên và độ bao phủ positive không đồng nhất; không thể viết rằng Hard tốt hơn trên mọi metric. Mức bất định của delta MRR được phân tích ở phần ablation.


Random fine-tuning E3 có MRR@100 0.5204 và Recall@10 0.7102. So với E3, E4 có delta MRR +0.0317 và delta Recall@10 -0.0188. Hybrid E5 có delta MRR so với E4 là -0.0389; re-ranking E6 có delta MRR so với E5 là +0.0904. Những so sánh này đều trên cùng corpus và query, không ghép số liệu từ nguồn khác.


| Phương pháp | Hit@10 | Latency TB ms | Latency p95 ms |
| E1 | 0.6056 | 127.51 | 188.20 |
| E2 | 0.8444 | 31.77 | 38.72 |
| E3 | 0.8389 | 31.90 | 38.32 |
| E4 | 0.8333 | 33.81 | 52.28 |
| E5 | 0.7889 | 291.87 | 417.41 |
| E6 | 0.8611 | 427.04 | 569.74 |


Latency được đo truy vấn đơn, có warmup, đồng bộ GPU trước và sau, bao gồm query encoding, search, fusion và re-ranking tương ứng. Model loading, corpus encoding và index loading không nằm trong phép đo. BM25 chạy CPU; dense search dùng FAISS CPU và query encoder CUDA. Thực nghiệm latency chạy một lượt trên máy dùng chung, nên p95 và trung bình phản ánh lần chạy này, không thay cho benchmark nhiều vòng dưới tải ổn định.


![Hình 4 2 Recall tại các cutoff trên cùng tập test](recall.png)


![Hình 4 3 MRR và chi phí latency của sáu cấu hình](quality_latency.png)


## 4 3 Fine tuning và mức dùng tài nguyên


![Hình 4 4 Loss thật theo update và MRR validation theo epoch](training.png)


| Arm | Updates thật | VRAM peak MiB | Thời gian s | Delta L2 |
| random | 63 | 620.5 | 688.7 | 0.523 |
| hard | 63 | 622.1 | 703.6 | 0.786 |


Biểu đồ loss lấy từ training_loss.jsonl, không vẽ một đường cong giả định. Hai loss không thể được diễn giải chỉ bằng so sánh trị số vì độ khó negative khác nhau. Random loss có thể rất nhỏ ngay từ đầu khi encoder đã phân biệt được các tài liệu ngẫu nhiên. Validation được tính lại trên cùng corpus đầy đủ sau mỗi epoch; checkpoint best dùng MRR validation cao nhất. Tệp selection.json lưu epoch thực tế. Memory ở bảng là PyTorch allocated peak của run gồm validation; reserved peak cũng được lưu trong JSON.


Nhánh random: checkpoint best ở epoch 1; MRR validation theo ba epoch lần lượt là 0.5353, 0.5216, 0.5218. Trong pilot này, tăng epoch không làm MRR validation tăng liên tục; dấu hiệu suy giảm sau epoch đầu phù hợp giả thuyết overfitting hoặc lệch mục tiêu loss, nhưng chưa đủ để xác định nguyên nhân nếu không có thí nghiệm bổ sung.


Nhánh hard: checkpoint best ở epoch 1; MRR validation theo ba epoch lần lượt là 0.5219, 0.4880, 0.4668. Trong pilot này, tăng epoch không làm MRR validation tăng liên tục; dấu hiệu suy giảm sau epoch đầu phù hợp giả thuyết overfitting hoặc lệch mục tiêu loss, nhưng chưa đủ để xác định nguyên nhân nếu không có thí nghiệm bổ sung.


Parameter delta khác không và checkpoint có hash riêng là bằng chứng fine-tuning đã chạy thật. Chúng không chứng minh chất lượng tăng. Pilot không chạy nhiều seed, không sweep learning rate và không thử nhiều corpus rồi chọn kết quả thuận lợi. Full configuration chưa chạy được trình bày như cấu hình tiếp tục, không được đưa vào bảng kết quả định lượng hoặc biểu đồ này.


## 4 4 Ablation và bất định


| So sánh | Delta MRR@100 | Khoảng bootstrap 95% |
| E3 minus E2 | 0.0188 | [-0.0073; 0.0441] |
| E4 minus E2 | 0.0504 | [0.0038; 0.0960] |
| E4 minus E3 | 0.0317 | [-0.0083; 0.0697] |
| E5 minus E4 | -0.0389 | [-0.0952; 0.0161] |
| E6 minus E5 | 0.0904 | [0.0425; 0.1383] |


Ablation E3–E4 là so sánh paired: query, positive, backbone, optimizer, số epoch, seed và protocol đánh giá giống nhau; thay đổi chính là explicit negative. Bootstrap lấy mẫu theo cụm tài liệu Wikipedia, giữ các câu hỏi cùng tài liệu đi chung, lặp 1.000 lần với seed 5411. Khoảng nêu trên mô tả biến thiên trên các cụm test trong pilot. Khoảng chứa không là bằng chứng chưa đủ mạnh về chênh lệch trung bình; khoảng không chứa không cũng chưa chứng minh tổng quát trên NQ toàn bộ hoặc nhiều seed huấn luyện.


Khoảng của E3 so với E2 và E4 so với E3 đều chứa 0. Vì vậy điểm MRR cao hơn của Random so với pretrained, hoặc Hard so với Random, chưa đủ để xác nhận ưu thế ổn định trong phép bootstrap này. Khoảng E4 so với E2 nằm phía dương, hỗ trợ nhận xét Hard cải thiện MRR trên sample hiện tại; kết quả này không đồng nghĩa cải thiện Recall@10 hoặc bảo đảm tổng quát qua nhiều training seeds.


Hybrid E5 có delta MRR âm so với E4, nhưng khoảng vẫn chứa 0. Đây là kết quả không thuận lợi cần giữ lại thay vì bỏ khỏi báo cáo. E6 so với E5 có khoảng delta nằm phía dương, cho thấy lợi ích xếp hạng của re-ranking trong pilot, đồng thời bảng latency ghi nhận chi phí truy vấn tăng. Kết luận lựa chọn hệ thống phải xét cả loại metric ưu tiên và ngân sách độ trễ, không chỉ chọn cấu hình có nhiều thành phần nhất.


## 4 5 Phân tích lỗi có truy vết


| Nhóm quan sát theo qrels | Số query test |
| BM25 Hit@10, pretrained miss | 9 |
| Pretrained Hit@10, BM25 miss | 52 |
| Hard fine-tuning tăng hạng positive đầu | 64 |
| Hard fine-tuning giảm hạng positive đầu | 50 |
| Re-ranking thay đổi top 10 | 180 |


Các nhóm có thể giao nhau, nên không cộng số đếm để suy ra số query khác nhau. Chương trình chọn 20 query ID riêng biệt, ưu tiên bốn trường hợp mỗi nhóm khi đủ, rồi bổ sung các so sánh khác nếu một nhóm quá ít. Phụ lục lưu query, thứ hạng positive đầu tiên, tiêu đề positive và nhận xét. Văn bản positive cùng top 1 E1–E6 đầy đủ có trong error_cases.jsonl; error_analysis.md là bản đọc thuận tiện. Hạng 101 biểu thị không thấy positive trong top 100, không phải passage thực sự có hạng 101.


Các giả thuyết lỗi gồm lệch từ vựng, nhầm thực thể, cấu trúc bảng hoặc danh sách, token truncation, âm giả và overfitting sample nhỏ. Nhận xét được sinh từ thứ hạng và số từ trùng, cần sinh viên đọc passage để xác nhận. Không ghi các giả thuyết như kết luận đã thẩm định thủ công. Với re-ranking, cần phân biệt positive không có trong top 30 với positive có trong top 30 nhưng được chấm thấp.


# Chương 5 Kết luận và hướng phát triển


Dự án đã thực hiện được một chuỗi công việc từ snapshot NQ đến demo có giao diện. Pipeline bảo toàn vị trí nhãn, tạo corpus và hai bộ triplets có đối chứng; BM25 và MiniLM pretrained đã được đánh giá trước fine-tuning. Hai dense models đã thực sự học và được chọn checkpoint bằng validation. Hybrid RRF và re-ranking đã chạy trên cùng tập query/corpus, với metric và ranking chi tiết đủ để kiểm tra từng trường hợp.


Đóng góp phù hợp bài tập lớn là thiết kế và vận hành thực nghiệm có bằng chứng thay vì chỉ gọi mô hình sẵn có. Điều đáng rút ra cần dựa trên bảng kết quả, delta và loss thực tế: negative khó có thể thay đổi xếp hạng nhưng không bảo đảm tốt hơn với mọi query; fusion và reranker cần được cân nhắc cả chất lượng lẫn thời gian. Nhóm không nhận đây là một kiến trúc mới hoặc kết quả state of the art.


Giới hạn quan trọng nhất là quy mô học 650 triplets mỗi arm, prefix sampling và nhãn long-answer evidence chưa đầy đủ. Phép chia theo tài liệu ngăn trùng trực tiếp nhưng chưa loại hết paraphrase và ảnh hưởng từ pretraining bên ngoài dự án. Các kết quả mới dùng một seed; bộ lọc âm giả dựa vào nhãn hiện có và Jaccard nên có thể loại nhầm negative hữu ích hoặc giữ nhầm passage đúng. Đánh giá retrieval không chứng minh độ đúng của câu trả lời cuối cùng vì dự án chưa triển khai answer reader.


Bước phát triển tiếp theo là lấy mẫu theo shard có kiểm soát, hướng tới 10.000–20.000 triplets hợp lệ rồi chạy lại toàn bộ E1–E6 trên corpus mới. Cần nhiều seed, rà soát thủ công một phần negative và top results chưa có nhãn, phân tích truncation theo tokenizer và tách tác động của việc nối title. Dense iterative mining và fine-tuning Cross-Encoder là các mở rộng sau khi hoàn thành đối chứng bắt buộc. Bản pilot không có kết quả cho các mở rộng này.


## 5 1 Phân công giả lập và tiến độ


| Thành viên | Module và đầu ra phụ trách |
| Tiến | Data acquire/prepare, offset, corpus, qrels, thống kê và kiểm tra leakage |
| Long | BM25, encoder, FAISS, baseline E1/E2 và cache |
| Đăng | Training loop, cấu hình 4 GB, Random run, loss, checkpoint và memory |
| Kì Anh | Hard mining, bộ lọc âm giả, Hard run và Cross-Encoder E6 |
| Toàn | RRF E5, đánh giá E1–E6, phân tích lỗi, Gradio, tài liệu |


Kế hoạch sáu tuần và phụ thuộc từng thành viên nằm trong WORK_PLAN.md. Tuần 1–2 khóa dữ liệu và baseline; tuần 3 fine-tuning hai arm; tuần 4 hybrid, reranker, đánh giá và demo; tuần 5–6 kiểm toán, tài liệu và diễn tập bảo vệ. Đây là kế hoạch phân công, không phải nhật ký chứng minh đã dành sáu tuần làm thủ công. AI hỗ trợ được ghi nhận công khai và cần được đối chiếu với quy định giảng viên trước khi sử dụng kết quả để nộp bài.


## 5 2 Tái lập và bàn giao


README cung cấp lệnh riêng cho acquire, prepare, BM25, Dense, Random, Hard, E1–E6 và demo. scripts/run_all.ps1 dừng khi có bước lỗi và lưu log. Dữ liệu pilot, checkpoints best/last, cấu hình, requirements-lock, source manifests và kết quả đều được giữ. Cần khoảng vài GB cho bộ bàn giao thực nghiệm và thêm dung lượng cho môi trường CUDA. Không đưa môi trường Python hoặc wheel cài đặt vào gói nộp mã nguồn.


Chạy python -m pytest -q để kiểm tra logic quan trọng, rồi scripts/data_audit.py để kiểm tra invariant trên dữ liệu pilot thực. Cuối cùng dùng scripts/verify_deliverables.py xác nhận fingerprint và tập đầu ra. Các bước rendering DOCX/PPTX và PDF kiểm tra nội dung, bố cục của tài liệu; chúng không thay thế việc sinh viên hiểu thuật toán, đọc những case khó và chạy demo trên máy dùng khi bảo vệ.


# Phụ lục A Phân tích 20 trường hợp


### A 1 who lives in the blue house in balamory


Query ID 5125203672618500204. Nhóm bm25_hit_dense_miss. Hạng positive đầu tiên: E1 = 7, E2 = 101, E3 = 22, E4 = 11, E5 = 7, E6 = 3.


Positive mẫu: Balamory. E1 tìm được chunk có nhãn ở hạng 7, E2 không có trong top 100. Cả hai top 1 đều là phần giới thiệu màu sắc/nhân vật của cùng bài Balamory; positive mẫu là bảng Character–Actor–Job–House. Đây là lỗi phân biệt đoạn trong cùng tài liệu và cấu trúc bảng, không đơn thuần tìm sai chủ đề. Hard đưa positive lên 11, còn re-ranking đưa lên 3, nhưng top 1 vẫn chưa phải positive theo nhãn.


### A 2 what do the films mean in high castle


Query ID -4482484688035625980. Nhóm bm25_hit_dense_miss. Hạng positive đầu tiên: E1 = 4, E2 = 11, E3 = 15, E4 = 51, E5 = 1, E6 = 5.


Positive mẫu: The Man in the High Castle. Có hai tài liệu gần tên nhau: tiểu thuyết và bản TV. Top 1 E2/E4 nói về newsreel, Juliana và Trudy nên có nội dung sát câu hỏi, nhưng qrel nằm trong phần so sánh truyện và TV ở bài tiểu thuyết. Hard làm hạng nhãn giảm từ 11 xuống 51; RRF đưa lên 1, re-ranking lại đưa xuống 5. Cần thẩm định đoạn newsreel trước khi gọi toàn bộ Dense là trả lời sai.


### A 3 who played ricky in secret life of the american teenager


Query ID 802677011826729357. Nhóm bm25_hit_dense_miss. Hạng positive đầu tiên: E1 = 2, E2 = 33, E3 = 4, E4 = 2, E5 = 1, E6 = 1.


Positive mẫu: Daren Kagasoff. Positive trong bài Daren Kagasoff nêu rõ diễn viên đóng Ricky Underwood. E2 ưu tiên bảng tóm tắt tập mùa 3 có Ricky nhưng thiếu quan hệ diễn viên–vai diễn, nên positive ở hạng 33. Hard nâng positive lên 2; Cross-Encoder đưa chính đoạn giới thiệu Daren lên top 1. Đây là ví dụ quan hệ thực thể quan trọng hơn tần suất nhắc tên nhân vật.


### A 4 why did government sponsored surveys and land acts encourage migration to the west


Query ID 2830819918714597917. Nhóm bm25_hit_dense_miss. Hạng positive đầu tiên: E1 = 6, E2 = 21, E3 = 25, E4 = 40, E5 = 12, E6 = 18.


Positive mẫu: Homestead Acts. BM25 top 1 bị các từ government và migration kéo sang di cư Trung Quốc, dù vẫn tìm positive Homestead Acts ở hạng 6. Dense chọn Westward Expansion Trails, nhắc các đạo luật và di cư về phía Tây, có khả năng là bằng chứng thay thế chưa được gán nhãn. Theo qrels, E2 hạng 21 và Hard hạng 40; không thể kết luận đoạn Dense hoàn toàn không liên quan chỉ từ metric.


### A 5 what events occurred in the fighting at seas and near the great lakes


Query ID -5985324559461021991. Nhóm dense_hit_bm25_miss. Hạng positive đầu tiên: E1 = 101, E2 = 5, E3 = 6, E4 = 19, E5 = 40, E6 = 40.


Positive mẫu: Battle of Lake Erie. E2 xác định đúng chủ đề Battle of Lake Erie, trong khi BM25 top 1 là lịch sử địa chất Bắc Mỹ, khớp từ địa lý nhưng lệch sự kiện hải chiến. Positive mô tả trận đánh năm 1813 và kết quả giữa hai hải quân. Hard đẩy positive từ 5 xuống 19; fusion đẩy xuống 40. E6 chỉ chấm top 30 nên không thể đưa positive hạng 40 lên đầu.


### A 6 what is the largest bill in american money


Query ID -4206190509773458361. Nhóm dense_hit_bm25_miss. Hạng positive đầu tiên: E1 = 101, E2 = 3, E3 = 3, E4 = 14, E5 = 30, E6 = 3.


Positive mẫu: Large denominations of United States currency. Từ bill được dùng với nghĩa tiền giấy, trong khi BM25 ưu tiên một đoạn về nguồn tài trợ trong lịch sử dân quyền. Dense chọn đúng bài Large denominations of United States currency nhưng ưu tiên đoạn giao dịch tài chính thay vì đoạn qrel mở đầu. Positive E2 hạng 3, Hard hạng 14; re-ranking đưa trở lại 3. Cần phân biệt mệnh giá từng lưu hành với mệnh giá phát hành trong snapshot, không suy ra đáp án hiện tại từ ranking.


### A 7 when is the next scandal episode coming out


Query ID -8129143127887276431. Nhóm dense_hit_bm25_miss. Hạng positive đầu tiên: E1 = 101, E2 = 9, E3 = 7, E4 = 1, E5 = 5, E6 = 7.


Positive mẫu: List of Scandal episodes. Đây là câu hỏi phụ thuộc thời điểm. Nhãn nằm trong bảng lịch phát sóng mùa 7 của snapshot, còn E2 top 1 là phần tổng quan số tập. Hard tìm chunk bảng có nhãn ở top 1, nhưng Cross-Encoder ưu tiên bảng tổng quan các mùa và positive thành hạng 7. Kết quả chỉ phản ánh nhãn lịch sử trong corpus, không phải lịch phát sóng mới nhất vào ngày chạy dự án.


### A 8 where are most nutrients absorbed in the human digestive tract


Query ID 5704535453361095916. Nhóm dense_hit_bm25_miss. Hạng positive đầu tiên: E1 = 46, E2 = 6, E3 = 6, E4 = 13, E5 = 21, E6 = 6.


Positive mẫu: Small intestine. Positive là đoạn giới thiệu Small intestine. E2 tìm positive hạng 6; Hard hạ xuống 13 và ưu tiên mô tả đường đi thức ăn trong Human digestive system. Một số đoạn top 1 khác nhắc jejunum, ileum hoặc hấp thu chất dinh dưỡng nhưng không cùng ID qrel. Đây là ví dụ nhãn thiếu ở các bài liên quan có thể phạt một passage hữu ích; cần đọc đủ đoạn trước khi gán nhãn bổ sung.


### A 9 who painted the ceiling of the florence cathedral


Query ID -4066663322214191458. Nhóm fine_tuning_improved. Hạng positive đầu tiên: E1 = 18, E2 = 30, E3 = 14, E4 = 3, E5 = 5, E6 = 1.


Positive mẫu: Florence Cathedral. Các phương pháp cùng truy xuất Florence Cathedral nhưng dễ lẫn tranh tường, tượng đài với phần trang trí mái vòm. E2 top 1 là giới thiệu các tác phẩm nghệ thuật nói chung; Hard top 1 vẫn là mô tả tranh các condottieri. Tuy nhiên positive về mái vòm được nâng từ hạng 30 lên 3, rồi E6 đưa lên 1. Cải thiện ở đây là chọn đúng phần trong một tài liệu nhiều tác phẩm.


### A 10 where in the constitution is the concept of federalism established


Query ID -4843437099290518220. Nhóm fine_tuning_improved. Hạng positive đầu tiên: E1 = 23, E2 = 29, E3 = 15, E4 = 12, E5 = 13, E6 = 16.


Positive mẫu: Federalism. Positive nói Hiến pháp Hoa Kỳ không định nghĩa federalism trong một mục riêng mà phân bố quyền hạn. E2/E4 top 1 chỉ định nghĩa federalism nói chung; E6 thậm chí ưu tiên Hiến pháp Ấn Độ. Hard cải thiện hạng qrel từ 29 lên 12 nhưng vẫn miss@10. Câu hỏi cần ngữ cảnh pháp hệ và nhận diện mệnh đề phủ định, không chỉ khớp constitution và federalism.


### A 11 in what part of the digestive tube do you expect the initial digestion of starch


Query ID -2898557982435101429. Nhóm fine_tuning_improved. Hạng positive đầu tiên: E1 = 12, E2 = 62, E3 = 62, E4 = 49, E5 = 15, E6 = 3.


Positive mẫu: Human digestive system. Positive gắn oral mucosa, salivary glands, amylase với chuyển starch thành maltose. Top 1 Dense đã nói giai đoạn tiêu hóa đầu tại miệng nhưng chưa phải chunk có nhãn; Hard chỉ nâng qrel từ 62 lên 49. RRF đưa qrel vào top 30 ở hạng 15 và Cross-Encoder nâng lên 3. Đây là trường hợp fusion mở được tập ứng viên để re-ranking phát huy tác dụng.


### A 12 when was the first australian prime minister elected


Query ID 2899508417890381443. Nhóm fine_tuning_improved. Hạng positive đầu tiên: E1 = 101, E2 = 13, E3 = 2, E4 = 2, E5 = 30, E6 = 8.


Positive mẫu: Prime Minister of Australia. Positive mẫu là bảng nhiệm kỳ thủ tướng có Edmund Barton. Top 1 Dense lại là đoạn phân biệt ngày thành lập liên bang với thời điểm bầu quốc hội, tức vẫn rất liên quan nhưng không cùng qrel. Fine-tuning đưa chunk có nhãn từ hạng 13 lên 2. Cần thẩm định liệu đoạn giải thích có trả lời tốt hơn bảng hay không; tăng metric chưa tự động đồng nghĩa tăng tính đúng của câu trả lời cuối.


### A 13 when did the philadelphia eagles play in the super bowl last


Query ID -2388570044858923128. Nhóm fine_tuning_degraded. Hạng positive đầu tiên: E1 = 14, E2 = 21, E3 = 46, E4 = 101, E5 = 44, E6 = 44.


Positive mẫu: Super Bowl XXXIX. Qrel là câu ngắn trong Super Bowl XXXIX nói hai đội tái đấu tại Super Bowl LII sau mùa 2017. Hard chuyển trọng tâm sang bài Philadelphia Eagles và phần diễn biến mùa giải, làm qrel từ hạng 21 rơi ngoài top 100. RRF chỉ tìm lại ở hạng 44, ngoài cửa sổ re-ranking. Từ last còn phụ thuộc thời điểm snapshot; đây không phải đánh giá lịch thể thao hiện tại.


### A 14 when's the last time the philadelphia eagles played the new england patriots


Query ID 507570588061075741. Nhóm fine_tuning_degraded. Hạng positive đầu tiên: E1 = 53, E2 = 14, E3 = 27, E4 = 89, E5 = 32, E6 = 32.


Positive mẫu: Super Bowl XXXIX. E2 top 1 mô tả diễn biến Eagles–Patriots dưới thời Foles, có thể chứa bằng chứng thay thế cho câu hỏi, còn qrel là câu tái đấu ở bài khác. Hard ưu tiên bảng thông tin đội và làm qrel từ hạng 14 xuống 89. Sau RRF qrel ở 32, chỉ ngoài ngưỡng top 30 hai vị trí nên E6 giữ nguyên hạng. Đây vừa là lỗi định vị đoạn vừa cho thấy giới hạn của nhãn và cutoff.


### A 15 an american colonist who did not support the fight for independence


Query ID -2757133660923252051. Nhóm fine_tuning_degraded. Hạng positive đầu tiên: E1 = 101, E2 = 14, E3 = 22, E4 = 55, E5 = 101, E6 = 101.


Positive mẫu: Loyalist (American Revolution). Đáp án theo qrel là định nghĩa Loyalists, đối lập với Patriots. Hard tìm đúng bài Loyalist nhưng ưu tiên danh sách tên từng người thay cho đoạn định nghĩa, làm qrel từ hạng 14 xuống 55. RRF loại qrel khỏi top 100 và E6 không cứu được. Truy xuất đúng tiêu đề chưa đủ khi query yêu cầu một khái niệm và quan hệ không ủng hộ độc lập.


### A 16 who warned europe to stay out of the americas


Query ID 6166989945125161991. Nhóm fine_tuning_degraded. Hạng positive đầu tiên: E1 = 101, E2 = 67, E3 = 62, E4 = 84, E5 = 101, E6 = 101.


Positive mẫu: Roosevelt Corollary. BM25 top 1 là Honda Fit vì có Europe và Americas, hoàn toàn lệch chủ đề. Dense tìm đúng vùng nội dung Monroe Doctrine/Roosevelt Corollary nhưng ưu tiên đoạn bình luận, trong khi qrel là đoạn mở đầu. Hard làm hạng qrel từ 67 xuống 84. Câu hỏi thiếu ngữ cảnh thời điểm và liên quan hai học thuyết; không được suy ra một đáp án duy nhất chỉ từ tiêu đề đoạn có nhãn.


### A 17 what's the dog's name on tom and jerry


Query ID -8463303168185775472. Nhóm reranking_changed. Hạng positive đầu tiên: E1 = 59, E2 = 29, E3 = 29, E4 = 44, E5 = 49, E6 = 49.


Positive mẫu: List of Tom and Jerry characters. Trong danh sách nhân vật có nhiều chó: Spike, chó nhỏ không tên và St. Bernard. Qrel mô tả Spike; E4 ưu tiên chó nhỏ không tên giống Spike, còn E6 ưu tiên St. Bernard. Fusion đặt qrel ở 49 nên re-ranking top 30 chỉ đổi các kết quả sai phía trên, không đổi hạng qrel. Việc top 10 thay đổi không đồng nghĩa chất lượng hoặc MRR được cải thiện.


### A 18 who played daisy duke in the new dukes of hazzard


Query ID 5350383719875421584. Nhóm reranking_changed. Hạng positive đầu tiên: E1 = 14, E2 = 33, E3 = 32, E4 = 48, E5 = 24, E6 = 5.


Positive mẫu: The Dukes of Hazzard (film). Dense ưu tiên bảng cast của series gốc với Catherine Bach, còn câu hỏi hướng đến bản phim mới. E6 top 1 là cast phim có Jessica Simpson đóng Daisy Duke, trong khi positive được gán ở đoạn tóm tắt cốt truyện cũng ghi Jessica Simpson. Vì nhãn thiếu, đoạn cast có đáp án không được tính positive; qrel vẫn ở hạng 5 dù re-ranking đã chọn bằng chứng ngữ nghĩa rất rõ.


### A 19 who turned out to be the mother on how i met your mother


Query ID -4316845615436935736. Nhóm reranking_changed. Hạng positive đầu tiên: E1 = 5, E2 = 90, E3 = 58, E4 = 101, E5 = 26, E6 = 1.


Positive mẫu: The Mother (How I Met Your Mother). Hard top 1 là lịch sử sản xuất của series, bỏ lỡ chunk giới thiệu nhân vật ngoài top 100. BM25 bổ sung positive nên RRF giữ được ở hạng 26. Cross-Encoder nâng lên top 1 đoạn nêu Tracy McConnell là The Mother. Đây là minh họa rõ cho việc một nhánh bổ sung ứng viên đúng và re-ranking cải thiện thứ tự khi positive nằm trong cửa sổ 30.


### A 20 what is the first step in the evolution of the eye


Query ID 6556718257422998662. Nhóm reranking_changed. Hạng positive đầu tiên: E1 = 40, E2 = 32, E3 = 29, E4 = 21, E5 = 31, E6 = 31.


Positive mẫu: Evolution of the eye. Positive mô tả photoreceptor proteins và eyespots, tức giai đoạn chức năng ban đầu. Top 1 Dense nói về diễn giải của Darwin, còn E6 ưu tiên hóa thạch mắt đầu tiên, một nghĩa khác của first. E4 đã có qrel hạng 21 nhưng RRF đẩy xuống 31, vừa ngoài top 30 nên E6 không đổi được hạng. Mở rộng candidate depth là giả thuyết nghiên cứu tiếp theo, phải lựa chọn bằng validation trong run mới.


Văn bản đoạn, URL và ranking chi tiết của các ID trên được lưu trong results/error_cases.jsonl và reports/error_analysis.md. Nhận xét do AI đọc nội dung snapshot và thứ hạng theo nhãn chưa đầy đủ; chưa phải human adjudication và không tạo qrels mới.


# Tài liệu tham khảo


[1] Tom Kwiatkowski và cộng sự (2019). Natural Questions a Benchmark for Question Answering Research. https://research.google/pubs/natural-questions-a-benchmark-for-question-answering-research/ Vai trò: Nguồn gốc câu hỏi, long answer, short answer và giới hạn nhãn.


[2] Stephen Robertson và Hugo Zaragoza (2009). The Probabilistic Relevance Framework BM25 and Beyond. https://www.nowpublishers.com/article/DownloadEBook/INR-019 Vai trò: BM25 và khuôn khổ xác suất.


[3] Vladimir Karpukhin và cộng sự (2020). Dense Passage Retrieval for Open Domain Question Answering. https://aclanthology.org/2020.emnlp-main.550/ Vai trò: Bi-Encoder và negative sampling trong retrieval.


[4] Nils Reimers và Iryna Gurevych (2019). Sentence BERT Sentence Embeddings using Siamese BERT Networks. https://aclanthology.org/D19-1410/ Vai trò: Sentence embeddings, Siamese và triplet.


[5] Aaron van den Oord, Yazhe Li và Oriol Vinyals (2018). Representation Learning with Contrastive Predictive Coding. https://arxiv.org/abs/1807.03748 Vai trò: Cơ sở học tương phản và lấy mẫu âm.


[6] Lee Xiong và cộng sự (2021). Approximate Nearest Neighbor Negative Contrastive Learning for Dense Text Retrieval. https://openreview.net/pdf?id=zeFrfgyZln Vai trò: Động cơ hard negatives; dự án dùng BM25 tĩnh, không triển khai ANCE.


[7] Gordon V. Cormack, Charles L. A. Clarke và Stefan Büttcher (2009). Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods. https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf Vai trò: Hợp nhất thứ hạng RRF.


[8] Rodrigo Nogueira và Kyunghyun Cho (2019). Passage Re ranking with BERT. https://arxiv.org/abs/1901.04085 Vai trò: Cross-Encoder và re-ranking.


[9] Sentence Transformers (không ghi năm trên nguồn đang dùng). all MiniLM L6 v2 model card. https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2 Vai trò: Mean pooling, vector 384 chiều, chuẩn hóa và trọng số pretrained.


[10] Sentence Transformers (không ghi năm trên nguồn đang dùng). ms marco MiniLM L6 v2 Cross Encoder model card. https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2 Vai trò: Re-ranking bằng logit của checkpoint pretrained MS MARCO.


[11] rongzhangibm (2022). NaturalQuestionsV2 repository and nq.py. https://huggingface.co/datasets/rongzhangibm/NaturalQuestionsV2 Vai trò: Mirror thực tế, schema và nguồn Google gốc; revision được ghim trong manifest.


[12] Jeff Johnson, Matthijs Douze và Hervé Jégou (2017). Billion scale similarity search with GPUs. https://arxiv.org/abs/1702.08734 Vai trò: Thư viện FAISS; dự án chạy IndexFlatIP trên CPU, không dùng kết quả GPU trong bài báo làm số liệu dự án.


[13] PGS.TS. Lê Thanh Hương (không ghi năm trên nguồn đang dùng). Slide IT5411 do người dùng cung cấp. Slide PDF cục bộ do người dùng cung cấp. Vai trò: 2.DanhGiaKetQuaTKTT.pdf trang 16, 40–42, 45, 49, 54–56; 3.TimKiemXacSuat.pdf phần Okapi BM25; 5. Semantic Search.pdf phần Bi encoder; 6. Rerank_New.pdf trang 4, 5, 7; bản cục bộ không xuất bản lại.


Các nguồn trực tuyến được kiểm tra ngày 27/10/2026. Báo cáo không bổ sung DOI không được kiểm chứng và không lấy số liệu công bố của nguồn để điền vào kết quả pilot. Bản sao dataset card, schema và source manifests giúp đối chiếu phiên bản dữ liệu và mô hình đã sử dụng.
