// Called inside Artifact Session; final numbers are read from recorded JSON runs.
export async function populate(p, source) {
  const {stats,metrics,analysis,training}=source;
  if (metrics.length!==6) throw new Error('All six measured experiments are required');
  p.slides.keep([]);
  const W=1280,H=720, ink='#142d4e', blue='#155e9a', red='#b91c1c', gray='#526173';
  const notes=[];
  function text(s,value,x,y,w,h,size=30,color=ink,bold=false) {
    const t=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
    t.text=value; t.text.style={typeface:'Arial',fontSize:size,color,bold,verticalAlignment:'middle',wrap:true}; return t;
  }
  function slide(title,note) {
    const s=p.slides.add({width:W,height:H}); s.background.fill='#ffffff';
    text(s,title,64,44,1150,p.slides.items.length===1?185:110,p.slides.items.length===1?56:42,ink,true);
    text(s,`${p.slides.items.length} / 15`,1120,674,100,25,17,gray);
    notes.push(note); s.speakerNotes.text=note; return s;
  }
  function lines(s,items,{x=72,y=185,w=1120,gap=105,size=31}={}) {
    items.forEach((v,i)=>text(s,v,x,y+i*gap,w,gap-15,size));
  }
  function box(s,label,x,y,w=280,h=85) {
    const b=s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:'#edf4fa',line:{fill:blue,width:1.5}});
    text(s,label,x+14,y+8,w-28,h-16,25,ink,true); return b;
  }
  function arrow(s,x,y,w=50) {text(s,'→',x,y,w,65,39,blue,true);}
  function table(s,values,x,y,w,h,widths) {
    const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,values,columnWidths:widths});
    t.borders.assign({fill:'#d9e2ec',width:1,style:'solid'});
    for(let r=0;r<values.length;r++) for(let c=0;c<values[0].length;c++) {
      const cell=t.getCell(r,c); cell.fill=r===0?ink:(r%2?'#ffffff':'#f1f5f9');
      cell.text.style={typeface:'Arial',fontSize:r===0?24:23,color:r===0?'#ffffff':ink,bold:r===0};
    } return t;
  }
  function chart(s,type,config) {
    return s.charts.add(type,{...config,series:config.series.map(series=>({...series,values:series.values.map(v=>Number(v.toPrecision(8)))})),
      chartFill:'#ffffff',plotAreaFill:'#ffffff',chartLine:{fill:'none',width:0},
      titleTextStyle:{fontSize:25,fill:ink},
      xAxis:{...config.xAxis,textStyle:{fontSize:21,fill:gray}},
      yAxis:{...config.yAxis,textStyle:{fontSize:20,fill:gray},majorGridlines:{fill:'#e2e8f0',width:1,style:'solid'}},
      legend:{position:'bottom',textStyle:{fontSize:21,fill:ink}}});
  }
  let s=slide('Nâng cao hiệu quả\ntruy xuất đoạn văn',
    'Tiến · 0:00–0:40. Giới thiệu đề tài IT5411 tại Đại học Bách khoa Hà Nội. Nêu rõ đây là pilot đã chạy trên dữ liệu thật với GPU 4 GB. Báo cáo gồm xử lý NQ, hai bộ triplets, hai run fine-tuning, đối chứng E1 đến E6 và demo. Các tên Tiến, Long, Đăng, Kì Anh và Toàn là phân công giả lập, không phải xác nhận tác giả đã tự thực hiện mọi phần. AI hỗ trợ triển khai và tài liệu, sinh viên cần tự kiểm chứng trước khi nộp.');
  // Cover has its own intentional hierarchy.
  text(s,'Fine-tuning Dense Retriever và Hard Negative Mining\ntrên Natural Questions',72,286,1120,122,34,blue);
  text(s,'IT5411 · Trường CNTT và Truyền thông · Đại học Bách khoa Hà Nội',72,465,1110,60,25,gray);
  text(s,'Tiến · Long · Đăng · Kì Anh · Toàn\nBản pilot thực nghiệm · 27/10/2026',72,557,1080,78,25,gray);
  s=slide('Bài toán truy xuất đoạn văn',
    'Long · 0:40–1:30. Bắt đầu từ một câu hỏi tiếng Anh. Hệ thống cần xếp hạng các passages trong một corpus cố định và đưa người dùng đến bằng chứng trên Wikipedia. Đây là bài toán retrieval chứ chưa sinh câu trả lời cuối cùng. BM25 có ưu thế khớp từ; dense retrieval có thể biểu diễn quan hệ ngữ nghĩa. Điểm cần kiểm chứng là liệu fine-tuning với negative khó có mang lại lợi ích trên dữ liệu chưa dùng để học hay không. Không suy luận rằng phương pháp phức tạp luôn tốt hơn. Nguồn: https://aclanthology.org/2020.emnlp-main.550/');
  lines(s,['Câu hỏi tiếng Anh → các đoạn Wikipedia có liên quan','Khớp từ khóa và tương đồng ngữ nghĩa bổ sung cho nhau','Cần kiểm chứng hiệu quả fine-tuning bằng đối chứng thực']);
  s=slide('Mục tiêu và đóng góp của pilot',
    `Tiến · 1:30–2:20. Mục tiêu thứ nhất là tự xử lý dữ liệu với vị trí đáp án còn kiểm toán được. Mục tiêu thứ hai là thực sự cập nhật trọng số MiniLM trong hai run có đối chứng. Hai nhánh dùng cùng ${source.triplets} câu hỏi và positive passage; chỉ thay cách lấy negative. Mục tiêu cuối là đánh giá sáu phương pháp trên cùng ${stats.corpus_size} passages và ${stats.queries_by_split.test} câu hỏi test. Đây là đóng góp triển khai và thực nghiệm cho học phần, chưa phải đề xuất một kiến trúc mới. Việc mở rộng 10.000–20.000 mẫu hợp lệ vẫn là phần chưa chạy.`);
  lines(s,[`${stats.corpus_size.toLocaleString('vi-VN')} passages với offset, ID và nguồn rõ ràng`,`${source.triplets} triplets mỗi nhánh Random và Hard`, 'Hai mô hình đã fine-tune · sáu cấu hình E1–E6', 'Mã nguồn, checkpoint, log, đánh giá và demo có thể kiểm tra'],{gap:95});
  s=slide('Natural Questions và phạm vi lấy mẫu',
    `Tiến · 2:20–3:10. Natural Questions gồm câu hỏi thực và một trang Wikipedia có gán long answer, short answer hoặc nhãn không có đáp án. Mirror được chỉ định lưu train trong gzip của Arrow, còn validation là Arrow không nén. Pipeline đọc có giới hạn qua HTTP Range, giữ bản snapshot JSONL và SHA-256. Pilot lấy prefix 1.500 train và 500 development, nên không phải mẫu ngẫu nhiên đại diện toàn bộ NQ. Tập test trong dự án được tách từ development theo tài liệu, không phải official hidden test của NQ. Nguồn: https://research.google/pubs/natural-questions-a-benchmark-for-question-answering-research/ và https://huggingface.co/datasets/rongzhangibm/NaturalQuestionsV2`);
  table(s,[['Nguồn pilot','Vai trò','Số bản ghi'],['NQ train prefix','Xây dựng dữ liệu học','1.500'],['NQ development prefix','Validation và test nội bộ','500'],['Không có long answer','Loại khỏi metric retrieval',String(stats.excluded_no_long_answer)]],72,205,1120,305,[370,520,230]);
  text(s,'Đây là tập con kiểm chứng pipeline, chưa phải benchmark NQ toàn bộ',72,554,1120,60,27,red);
  s=slide('Xây dựng passage và relevance labels',
    'Tiến · 3:10–4:10. Đầu tiên lấy top-level candidates mà không dùng nhãn. Sau đó tách theo token nội dung tối đa 160, chồng 32 và giữ khoảng token cùng byte gốc. Chỉ gán positive khi toàn bộ chunk nằm trong một long-answer span được gán nhãn. Như vậy các chunk là bằng chứng long answer một phần; chúng không chắc chứa short answer. Tách tài liệu theo URL đã chuẩn hóa, đồng thời cách ly văn bản trùng giữa các split. Negative chỉ lấy từ train và từ tài liệu khác, lọc exact answer phrase và đoạn quá giống positive. Các heuristic giảm nhưng không loại hết âm giả.');
  lines(s,['Top-level candidates → chunk 160 token, overlap 32','Giữ offset gốc → gán positive theo long-answer span','Tách theo tài liệu · cách ly văn bản trùng giữa các split','Negative chỉ lấy trong train, qua bộ lọc âm giả'],{gap:94,size:30});
  s=slide('Kiến trúc hệ thống đã triển khai',
    'Long · 4:10–5:10. Sơ đồ có hai luồng. Offline: snapshot NQ đi qua bộ xử lý, sinh corpus và các triplets; hai nhánh fine-tuning tạo checkpoint, rồi mã hóa corpus để xây FAISS. Online: câu hỏi được gửi đồng thời theo ý nghĩa thuật toán đến BM25 và encoder đã học; hai bảng xếp hạng được hợp nhất bằng RRF. Cross-Encoder chỉ chấm lại 30 ứng viên đầu, sau đó giao diện hiển thị top-k cùng nguồn Wikipedia. Mã thực tế thực hiện các bước tuần tự để đo latency có đồng bộ GPU, không tuyên bố chạy song song. FAISS IndexFlatIP chạy CPU; GPU dùng cho encoder và reranker.');
  box(s,'NQ + offset gốc',70,195,300); arrow(s,380,205); box(s,'Corpus + triplets',445,195,340); arrow(s,795,205); box(s,'Fine-tuning A / B',860,195,335);
  text(s,'OFFLINE',72,300,180,35,20,gray,true);
  box(s,'Câu hỏi',70,375,210); arrow(s,287,383); box(s,'BM25 + Dense / FAISS',350,375,390); arrow(s,750,383); box(s,'RRF top 100',815,375,380);
  text(s,'ONLINE',72,480,180,35,20,gray,true);
  text(s,'RRF → Cross-Encoder top 30 → Top-k + Wikipedia URL',350,526,850,80,30,blue,true);
  s=slide('Hai baseline trên cùng corpus',
    `Long · 5:10–6:00. BM25 dùng k1 bằng 1,5 và b bằng 0,75, loại một danh sách stopword cố định. Dense baseline dùng all-MiniLM-L6-v2 nguyên bản, mean pooling có attention mask và chuẩn hóa L2 thành vector 384 chiều. Title được nối vào passage trong cả hai hệ thống. FAISS IndexFlatIP trả về inner product, tương đương cosine khi vector đã chuẩn hóa. Cả hai dùng corpus ${stats.corpus_size} passages, cùng qrels và cùng cutoff 100. Trên test, MRR@100 của BM25 là ${metrics[0]['MRR@100'].toFixed(4)}, của pretrained là ${metrics[1]['MRR@100'].toFixed(4)}. Không lấy các số của model card thay cho thực nghiệm. Nguồn mô hình: https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2`);
  table(s,[['Thành phần','BM25','Pretrained MiniLM'],['Biểu diễn','Tần suất từ và IDF','Mean pooling, 384 chiều'],['Xếp hạng','BM25Okapi','Cosine / FAISS IndexFlatIP'],['Dữ liệu','Title + passage','Title + [SEP] + passage'],['Cập nhật trọng số','Không','Không ở baseline E2']],72,190,1120,350,[280,400,440]);
  s=slide('Fine-tuning Dense Retriever',
    'Đăng · 6:00–7:00. Mỗi mẫu có query, positive và một explicit negative. Loss là cross-entropy hai ứng viên với cosine chia nhiệt độ 0,05. Nhánh A lấy random negative và nhánh B lấy BM25 hard negative; các query và positive được giữ nguyên. Cấu hình dùng microbatch 4, accumulation 8, tương đương tối đa 32 triplets mỗi optimizer update; sequence length 192, FP16 và gradient checkpointing. Accumulation không tạo thêm in-batch negatives, vì loss ở đây chỉ so sánh hai passage của cùng mẫu. Trọng số được cập nhật thật, log ghi loss và memory; checkpoint tốt nhất chọn bằng validation MRR@100. Test không tham gia lựa chọn checkpoint.');
  text(s,'L = −log softmax([cos(q,p⁺), cos(q,p⁻)] / 0,05)₊',72,172,1120,65,29,ink);
  text(s,'Batch 4 × accumulation 8 · 3 epochs · max length 192 · FP16',72,247,1120,55,27,gray);
  const ix=source.loss_logs.random.map((_,i)=>i).filter(i=>i%7===0 || i===source.loss_logs.random.length-1);
  chart(s,'line',{title:'Loss theo optimizer update',position:{left:72,top:327,width:1120,height:290},categories:ix.map(i=>String(source.loss_logs.random[i].update)),
    series:[{name:'Random',values:ix.map(i=>source.loss_logs.random[i].loss),line:{fill:blue,width:2.5,style:'solid'}},
            {name:'Hard',values:ix.map(i=>source.loss_logs.hard[i].loss),line:{fill:'#bf3b36',width:2.5,style:'solid'}}],hasLegend:true,lineOptions:{smooth:false}});
  text(s,'Loss thật, lấy một điểm mỗi 7 updates · toàn bộ log có trong bộ bàn giao',72,625,1120,33,20,gray);
  s=slide('Hard Negative Mining bằng BM25',
    'Kì Anh · 7:00–7:50. BM25 được xây trên corpus train rồi trả về top 200. Chọn ứng viên có điểm dương và thứ hạng cao nhất sau bộ lọc. Bộ lọc loại cùng tài liệu, positive đã biết, exact normalized text, đoạn chứa short answer phrase và Jaccard với positive lớn hơn 0,5. Không dùng nhãn test để lọc negative. Nếu không tìm được hard negative an toàn, loại cặp khỏi cả hai nhánh để giữ đối chứng công bằng. Pilot tạo đủ 650 cặp ở mỗi nhánh. Phương pháp là BM25 mining tĩnh; ANCE chỉ là tài liệu nền và không được nhận là đã triển khai. Nguồn: https://openreview.net/pdf?id=zeFrfgyZln');
  lines(s,['BM25 trên train → top 200 ứng viên','Loại positive, cùng tài liệu, đoạn chứa đáp án đã biết','Loại near-duplicate theo Jaccard > 0,5','Chọn ứng viên còn lại có thứ hạng cao nhất'],{gap:94,size:30});
  s=slide('Hybrid Retrieval và re-ranking',
    'Kì Anh · 7:50–8:40. RRF hợp nhất hai danh sách top 100 bằng tổng 1 chia cho 60 cộng thứ hạng. Cách này tránh cộng trực tiếp BM25 score với cosine, vì hai thang điểm khác nhau. E5 dùng nhánh Hard đã fine-tune, một lựa chọn định trước chứ không chọn nhánh theo test. E6 chấm lại 30 kết quả đầu bằng cross-encoder/ms-marco-MiniLM-L6-v2 pretrained. Phần đuôi giữ nguyên thứ tự, vì thế số liệu MRR@100 vẫn có nghĩa với ranking đủ 100. Cross-Encoder không được fine-tune trong dự án và không thể bổ sung passage chưa nằm trong tập ứng viên. Nguồn RRF: https://cormack.uwaterloo.ca/cormacksigir09-rrf.pdf ; Cross-Encoder: https://huggingface.co/cross-encoder/ms-marco-MiniLM-L6-v2');
  text(s,'RRF(d) = Σ 1 / (60 + rankᵢ(d))',72,200,1110,90,39,blue,true);
  lines(s,['E5: BM25 top 100 + Hard Dense top 100 → RRF', 'E6: Cross-Encoder chấm lại 30 ứng viên đầu', 'Điểm RRF và logit có thang đo khác nhau'],{y:330,gap:100,size:30});
  s=slide('Thiết lập thực nghiệm',
    `Đăng · 8:40–9:35. Môi trường thực tế là Intel i7-12700H, RAM xấp xỉ 16 GB và RTX 3050 Laptop 4 GB. Tất cả sáu phương pháp được đánh giá trên ${stats.queries_by_split.test} truy vấn test nội bộ và ${stats.corpus_size} passages. Có ${stats.queries_by_split.validation} query validation để chọn checkpoint. Seed là 5411. Recall đo tỷ lệ positive đã biết được truy xuất; Hit đo có ít nhất một positive. MRR và MAP cắt ở 100, nDCG cắt ở 10. Latency là trung bình truy vấn đơn đã warmup và có đồng bộ CUDA; không gồm tải model hay mã hóa corpus. Đây là phép đo trên một máy, không phải SLA hay benchmark latency lặp nhiều vòng.`);
  table(s,[['Thuộc tính','Thiết lập thực tế'],['Máy','i7-12700H · RAM 16 GB · RTX 3050 4 GB'],['Dữ liệu',`${stats.queries_by_split.train} train / ${stats.queries_by_split.validation} val / ${stats.queries_by_split.test} test`],['Corpus chung',`${stats.corpus_size.toLocaleString('vi-VN')} passages · seed 5411`],['Đánh giá','Recall@1/5/10 · MRR@100 · MAP@100 · nDCG@10'],['Tài nguyên','Latency truy vấn đơn · GPU allocator peak khi học']],72,185,1120,365,[290,830]);
  s=slide('Kết quả so sánh trên test nội bộ',
    `Toàn · 9:35–10:45. Đọc biểu đồ như kết quả trên corpus và qrels của pilot. E1 là BM25, E2 pretrained, E3 Random, E4 Hard, E5 Hybrid và E6 re-ranking. Giá trị MRR@100 lần lượt là ${metrics.map(m=>m['MRR@100'].toFixed(4)).join(', ')}. Không đánh đồng Recall với Hit, vì một query có thể có nhiều chunk positive. Các kết quả chỉ phản ánh nhãn long answer đã biết; một passage chưa được gán nhãn vẫn có thể trả lời đúng. Bảng CSV, ranking từng câu hỏi và khoảng tin cậy bootstrap theo tài liệu được lưu để kiểm tra. Không kết luận generalization trên toàn NQ từ pilot một seed.`);
  chart(s,'bar',{title:'Recall@10 và MRR@100',position:{left:70,top:180,width:1140,height:390},categories:metrics.map(m=>m.experiment),
    series:[{name:'Recall@10',values:metrics.map(m=>m['Recall@10']),fill:blue},{name:'MRR@100',values:metrics.map(m=>m['MRR@100']),fill:'#bf3b36'}],
    hasLegend:true,barOptions:{direction:'column',grouping:'clustered'},yAxis:{min:0,max:1}});
  text(s,'180 truy vấn · 93.984 passages · qrels long answer chưa đầy đủ',72,597,1120,45,23,gray);
  s=slide('Phân tích lỗi và thao tác demo',
    `Toàn · 10:45–12:00. Tệp error_cases.jsonl và error_analysis.md lưu ${analysis.selected_cases} trường hợp có query ID, thứ hạng E1–E6, positive mẫu và các đoạn top 1. Các nhóm gồm BM25 tốt hơn Dense, chiều ngược lại, fine-tuning giúp hoặc hại, và reranker đổi thứ tự. Có ${analysis.case_counts.fine_tuning_improved} query có hạng positive đầu tiên tốt hơn sau Hard fine-tuning và ${analysis.case_counts.fine_tuning_degraded} query xấu đi so với pretrained. Đây là quan sát theo qrels, các nguyên nhân như từ khóa, cắt văn bản hay âm giả chỉ là giả thuyết cần đọc đoạn để xác nhận. Mở demo ở localhost:7860, nhập một query từ tệp test, chọn E4, bật so sánh E2 và xem nguồn Wikipedia cùng latency. Demo không sinh câu trả lời và không gọi dịch vụ suy luận trả phí.`);
  table(s,[['Quan sát theo qrels','Số truy vấn test'],['BM25 hit@10, pretrained miss',String(analysis.case_counts.bm25_hit_dense_miss)],['Pretrained hit@10, BM25 miss',String(analysis.case_counts.dense_hit_bm25_miss)],['Hard fine-tuning tăng hạng positive',String(analysis.case_counts.fine_tuning_improved)],['Hard fine-tuning giảm hạng positive',String(analysis.case_counts.fine_tuning_degraded)]],72,188,1120,335,[800,320]);
  text(s,'Demo: nhập query → chọn E4 → so sánh E2 → kiểm tra nguồn',72,555,1120,70,28,blue,true);
  s=slide('Kết luận và giới hạn',
    `Đăng · 12:00–13:00. Đã hoàn thành một pipeline có dữ liệu thật, cập nhật trọng số thật và kết quả có thể đối chiếu đến từng query. Hai nhánh dùng cùng dữ liệu và cùng giao thức giúp so sánh cách lấy negative. Bộ dữ liệu nhỏ và lấy prefix tạo thiên lệch, nhãn không đầy đủ tạo sai số đánh giá, còn short-answer filtering không chứng minh mọi negative đều sai. Chỉ chạy một seed và ba epoch; khoảng bootstrap đo bất định theo query hoặc tài liệu, không thay thế biến thiên giữa các seed huấn luyện. Hai run có memory allocator peak ${training.random.peak_allocated_gpu_mib.toFixed(0)} và ${training.hard.peak_allocated_gpu_mib.toFixed(0)} MiB. Phạm vi 10.000–20.000 mẫu và fine-tune Cross-Encoder chưa được chạy, nên không trình bày như kết quả hoàn thành.`);
  lines(s,[`Hard so với pretrained: ΔMRR@100 = ${(metrics[3]['MRR@100']-metrics[1]['MRR@100']).toFixed(4)}`,
    `Recall@10 Hard ${metrics[3]['Recall@10'].toFixed(4)} · pretrained ${metrics[1]['Recall@10'].toFixed(4)}`,
    'Pilot nhỏ, lấy prefix · qrels chưa đầy đủ · một seed','Chưa chạy 10.000–20.000 mẫu hoặc fine-tune Cross-Encoder'],{gap:94,size:30});
  s=slide('Hướng phát triển và trao đổi',
    'Tiến · 13:00–14:00. Hướng phát triển đầu tiên là mở rộng dữ liệu theo shard và thiết kế lấy mẫu đại diện hơn. Tiếp đó chạy nhiều seed với cùng corpus, đánh giá bootstrap theo tài liệu và rà soát thủ công negative cùng các kết quả chưa có nhãn. Có thể nghiên cứu mining lặp với dense retriever sau khi baseline tĩnh ổn định; fine-tune Cross-Encoder là phần mở rộng. Phân công giả lập: Tiến phụ trách dữ liệu, Long hạ tầng retrieval, Đăng huấn luyện, Kì Anh mining và reranking, Toàn hybrid, đánh giá và demo. Kế hoạch sáu tuần cùng đầu ra phụ thuộc đã ghi trong WORK_PLAN.md. Kết thúc bằng việc mời giảng viên kiểm tra bất kỳ query ID hoặc checkpoint nào trong bộ bàn giao.');
  lines(s,['Mở rộng shard → 10.000–20.000 triplets hợp lệ','Nhiều seed · thẩm định negative và nhãn bổ sung','Mining lặp với dense retriever sau pilot','Trao đổi và kiểm tra mã nguồn, checkpoint, query ID'],{gap:94,size:30});
  return {slideCount:p.slides.items.length,notes};
}
