# IT5411 — Passage Retrieval trên Natural Questions

**Nâng cao hiệu quả truy xuất đoạn văn bằng Fine-tuning Dense Retriever và Hard Negative Mining trên bộ dữ liệu Natural Questions.**

Dự án có pipeline NQ thực, BM25, MiniLM pretrained, hai nhánh fine-tuning Random/Hard, FAISS, RRF, Cross-Encoder và Gradio. Kết quả là **pilot**, không phải benchmark toàn bộ NQ. Xem [STATUS.md](STATUS.md) và [bảng test](results/test/comparison.csv) cho trạng thái và số liệu cuối đã được kiểm tra.

Không có dịch vụ suy luận trả phí. Các mô hình sau khi tải chạy cục bộ. Không có phần sinh câu trả lời bằng LLM.

## Trạng thái và quy mô

- 1.500 bản ghi train và 500 development từ đúng mirror được yêu cầu, revision `440f897b86f89278e310fc28e6f5d57df5fc3039`.
- 93.984 passages; query có nhãn: 650 train / 165 validation / 180 test nội bộ.
- 650 triplets mỗi arm; query và positive giống nhau, chỉ negative khác.
- Test tách từ NQ development theo tài liệu, **không phải official hidden test NQ**.
- Full 10.000–20.000 mẫu hợp lệ, nhiều seed và fine-tuning Cross-Encoder **chưa chạy**.
- Nội dung và kết quả có AI hỗ trợ; phân công Tiến, Long, Đăng, Kì Anh, Toàn là giả lập theo yêu cầu. Xem [DATA_LICENSE.md](DATA_LICENSE.md) và [WORK_PLAN.md](WORK_PLAN.md).

## Môi trường

Đã chạy trên Windows, i7-12700H, RAM 16 GB, RTX 3050 Laptop 4 GB, Python 3.12.14 và PyTorch 2.6.0+cu124. Gói trực tiếp ở `requirements.txt`; phiên bản môi trường thực ở `requirements-lock.txt`. Snapshot hệ thống: `results/environment.json`.

Trong máy hiện tại, môi trường dùng được là **`.venv_ml`**. `.venv` là môi trường thử ban đầu bị xung đột cài đặt và không dùng để chạy kết quả cuối. Không cài nhiều pip đồng thời vào cùng môi trường.

```powershell
cd 'C:\Users\nqt00\OneDrive\Desktop\HUST\Truy vấn dữ liệu\project'
$env:PYTHONUTF8='1'
.\.venv_ml\Scripts\python.exe -m pytest -q
.\.venv_ml\Scripts\python.exe scripts/inspect_environment.py
```

Trên máy mới có Python 3.12 64-bit:

```powershell
.\scripts\bootstrap.ps1 -PythonPath 'C:\path\to\python.exe'
# CPU-only nếu không có NVIDIA; huấn luyện sẽ chậm hơn
.\scripts\bootstrap.ps1 -PythonPath 'C:\path\to\python.exe' -CpuOnly
```

Nếu `python` chỉ là shortcut Microsoft Store, chỉ định Python thật qua `-PythonPath`. CUDA wheel dùng driver hỗ trợ CUDA 12.4 trở lên; không bắt buộc cài CUDA Toolkit để dùng wheel. Phiên chạy đã dùng mirror chính thức `download-r2.pytorch.org` khi `download.pytorch.org` bị reset kết nối:

```powershell
curl.exe -L -C - --max-time 600 --silent --show-error 'https://download-r2.pytorch.org/whl/cu124/torch-2.6.0%2Bcu124-cp312-cp312-win_amd64.whl' -o 'torch-2.6.0+cu124-cp312-cp312-win_amd64.whl'
.\.venv_ml\Scripts\python.exe -m pip install '.\torch-2.6.0+cu124-cp312-cp312-win_amd64.whl'
.\.venv_ml\Scripts\python.exe -m pip install -r requirements.txt
```

Không tải lại raw hoặc mô hình nếu bản bàn giao đã có. Cần thêm vài GB cho dữ liệu/checkpoint/cache, khoảng 5–8 GB cho môi trường CUDA; kiểm tra dung lượng trước khi mở rộng. Hai snapshot JSONL pilot chứa HTML đầy đủ, tổng khoảng 1,06 GB thập phân. HTTP cache có thể thêm khoảng 626 MiB. Embeddings và FAISS là hai bản lưu riêng; mỗi bản của 93.984 × 384 float32 khoảng 144 MB.

## Các lệnh theo từng bước

Chạy trong thư mục project. Dùng `.venv_ml\Scripts\python.exe` thay cho `python` để không phụ thuộc PATH.

### 1. Lấy pilot từ mirror

```powershell
.\.venv_ml\Scripts\python.exe scripts/probe_sources.py
.\.venv_ml\Scripts\python.exe -m src.data.acquire --train 1500 --dev 500 --max-mib 1024
```

Train thật là Arrow IPC trong gzip, validation là Arrow IPC không nén. Pipeline chỉ đọc record batches cần thiết qua HTTP Range, từ chối máy chủ bỏ qua Range. `--max-mib` giới hạn truyền mỗi split; Arrow có thể cần đọc cả batch lớn hơn số row được giữ. Cache nằm dưới `data/raw/http_cache`. Kết nối ngắt có retry và cache range; manifest của JSONL ghi actual rows, nguồn và SHA-256. Nguồn train pilot chỉ dùng đầu tệp `.00.gz`; không giả định mọi gzip tiếp theo có Arrow header độc lập.

### 2. Corpus, split và qrels

```powershell
.\.venv_ml\Scripts\python.exe -m src.data.prepare --max-tokens 160 --overlap 32
```

Chọn top-level candidates không nhìn nhãn, tạo cửa sổ tối đa 160 **token nội dung gốc**, overlap 32, giữ offset token và byte. Chỉ sau segmentation mới gán positive khi chunk nằm trọn trong long-answer span. Min 20 tokens. Unescape HTML và chuẩn hóa khoảng trắng sau khi xác định offset.

Split theo document key, gồm xử lý URL NQ `index.php?title=...&amp;oldid=...`. Loại train documents có trong development; cách ly normalized text hash xuất hiện ở nhiều split; loại query chuẩn hóa trùng. `excluded_queries.jsonl` lưu query không có nhãn và lý do. `statistics.json` có số câu hỏi, passages, qrels, độ dài và mẫu loại. Corpus gồm cả passages từ câu hỏi không có long answer để không chỉ giữ bằng chứng dễ.

### 3–4. Tải mô hình và chạy hai baseline trước fine-tuning

```powershell
.\.venv_ml\Scripts\python.exe scripts/download_models.py
.\.venv_ml\Scripts\python.exe -m src.evaluation.run --methods E1 E2
```

Downloader chỉ lấy cấu hình/tokenizer/weights cần thiết, pin revision thực và SHA-256 trong `source_manifest.json`. MiniLM dùng AutoModel + masked mean pooling + L2 normalization đúng model card; max length 192; vector 384 chiều. Có thể nạp các checkpoint đã lưu bằng `SentenceTransformer`. FAISS IndexFlatIP trên CPU, encoder trên CUDA. Chỉ số lưu bằng byte IO để hỗ trợ đường dẫn Windows có dấu.

### 5–6. Negative mining và fine-tuning thật

```powershell
.\.venv_ml\Scripts\python.exe -m src.data.negatives --seed 5411 --depth 200
.\.venv_ml\Scripts\python.exe scripts/data_audit.py
.\.venv_ml\Scripts\python.exe -m src.training.train --arm random --config configs/pilot.yaml
.\.venv_ml\Scripts\python.exe -m src.training.train --arm hard --config configs/pilot.yaml
```

Negative chỉ từ train và tài liệu khác; loại positive ID/text, đoạn chứa short answer phrase, và Jaccard từ với positive > 0,5. Đây là bộ lọc heuristic, không chứng minh mọi negative còn lại là sai. Hai nhánh giữ cùng query/positive; loại cả hai nếu không có negative an toàn.

Loss là softmax hai ứng viên `cos(q,p+)/temperature` và `cos(q,p-)/temperature`, temperature 0,05. **Không dùng in-batch negatives**, vì vậy accumulation 8 không tạo thêm negatives cho mỗi query. Microbatch 4, tối đa 32 triplets/update, AdamW lr 2e-5, 3 epochs, FP16 GradScaler, gradient clipping 1, gradient checkpointing.

OOM khôi phục đầu epoch, giảm microbatch và tăng accumulation; nếu batch 1 vẫn lỗi thì dừng và giảm max length trong cấu hình. Nhánh OOM đã cài nhưng không ép gây OOM để kiểm thử phá run pilot. `resume.pt` lưu cuối epoch; dùng `--resume` để tiếp tục từ checkpoint epoch hoàn thành, không từ giữa microbatch:

```powershell
.\.venv_ml\Scripts\python.exe -m src.training.train --arm hard --config configs/pilot.yaml --resume
```

`best` chọn bằng validation MRR@100, `last` là cuối cùng. Loss, epoch metrics, optimizer update thực, memory allocator peak, parameter delta L2 và thời gian được lưu. Run memory peak gồm validation; không coi đó là tổng VRAM theo nvidia-smi. Không sửa dữ liệu/cấu hình rồi resume cùng thư mục run; tạo bản run/corpus khác và ghi nhận riêng.

### 7–9. Đánh giá, Hybrid và re-ranking

```powershell
.\.venv_ml\Scripts\python.exe -m src.evaluation.run --methods E3 E4
.\.venv_ml\Scripts\python.exe -m src.evaluation.run --methods E5 --rrf-k 60
.\.venv_ml\Scripts\python.exe -m src.evaluation.run --methods E6 --rrf-k 60 --rerank-depth 30
.\.venv_ml\Scripts\python.exe -m src.evaluation.analyze
```

| ID | Cấu hình |
|---|---|
| E1 | BM25Okapi, k1 1,5; b 0,75 |
| E2 | Pretrained all-MiniLM-L6-v2 |
| E3 | MiniLM fine-tuned Random, checkpoint best |
| E4 | MiniLM fine-tuned Hard, checkpoint best |
| E5 | BM25 + E4, RRF c=60, top 100 mỗi nhánh |
| E6 | E5, Cross-Encoder pretrained chấm lại top 30, giữ đuôi RRF |

E5 dùng Hard theo lựa chọn định trước, không chọn arm tốt nhất theo test. Cross-Encoder là `cross-encoder/ms-marco-MiniLM-L6-v2`, max length 256, inference batch 8; không fine-tune. Không cộng trực tiếp điểm BM25/cosine/logit giữa các phương pháp.

Tệp `results/{validation,test}/E*_metrics.json`, `E*_rankings.jsonl`, `comparison.csv` ghi metric và thứ hạng của từng query. Cache index dưới `results/indices/E*` ràng buộc corpus, thứ tự passage IDs, max length và hash trọng số. Đổi corpus phải đánh giá lại **toàn bộ** E1–E6.

Recall@K là macro tỷ lệ positive đã biết được truy xuất; **khác Hit@K** khi có nhiều positive. MRR@100 và MAP@100 có cutoff 100; AP chia cho tổng positive đã biết. nDCG@10 dùng gain nhị phân. Unjudged được quy ước 0 khi tính metric, nhưng có thể đúng về ngữ nghĩa. Query không có positive bị loại rõ ràng, không cho điểm 0 một cách ngầm định. Đây là qrels long-answer evidence của corpus pilot, không phải official NQ QA metric hay answer-string matching.

Latency gồm query encoding, search/fusion/reranking, warmup và CUDA synchronization, không gồm load model/index hoặc corpus encoding. Chạy một lượt truy vấn đơn trên một máy; không suy ra SLA. E1 CPU, E2–E6 dùng GPU cho neural inference và FAISS CPU.

`analysis_summary.json` có ablation delta MRR và cluster bootstrap 95% theo tài liệu, 1.000 lần, seed 5411. Khoảng bootstrap không thay thế chạy nhiều training seeds. `error_cases.jsonl` và `reports/error_analysis.md` có 20 query ID riêng biệt, các hạng E1–E6 và passage để rà soát. Nhận xét nội dung có AI hỗ trợ, chưa phải human adjudication. `scripts/refine_error_analysis.py` ghi các nhận xét riêng cho 20 case pilot và kiểm tra query ID/text trước khi ghi; không dùng script này cho corpus mới mà chưa đọc lại từng case.

### 10. Demo

```powershell
.\.venv_ml\Scripts\python.exe -m src.demo.app --port 7860
```

Mở [giao diện cục bộ](http://127.0.0.1:7860). Nhập query tiếng Anh, chọn E1–E6, top-k từ 1–20 và bật so sánh pretrained. Lần đầu nạp model có thể chậm; một số model được giữ trong bộ nhớ. Chỉ bind localhost, không public share. URL Wikipedia có thể thay đổi trạng thái hoặc không còn đáp ứng; passage snapshot vẫn là nội dung được truy xuất trong pilot.

## Chạy toàn bộ pilot

```powershell
# Dùng raw có sẵn
.\scripts\run_all.ps1
# Tải lại raw có giới hạn nếu thực sự cần
.\scripts\run_all.ps1 -Acquire
```

Script ghi log dưới `results/logs` và dừng nếu bước lỗi. Chạy lại training có thể ghi đè thư mục checkpoint của arm; sao lưu run muốn giữ trước khi chủ động tái huấn luyện. Các bản bàn giao và kết quả pilot đang có nên được giữ nguyên để đối chiếu.

## Quy mô đầy đủ chưa chạy

`configs/full_4gb.yaml` giữ cấu hình GPU nhỏ và đặt mục tiêu 35.000 raw train / 3.000 dev nhằm có khoảng 10k–20k triplets sau lọc; tỷ lệ hợp lệ thực tế không được bảo đảm. Scale-up dùng Google NQ v1.0 gốc được `nq.py` của mirror dẫn chiếu, xử lý JSONL theo luồng qua nhiều shard; manifest ghi đây là **nguồn/mẫu khác pilot**. Chưa chạy đường acquire Google trên quy mô này. Nên dùng bản sao thư mục project riêng để bảo toàn kết quả pilot.

```powershell
.\.venv_ml\Scripts\python.exe -m src.data.acquire --source google --train 35000 --dev 3000 --max-mib 1024
.\scripts\run_all.ps1 -Config configs/full_4gb.yaml
```

Raw HTML đầy đủ có thể chiếm hàng chục GB ở quy mô này; kiểm tra dung lượng và RAM, chia nhỏ corpus nếu cần. `prepare` đọc raw theo luồng, nhưng corpus BM25, dictionary passages và embeddings/index hiện giữ trong RAM. Đây là giới hạn scale-up cần đo trước khi cam kết chạy toàn bộ. Nếu vượt RAM, dùng SQLite/Parquet và sparse inverted index; chưa nhận các cải tiến này đã triển khai. Không dùng kết quả pilot để điền vào bảng full.

## Báo cáo và slide

- `reports/BTL_IT5411_NaturalQuestions.docx` và PDF tương ứng, 26 trang.
- `slides/BTL_IT5411_NaturalQuestions.pptx` và PDF tương ứng, 15 slides, speaker notes.
- `slides/DEFENSE_SCRIPT.md`: kịch bản khoảng 14 phút, phân chia 5 người và 10 câu hỏi phản biện.
- `WORK_PLAN.md`: module, đầu ra, phụ thuộc và tiến độ sáu tuần.
- `reports/references.json`: nguồn khoa học và slide môn học thực sự đã đọc.

Số liệu tài liệu lấy từ JSON đã chạy. `scripts/build_report.py` chạy bằng Python bundled của Codex có python-docx; `scripts/deck_content.mjs` được gọi qua Artifact Session. Tài liệu cần Codex artifact runtime để tái tạo giống bản đã xuất; thư viện đó không phải gói pip của hệ IR. Các tệp DOCX/PPTX/PDF được bàn giao sẵn để chỉnh sửa mà không cần runtime tác giả.

Các công thức ảnh được dựng bằng MathJax; công thức không phải native Word equation. Trên máy này có Microsoft Word và không có LibreOffice, nên adapter `render_report_windows.py` dùng Word chuyển PDF rồi tái sử dụng hàm rasterize của `render_docx.py` và Poppler. Không thay tệp skill. PPTX dùng native text/table/chart/diagram và kiểm tra bằng finalizer trước bàn giao; PDF slide được xuất bằng Microsoft PowerPoint. Toàn bộ 26 trang báo cáo và 15 slide PDF đã được AI kiểm tra bằng ảnh render; biên bản/hash ở `results/visual_qa.json`. Bằng chứng demo ở `results/demo_screenshot.png` và `results/demo_verification.json`.

## Kiểm thử và kiểm toán cuối

```powershell
.\.venv_ml\Scripts\python.exe -m pytest -q
.\.venv_ml\Scripts\python.exe scripts/data_audit.py
.\.venv_ml\Scripts\python.exe scripts/verify_deliverables.py
```

`results/verification.json` ghi các kiểm tra và hash đầu ra. Unit tests kiểm tra extraction, null answer, partial span, URL thực tế, chia theo tài liệu, query/text leakage, false negatives, Recall/Hit/MRR/MAP/nDCG và RRF. Test thực với encoder/index/demo được ghi trong log riêng; không gọi test cài đặt hoặc nhánh scale-up chưa chạy là đã đạt.
