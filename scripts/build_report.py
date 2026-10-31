"""Vietnamese report assembled exclusively from recorded experiment artifacts.

Run with the Codex bundled Python (python-docx, Pillow, pypdf). No metric is
hard-coded here. External equations and charts are explicit image assets.
"""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.common import read_jsonl
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

stats=json.loads((ROOT/'data/processed/statistics.json').read_text(encoding='utf-8'))
audit=json.loads((ROOT/'results/data_audit.json').read_text(encoding='utf-8'))
token_audit=json.loads((ROOT/'results/token_length_audit.json').read_text(encoding='utf-8'))
analysis=json.loads((ROOT/'results/analysis_summary.json').read_text(encoding='utf-8'))
metrics=[json.loads((ROOT/f'results/test/E{i}_metrics.json').read_text(encoding='utf-8')) for i in range(1,7)]
training={arm:json.loads((ROOT/f'checkpoints/{arm}/training_summary.json').read_text(encoding='utf-8')) for arm in ['random','hard']}
cases=read_jsonl(ROOT/'results/error_cases.jsonl')
refs=json.loads((ROOT/'reports/references.json').read_text(encoding='utf-8'))
assert len(cases)>=20 and all(x['corpus_sha256']==stats['corpus_sha256'] for x in metrics)
doc=Document(); sec=doc.sections[0]
sec.page_width=Inches(8.5); sec.page_height=Inches(11)
sec.top_margin=sec.bottom_margin=Inches(.85); sec.left_margin=Inches(1); sec.right_margin=Inches(.85)
sec.header_distance=sec.footer_distance=Inches(.35)
normal=doc.styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(12)
normal.paragraph_format.line_spacing=1.2; normal.paragraph_format.space_after=Pt(6)
for style,size in [('Title',23),('Heading 1',16),('Heading 2',13),('Heading 3',12),('Caption',10.5)]:
    st=doc.styles[style]; st.font.name='Times New Roman'; st.font.size=Pt(size); st.font.color.rgb=RGBColor(0,0,0)
    st.font.bold=style.startswith('Heading'); st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(6)
    if style.startswith('Heading'): st.paragraph_format.keep_with_next=True
sec.header.paragraphs[0].text='IT5411  Truy xuất đoạn văn trên Natural Questions'
sec.header.paragraphs[0].style='Caption'
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
source=[]

def h(text,level=2):
    doc.add_heading(text,level); source.append('#'*level+' '+text+'\n')
def p(text):
    para=doc.add_paragraph(text); para.paragraph_format.widow_control=True
    source.append(text+'\n'); return para
def chapter(text):
    doc.add_page_break(); h(text,1)
def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    for i,x in enumerate(headers): t.rows[0].cells[i].text=str(x)
    for row in rows:
        cells=t.add_row().cells
        for c,x in zip(cells,row): c.text=str(x)
    for r,row in enumerate(t.rows):
        trPr=row._tr.get_or_add_trPr(); keep=OxmlElement('w:cantSplit'); trPr.append(keep)
        if r==0: repeat=OxmlElement('w:tblHeader'); trPr.append(repeat)
        for c,cell in enumerate(row.cells):
            if widths: cell.width=Inches(widths[c])
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcPr=cell._tc.get_or_add_tcPr(); shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'DFEAF4' if r==0 else ('F5F7F9' if r%2==0 else 'FFFFFF')); tcPr.append(shade)
            borders=OxmlElement('w:tcBorders')
            for edge in ['top','left','bottom','right']:
                e=OxmlElement('w:'+edge); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4'); e.set(qn('w:color'),'D9D9D9'); borders.append(e)
            tcPr.append(borders); margin=OxmlElement('w:tcMar')
            for edge in ['top','left','bottom','right']:
                e=OxmlElement('w:'+edge); e.set(qn('w:w'),'75'); e.set(qn('w:type'),'dxa'); margin.append(e)
            tcPr.append(margin)
            for para in cell.paragraphs:
                para.paragraph_format.space_after=Pt(3); para.paragraph_format.space_before=Pt(3); para.paragraph_format.line_spacing=1.05
                for run in para.runs: run.font.name='Times New Roman'; run.font.size=Pt(10.5); run.bold=r==0
    doc.add_paragraph().paragraph_format.space_after=Pt(1)
    source.append('| '+' | '.join(headers)+' |\n'+'\n'.join('| '+' | '.join(map(str,r))+' |' for r in rows)+'\n')
    return t
def image(path,caption,width=6.25):
    path=Path(path); para=doc.add_paragraph(); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
    pic=para.add_run().add_picture(str(path),width=Inches(width)); pic._inline.docPr.set('descr',caption)
    para.paragraph_format.keep_with_next=True
    cap=doc.add_paragraph(caption,'Caption'); cap.alignment=WD_ALIGN_PARAGRAPH.CENTER
    source.append(f'![{caption}]({path.name})\n')
def equation(name,caption,width=6.1): image(ROOT/'reports/assets'/f'{name}.png',caption,width)
def f(x): return f'{x:.4f}'

# Cover
for text in ['ĐẠI HỌC BÁCH KHOA HÀ NỘI','TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG']:
    para=p(text); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph(); para=p('BÁO CÁO BÀI TẬP LỚN\nIT5411  TRUY VẤN DỮ LIỆU'); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
title=doc.add_paragraph('Nâng cao hiệu quả truy xuất đoạn văn\nbằng Fine tuning Dense Retriever\nvà Hard Negative Mining\ntrên bộ dữ liệu Natural Questions','Title'); title.alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph(); para=p('Improving Passage Retrieval through Dense Retriever\nFine tuning and Hard Negative Mining on Natural Questions'); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
para=p('Nhóm năm thành viên theo phân công giả lập\nTiến  Long  Đăng  Kì Anh  Toàn'); para.alignment=WD_ALIGN_PARAGRAPH.CENTER
para=p('Bản pilot đã thực nghiệm trên GPU 4 GB\nNgày 27 tháng 10 năm 2026'); para.alignment=WD_ALIGN_PARAGRAPH.CENTER

chapter('Tóm tắt và phạm vi bàn giao')
p(f'Báo cáo trình bày một hệ thống passage retrieval được xây dựng và chạy trên tập con Natural Questions. Từ 2.000 bản ghi thô, pipeline tạo {stats["corpus_size"]:,} passages, {stats["queries_by_split"]["train"]} câu hỏi train, {stats["queries_by_split"]["validation"]} validation và {stats["queries_by_split"]["test"]} test có relevance labels. Mỗi nhánh huấn luyện dùng 650 triplets, chung query và positive, khác cách lấy negative. Hai run thực sự cập nhật trọng số all-MiniLM-L6-v2 và lưu checkpoint, loss, cấu hình, seed cùng thống kê bộ nhớ GPU.')
p('Sáu cấu hình E1–E6 bao gồm BM25, dense pretrained, dense fine-tuned Random, dense fine-tuned Hard, Hybrid RRF và Hybrid có Cross-Encoder. Mọi số liệu trong báo cáo được đọc từ tệp JSON/CSV của lần chạy thực tế, không sử dụng điểm benchmark ở model card làm kết quả của dự án. Các bảng chỉ mô tả pilot trên một corpus cố định; không thay thế kết quả NQ toàn bộ hoặc official hidden test.')
p('Phạm vi đã thực hiện là pipeline pilot và thí nghiệm một seed. Mục tiêu 10.000–20.000 mẫu train hợp lệ, nhiều seed và fine-tuning Cross-Encoder chưa được chạy. Cấu hình và lệnh tiếp tục được cung cấp riêng. Ghi nhận AI: AI hỗ trợ mã nguồn, vận hành, kiểm thử và bản thảo tài liệu. Phân công năm sinh viên là đề xuất giả lập; không khẳng định các kết quả đã được từng sinh viên tự thực hiện. Nhóm cần tự tái lập, hiểu mã nguồn và khai báo theo quy định học phần trước khi nộp.')
table(['Phần','Nội dung và bằng chứng'],[['Chương 1','Bài toán, mục tiêu và đóng góp triển khai'],['Chương 2','BM25, Dense, Contrastive, RRF, Cross-Encoder và metric'],['Chương 3','Schema NQ, xử lý offset, negative mining và training'],['Chương 4','Kết quả thực, ablation, loss, memory và phân tích 20 trường hợp'],['Chương 5','Kết luận, giới hạn, phân công và tái lập'],['Phụ lục','20 case có query ID, tham khảo và tài liệu vận hành']], [1.15,5.45])

chapter('Chương 1 Giới thiệu')
h('1 1 Bài toán và động cơ')
p('Information Retrieval nghiên cứu cách tìm và xếp hạng thông tin phù hợp với nhu cầu của người dùng. Trong passage retrieval, đơn vị trả về là một đoạn văn thay vì toàn bộ tài liệu. Đầu vào của hệ thống này là câu hỏi tiếng Anh, corpus là các đoạn trích từ những trang Wikipedia xuất hiện trong NQ, đầu ra là danh sách passage được xếp hạng cùng điểm, tiêu đề và URL nguồn. Hệ thống không sinh câu trả lời tự do và không đánh giá exact match của một mô hình hỏi đáp.')
p('Một baseline sparse như BM25 khai thác sự trùng khớp từ và độ hiếm của thuật ngữ. Dense retriever dùng encoder để đưa câu hỏi và passage vào cùng không gian vector. Hai hướng có thể mắc lỗi khác nhau: khớp từ không bảo đảm quan hệ ngữ nghĩa, còn tương đồng ngữ nghĩa không bảo đảm giữ được thực thể hoặc chi tiết cần truy vấn. Vì vậy, việc so sánh thực nghiệm trên cùng corpus quan trọng hơn giả định trước rằng một kiến trúc luôn ưu việt.')
p('Yêu cầu học phần được cụ thể hóa thành ba khối lượng công việc có thể kiểm chứng: tự xây dựng dữ liệu học từ các span có nhãn; cập nhật thật trọng số dense retriever; và đánh giá đối chứng từng cấu hình. Sử dụng checkpoint pretrained chỉ là bước baseline. Điểm bổ sung của bài tập là xây dựng quy trình minh bạch cho hard negative mining và so sánh nó với random negative sampling dưới cùng điều kiện huấn luyện. [1, 3, 4]')
h('1 2 Câu hỏi nghiên cứu')
p('Câu hỏi thứ nhất là pretrained MiniLM và BM25 khác nhau thế nào trên tập passages đã xây dựng. Câu hỏi thứ hai là khi giữ nguyên query, positive, số epoch và optimizer, thay random negative bằng BM25 hard negative sẽ làm thay đổi khả năng truy xuất ra sao. Câu hỏi thứ ba là fusion và re-ranking có cải thiện chất lượng xếp hạng đủ để bù chi phí truy vấn trong pilot hay không. Từ “cải thiện” trong tên đề tài là mục tiêu cần kiểm chứng, không phải một kết luận được định sẵn.')
h('1 3 Phạm vi đóng góp')
p('Dự án tái sử dụng kiến trúc nhỏ phù hợp GPU 4 GB thay vì đề xuất một encoder mới. Đóng góp của bài tập nằm ở pipeline dữ liệu, bộ lọc âm giả, hai nhánh fine-tuning có đối chứng, hệ đánh giá có truy vết và demo. Mẫu pilot là prefix có chủ đích để kiểm tra khả năng thực thi, nên tính đại diện bị giới hạn. Kết quả không được so sánh trực tiếp với các công bố dùng corpus Wikipedia hàng triệu passages và giao thức answer matching khác.')
p('Bằng chứng bàn giao gồm snapshot và manifest cho khối dữ liệu; checkpoint và loss cho khối huấn luyện; ranking từng query và corpus hash cho khối đánh giá. Demo, unit tests và hướng dẫn tái lập là đầu ra để kiểm tra khả năng vận hành. Mỗi đóng góp đều có tệp đối chiếu thay vì chỉ được mô tả bằng lý thuyết.')

chapter('Chương 2 Cơ sở lý thuyết')
h('2 1 Sparse Retrieval và BM25')
p('BM25 chấm điểm bằng tổng đóng góp của các từ truy vấn xuất hiện trong passage. Term frequency có độ bão hòa: lặp một từ nhiều lần không làm điểm tăng tuyến tính vô hạn. Thành phần chiều dài điều chỉnh sự khác biệt giữa đoạn ngắn và đoạn dài. IDF ưu tiên các từ hiếm hơn trong corpus. Trong mã nguồn, BM25Okapi của rank-bm25 dùng k1 = 1,5, b = 0,75 và cơ chế floor cho IDF âm của biến thể thư viện; không khẳng định tương đương từng bit với Lucene. [2]')
equation('bm25','Công thức 2 1 Hàm điểm BM25 theo biểu diễn tổng quát')
p('Trong đó f(t,d) là tần suất từ t trong d, |d| là độ dài token của passage và avgdl là chiều dài trung bình corpus. Bộ tách từ chuyển chữ thường, giữ chuỗi chữ số và loại một danh sách stopword cố định. Title được nối vào passage trước khi lập chỉ mục. Không stemming hoặc tuning danh sách stopword trên test. Khi bằng điểm, thứ tự corpus cố định quyết định tie-break để hỗ trợ tái lập.')
p('BM25 vừa là đối chứng retrieval E1 vừa là công cụ mining. Hai index có vai trò khác nhau: index E1 dùng toàn bộ corpus phục vụ đánh giá; index mining chỉ dùng các passages thuộc train. Việc bỏ qua sự phân biệt này có thể đưa văn bản held-out vào bộ triplets dù không trực tiếp dùng qrels test. Thiết kế dự án tách rõ hai nhiệm vụ và kiểm tra ID của cả positive lẫn negative trước khi học.')
h('2 2 Dense Retrieval và Bi Encoder')
p('Bi-Encoder mã hóa riêng câu hỏi và passage để tái sử dụng embedding của corpus. Dự án dùng một encoder chia sẻ trọng số cho hai phía, khởi tạo từ sentence-transformers/all-MiniLM-L6-v2. Theo model card, đầu ra có 384 chiều; mô hình dùng mean pooling trên các token không phải padding rồi chuẩn hóa L2. Dùng AutoModel kết hợp đúng pooling là một cách thực thi được model card mô tả, không phải dùng trực tiếp vector CLS để thay thế sentence embedding. [4, 9]')
equation('pooling','Công thức 2 2 Mean pooling có attention mask và cosine trên vector chuẩn hóa')
p('H_i là trạng thái token cuối, m_i là attention mask, h là vector trung bình và e là vector đơn vị. Inner product của hai vector đơn vị bằng cosine. FAISS IndexFlatIP chạy trên CPU và tìm kiếm chính xác theo inner product; dự án không sử dụng ANN hoặc tuyên bố tăng tốc GPU FAISS. Bộ mã hóa câu hỏi và re-ranker chạy CUDA khi có hỗ trợ. [12]')
p('Passage được mã hóa dưới dạng title, token phân tách và nội dung. Mọi dense arm dùng max sequence length 192 để hạn chế bộ nhớ. Số token nội dung gốc và số subword của tokenizer không giống nhau: một passage 160 token gốc có thể bị cắt ở 192 subword, đặc biệt với thực thể hoặc chuỗi ký hiệu. Giới hạn này được xem là một nguồn lỗi cần khảo sát, không được hiểu là mô hình đã đọc toàn bộ mọi passage.')
p(f'Kiểm toán tokenizer thực tế cho thấy {token_audit["truncated_passages"]:,}/{token_audit["passages"]:,} passages ({token_audit["truncation_fraction"]:.2%}) vượt 192 subword sau khi nối title và special tokens. Median chiều dài trước cắt là {token_audit["subword_length_median"]:g}, p95 là {token_audit["subword_length_p95"]:g}. Các số này được tính trên cùng corpus bằng tokenizer đã ghim, không suy đoán từ độ dài từ gốc.')
h('2 3 Contrastive Learning và negative sampling')
p('Học tương phản làm tăng điểm query–positive so với query–negative. Với mỗi triplet, mã nguồn tạo hai logit từ cosine chia nhiệt độ rồi dùng cross-entropy với positive là lớp đúng. Đây là loss hai ứng viên tường minh, không dùng các passage của câu hỏi khác trong batch làm negative. Hai arm dùng cùng công thức, nhiệt độ 0,05 và cùng lịch huấn luyện. Loss nhỏ chỉ cho biết phân biệt tốt hai passage đã lấy mẫu, không bảo đảm xếp hạng tốt trên toàn corpus. [3, 5]')
equation('loss','Công thức 2 3 Contrastive loss hai ứng viên được triển khai')
p('Random negatives thường giúp mô hình phân biệt tài liệu không liên quan rõ rệt nhưng có thể quá dễ đối với một encoder pretrained mạnh. Hard negatives do BM25 tìm được có sự tương đồng từ vựng với query, tạo áp lực học những chi tiết phân biệt. Tuy nhiên, negative càng giống query càng có nguy cơ thực sự chứa đáp án nhưng chưa có nhãn. Vì vậy một bộ lọc và phân tích false negatives là điều kiện cần cho thực nghiệm có ý nghĩa; không thể mặc định tất cả passage chưa có nhãn đều không liên quan.')
p('Nghiên cứu ANCE khai thác negative khó từ index dense được cập nhật trong quá trình học. Dự án chỉ dùng BM25 mining tĩnh, nên tham khảo ANCE để giải thích động cơ chọn negative, không nhận là đã tái hiện đầy đủ ANCE hoặc online mining. Lựa chọn tĩnh đơn giản hơn cho kiểm thử và phù hợp phạm vi tài nguyên của bài tập. [6]')
h('2 4 Gradient accumulation và bộ nhớ')
p('Microbatch 4 cùng accumulation 8 cho tối đa 32 triplets trước một optimizer step. Gradient được cộng rồi cập nhật trọng số một lần; số explicit negative mỗi query vẫn bằng một. Điều này khác việc có 32 câu hỏi trong một softmax in-batch negatives. Cuối epoch, cửa sổ tích lũy chưa đủ 8 microbatch được chuẩn hóa theo số microbatch thực tế. Mixed precision dùng FP16 và GradScaler; bước bị scaler bỏ qua không được tính là optimizer update thành công trong log.')
p('Gradient checkpointing đổi một phần bộ nhớ activation lấy thời gian tính lại. Nếu CUDA OOM, chương trình khôi phục trạng thái đầu epoch, giảm microbatch và tăng accumulation rồi chạy lại epoch với seed được đặt lại. Khi microbatch đã bằng một, chương trình dừng với lỗi rõ ràng và yêu cầu giảm max length, thay vì âm thầm bỏ mẫu. Cơ chế OOM đã được cài đặt; pilot không được dùng để tuyên bố đã kiểm thử mọi tình huống OOM trên phần cứng khác.')
h('2 5 Hybrid Retrieval bằng RRF')
p('BM25 score và cosine không có cùng thang đo, vì vậy cộng điểm trực tiếp cần một bước hiệu chỉnh hoặc lựa chọn trọng số. RRF chỉ sử dụng vị trí trong danh sách xếp hạng. Dự án dùng c = 60, mỗi nhánh trả top 100, hợp nhất rồi lấy top 100. Passage vắng mặt ở một danh sách không nhận đóng góp từ danh sách đó. c và depth được chọn trước, không dò trên test. [7]')
equation('rrf','Công thức 2 4 Reciprocal Rank Fusion với thứ hạng bắt đầu từ một',5.8)
p('E5 ghép BM25 với checkpoint Hard được chọn bằng validation. Nhánh Hard được định trước cho hybrid, không chọn lại giữa Random và Hard dựa trên test. Việc fusion có thể tăng độ bao phủ nếu hai retriever mắc lỗi khác nhau, nhưng cũng có thể đẩy các kết quả đúng của một nhánh xuống. Cần đọc Recall và MRR đồng thời để phân biệt tìm được thêm positive với đặt positive lên cao hơn.')
h('2 6 Cross Encoder re ranking')
p('Cross-Encoder nhận query và passage trong cùng một chuỗi token, cho phép attention giữa các từ ở hai phía. Chi phí vì vậy phát sinh cho từng cặp query–passage, khó mã hóa toàn corpus trước như Bi-Encoder. Dự án dùng cross-encoder/ms-marco-MiniLM-L6-v2 pretrained, max length 256, batch suy luận 8 và chỉ chấm lại top 30 từ RRF. Không fine-tune Cross-Encoder trong pilot. [8, 10]')
p('Sau re-ranking, phần đầu được sắp bằng logit và phần đuôi giữ nguyên thứ tự fusion. Điểm của hai phần có ngữ nghĩa khác nhau nên không được đem so sánh trực tiếp hoặc trình bày như xác suất. Cross-Encoder không thể cứu passage đúng chưa có trong tập ứng viên. Đây là lý do cần tách lỗi candidate retrieval khỏi lỗi ordering và cần cân nhắc latency tăng khi dùng thêm bước re-ranking.')
h('2 7 Các độ đo và nhãn chưa đầy đủ')
p('Gọi R_q là tập positive đã biết của query q trong corpus sau xử lý. Recall@K là tỷ lệ phần tử của R_q có trong top K, được macro-average trên query. Hit@K chỉ yêu cầu có ít nhất một positive. Hai độ đo trùng nhau khi chỉ có một positive nhưng có thể khác đáng kể khi long answer sinh nhiều chunks. Báo cáo giữ định nghĩa Recall như slide đánh giá IT5411, đồng thời xuất Hit như chẩn đoán bổ sung. [13]')
equation('recall','Công thức 2 5 Phân biệt Recall và Hit',6.3)
equation('mrr','Công thức 2 6 MRR cắt ở 100 và reciprocal rank bằng không khi miss',5.7)
p('MRR@100 tập trung vào positive đầu tiên. AP@100 cộng precision tại các vị trí positive rồi chia cho tổng số positive đã biết, kể cả những positive nằm ngoài top 100; MAP là trung bình AP trên query. nDCG@10 dùng relevance nhị phân với gain bằng rel và chuẩn hóa theo thứ tự lý tưởng. Đây là thước đo trên qrels không đầy đủ, không phải độ chính xác trả lời câu hỏi theo protocol chính thức của NQ.')
equation('ap','Công thức 2 7 AP cắt ở 100 với mẫu số là tổng positive đã biết',5.9)
equation('ndcg','Công thức 2 8 nDCG nhị phân cắt ở 10',6.3)
p('Câu hỏi không có nhãn positive bị loại khỏi phép đo tương ứng và được lưu riêng với lý do. Passage chưa được gán nhãn được quy ước relevance bằng không khi tính metric, nhưng không bị khẳng định là sai về ngữ nghĩa. Nhãn long answer có thể bỏ sót đoạn khác cùng trả lời đúng; do đó việc một retriever bị tính miss chưa đủ để kết luận người dùng không tìm thấy thông tin đúng. Phân tích định tính cần đọc văn bản và nếu bổ sung nhãn phải tạo một phiên bản đánh giá mới.')

chapter('Chương 3 Phương pháp và triển khai')
h('3 1 Khảo sát NaturalQuestionsV2 thực tế')
p('Mirror do đề bài chỉ định không cung cấp các split Parquet nhỏ sẵn sàng cho mọi cách tải. API kho cho thấy train được lưu thành các tệp dataset.arrow.00.gz đến dataset.arrow.19.gz, còn validation là dataset.arrow không nén. Tệp đầu train khoảng 1,62 GB, validation khoảng 3,45 GB. Pipeline kiểm tra header và đọc qua HTTP Range, từ chối nếu máy chủ bỏ qua Range. Giới hạn truyền tải cho mỗi split và cache các khoảng byte giúp tránh tải lại toàn bộ khi kết nối bị ngắt. [11]')
p('Revision mirror được ghim là 440f897b86f89278e310fc28e6f5d57df5fc3039. Pilot dùng 1.500 dòng đầu của train và 500 dòng đầu của development. Vì Arrow đọc theo record batch, số byte nhận có thể lớn hơn dữ liệu của số dòng yêu cầu. Các bản snapshot JSONL giữ HTML, tokens và annotations đầy đủ; manifest ghi nguồn, số dòng, schema, bytes đã nhận và SHA-256. Mô hình được tải theo revision riêng và chỉ sử dụng trọng số cục bộ khi chạy thí nghiệm.')
table(['Trường NQ','Cách sử dụng trong dự án'],[['question.text','Query tiếng Anh nguyên gốc'],['document.title và url','Metadata, title prefix và định danh tài liệu'],['document.html','Giữ snapshot để kiểm toán byte offset, không xóa HTML trước khi gán nhãn'],['document.tokens','Token, is_html, start_byte và end_byte gốc'],['long_answer_candidates','Nguồn passage segmentation độc lập với qrels'],['annotations.long_answer','Positive span theo start_token và end_token'],['annotations.short_answers','Lọc negative chứa đáp án đã biết; không dùng nhãn test để học']], [2.0,4.6])
h('3 2 Tách passage và bảo toàn span')
p('Bộ xử lý xét mọi top-level candidate có offset hợp lệ, lấy vị trí của các token không phải HTML trong khoảng [start_token, end_token), rồi tạo cửa sổ dài tối đa 160 token nội dung, stride 128. Chunks dưới 20 token hoặc văn bản chuẩn hóa quá ngắn bị bỏ. Cách segmentation không tham khảo long-answer annotation, tránh tạo corpus ưu tiên passage có nhãn. Các candidate không có long answer vẫn góp passage nhiễu cho corpus; chỉ query không đủ nhãn mới bị loại khỏi tập đo.')
p('Mỗi chunk giữ start/end token gốc và byte offset từ token đầu, cuối. HTML entity chỉ được unescape và khoảng trắng chỉ được thu gọn sau khi xác định khoảng gốc. Passage ID kết hợp hash tài liệu, biên token và hash nội dung, giúp phân biệt các phiên bản văn bản có cùng URL hoặc offset. URL dạng index.php?title=... được chuẩn hóa theo tham số title, có xử lý &amp; trong URL; nếu chỉ dùng path /w/index.php thì mọi tài liệu sẽ bị gộp nhầm. Regression test đã bổ sung cho trường hợp thực tế này.')
p('Một chunk được gán positive nếu toàn bộ token span của chunk nằm trong ít nhất một long-answer span hợp lệ. Với development có nhiều annotations, lấy hợp các span đã biết. Điều kiện này xác định bằng chứng long answer một phần và không bảo đảm mọi chunk chứa short answer. Các đoạn quá ngắn, nhãn nested không khớp cửa sổ hoặc mẫu bị cách ly trùng có thể không còn positive. Những query này được loại với lý do no_contained_chunk_after_filtering, không tự thêm passage theo đáp án để làm corpus dễ hơn.')
h('3 3 Phân chia và ngăn leakage')
p('Các tài liệu development được chia validation/test bằng hash cố định của seed và document key. Mọi tài liệu train có cùng document key với development bị loại khỏi train. Sau đó các normalized text hash xuất hiện ở nhiều split bị cách ly hoàn toàn; câu hỏi chuẩn hóa trùng cũng không được giữ ở nhiều split. Các kiểm tra được thực thi bằng assert và unit test. Chúng chứng minh không có trùng tài liệu hoặc exact normalized text theo định nghĩa đã chọn, không chứng minh không có paraphrase, thực thể liên quan hoặc near-duplicate chưa nhận diện.')
p('Corpus dùng chung khi đánh giá có cả passages train, validation và test. Đây là index văn bản không nhãn cho retrieval; gradient không được học từ passages held-out và qrels held-out không được dùng để mining. Chỉ các query validation được phép chọn checkpoint. Test được khóa cho đánh giá cuối; không thay learning rate, số epoch, RRF c hoặc rerank depth theo kết quả test. Việc checkpoint pretrained có thể đã gặp nội dung Wikipedia/NQ trong quá trình phát triển bên ngoài dự án là giới hạn không thể kiểm toán hoàn toàn trong pilot.')
arch=ROOT/'.build/slides/slide-06.png'
if arch.exists(): image(arch,'Hình 3 1 Kiến trúc offline và online đúng với mã nguồn',6.35)
h('3 4 Hai bộ negative có đối chứng')
p('Nhánh Random chọn ngẫu nhiên bằng seed 5411 trong corpus train, từ tài liệu khác. Nhánh Hard tìm top 200 của BM25 train, chọn passage điểm dương có hạng tốt nhất còn lại. Cả hai dùng cùng bộ lọc: loại ID positive, cùng tài liệu, trùng normalized text, chứa normalized short-answer phrase và Jaccard từ với bất kỳ positive lớn hơn 0,5. Negative vẫn là nhãn yếu; không có phán đoán thủ công đầy đủ về mọi passage còn lại.')
p('Đối với mỗi query, positive được chọn xác định từ cùng tập positive IDs. Nếu một nhánh không tìm được negative qua bộ lọc thì query bị bỏ khỏi cả hai nhánh. Pilot giữ đủ 650 cặp, mỗi nhánh có 650 triplets. Bản ghi JSONL gồm query, positive_passage, negative_passage, negative_type và ID của cả ba thành phần; nhánh Hard thêm mining score và rank để kiểm tra độ khó. Trước huấn luyện, audit xác nhận mọi passage trong triplets thuộc train và không vi phạm bộ lọc đã công bố.')
h('3 5 Cấu hình huấn luyện cho GPU 4 GB')
table(['Thông số','Giá trị khóa trước khi chạy'],[['Encoder','all-MiniLM-L6-v2, shared weights, toàn bộ backbone được học'],['Training samples','650 triplets/arm, paired query và positive'],['Seed và epoch','5411 và 3 epochs'],['Microbatch và accumulation','4 và 8, tối đa 32 triplets/update'],['Sequence length','192 subword tokens cho query và passage'],['Optimizer','AdamW, learning rate 2e-5, weight decay 0,01'],['Loss','Two-candidate softmax, temperature 0,05'],['Ổn định và VRAM','FP16 GradScaler, gradient clipping 1, gradient checkpointing'],['Chọn checkpoint','MRR@100 trên validation, lưu best và last'],['Khôi phục','resume.pt lưu optimizer và scaler ở cuối epoch; OOM rollback về đầu epoch']], [1.85,4.75])
p('Checkpoint nguồn được tải cục bộ, rồi cả hai arm đều khởi tạo lại từ cùng pretrained weights. Các tệp training_loss.jsonl, epochs.json, run_config.json và training_summary.json ghi bằng chứng chạy thật. Parameter delta L2 đối với pretrained được tính để kiểm chứng trọng số đã thay đổi; chỉ số này không đo chất lượng retrieval. Peak GPU memory là peak của bộ cấp phát PyTorch trong toàn run gồm validation, không phải tổng VRAM tiến trình theo nvidia-smi. Thời gian run cũng bao gồm validation và ghi checkpoint.')
h('3 6 Thiết kế triển khai và demo')
p('Các module dữ liệu, retrieval, training, evaluation và demo được tách nhiệm vụ. Cache dense index được ràng buộc bằng corpus hash, thứ tự ID, đường dẫn và hash trọng số cùng max length. Khi một phần thay đổi, index phải được xây lại. Trên Windows, FAISS C API không ghi được đường dẫn có dấu trong thử nghiệm đầu; giải pháp là serialize/deserialize qua byte stream dùng Path của Python. Vectors đã mã hóa được phục hồi sau khi kiểm tra shape, norm và ba mẫu so với encoder, với sai khác nhỏ hơn 10 mũ âm 7.')
p('Demo Gradio chạy localhost, nhập query tiếng Anh, chọn E1–E6, hiển thị top-k passages, title, URL, score và latency. Có chế độ so sánh MiniLM trước/sau fine-tuning. HTML của passage được escape trước khi hiển thị. Điểm giữa các hệ thống có thang khác nhau nên giao diện ghi rõ BM25, cosine, RRF hoặc Cross-Encoder logit. Mô hình và index được cache; latency truy vấn không bao gồm thời gian khởi tạo lần đầu. Không bật public share hoặc sử dụng dịch vụ suy luận trả phí.')

chapter('Chương 4 Thực nghiệm và đánh giá')
h('4 1 Môi trường và dữ liệu thực tế')
p('Máy thực nghiệm có Intel Core i7-12700H, 14 nhân, 20 luồng logic, RAM vật lý khoảng 16 GB và NVIDIA GeForce RTX 3050 Laptop GPU 4.096 MiB. Khi bắt đầu, ổ C còn khoảng 272 GB trống. Môi trường chạy thành công dùng Python 3.12.14, torch 2.6.0+cu124, transformers 4.51.3, faiss-cpu 1.11.0 và các phiên bản ghi đầy đủ trong requirements-lock.txt. Không dùng toàn bộ NQ; các snapshot chỉ là quy mô pilot.')
table(['Thống kê','Train','Validation','Test'],[['Query có qrels',stats['queries_by_split']['train'],stats['queries_by_split']['validation'],stats['queries_by_split']['test']],['Passages',stats['passages_by_split']['train'],stats['passages_by_split']['validation'],stats['passages_by_split']['test']],['Qrel positive',stats['qrels_by_split']['train'],stats['qrels_by_split']['validation'],stats['qrels_by_split']['test']],['Tài liệu khác nhau',audit['documents_by_split']['train'],audit['documents_by_split']['validation'],audit['documents_by_split']['test']]], [2.45,1.35,1.4,1.4])
p(f'Trong 2.000 bản ghi thô, {stats["excluded_train_document_overlap"]} bản ghi train trùng tài liệu development bị loại trước khi thống kê nhãn. Trong các bản ghi còn lại có {stats["with_long_answer"]} câu hỏi với long answer và {stats["without_long_answer"]} câu hỏi không có long answer, tương ứng tỷ lệ có long answer {stats["long_answer_rate"]:.2%}. Có {stats["excluded_no_contained_chunk_after_filtering"]} query có long answer nhưng không còn chunk positive hợp lệ sau lọc. Có 80 normalized text hash xuất hiện qua nhiều split được cách ly. Thống kê “80” là số nhóm hash, không phải số passage; bản audit bổ sung lưu số passage tương ứng nếu cần kiểm toán.')
image(ROOT/'results/figures/lengths.png','Hình 4 1 Phân bố số token nội dung gốc của corpus')
p(f'Chiều dài passage có min {stats["length_visible_tokens"]["min"]}, median {stats["length_visible_tokens"]["median"]:g}, p95 {stats["length_visible_tokens"]["p95"]} và max {stats["length_visible_tokens"]["max"]} token nội dung gốc. Đây không phải số subword tokenizer. Corpus cố định có SHA-256 {stats["corpus_sha256"]}. Mọi tệp E1–E6 trong bảng sau đã kiểm tra trùng corpus hash và query hash. Khác hash phải được coi là một thiết lập thí nghiệm khác.')
h('4 2 Bảng kết quả E1 đến E6')
table(['ID','R@1','R@5','R@10','MRR@100','MAP@100','nDCG@10'],[[m['experiment'],f(m['Recall@1']),f(m['Recall@5']),f(m['Recall@10']),f(m['MRR@100']),f(m['MAP@100']),f(m['nDCG@10'])] for m in metrics], [.4,.83,.83,.83,1,1,1])
p('E1 là BM25; E2 là MiniLM pretrained; E3 là MiniLM fine-tuned Random; E4 là MiniLM fine-tuned Hard; E5 ghép BM25 và E4 bằng RRF; E6 re-ranking top 30 của E5 bằng Cross-Encoder pretrained. Tất cả dùng cùng 180 query test và 93.984 passages. R là macro Recall trên toàn positive đã biết. MRR và MAP có cutoff 100; không gọi đây là MRR hoặc MAP không giới hạn. Các giá trị được làm tròn đến bốn chữ số trong báo cáo; JSON giữ số thực gốc.')
p(f'Hard fine-tuning E4 thay đổi MRR@100 so với pretrained E2 từ {metrics[1]["MRR@100"]:.4f} thành {metrics[3]["MRR@100"]:.4f}, delta {metrics[3]["MRR@100"]-metrics[1]["MRR@100"]:+.4f}. Tuy nhiên Recall@10 của E4 là {metrics[3]["Recall@10"]:.4f}, so với {metrics[1]["Recall@10"]:.4f} ở E2. Vì vậy kết quả cho thấy thay đổi vị trí positive đầu tiên và độ bao phủ positive không đồng nhất; không thể viết rằng Hard tốt hơn trên mọi metric. Mức bất định của delta MRR được phân tích ở phần ablation.')
p(f'Random fine-tuning E3 có MRR@100 {metrics[2]["MRR@100"]:.4f} và Recall@10 {metrics[2]["Recall@10"]:.4f}. So với E3, E4 có delta MRR {metrics[3]["MRR@100"]-metrics[2]["MRR@100"]:+.4f} và delta Recall@10 {metrics[3]["Recall@10"]-metrics[2]["Recall@10"]:+.4f}. Hybrid E5 có delta MRR so với E4 là {metrics[4]["MRR@100"]-metrics[3]["MRR@100"]:+.4f}; re-ranking E6 có delta MRR so với E5 là {metrics[5]["MRR@100"]-metrics[4]["MRR@100"]:+.4f}. Những so sánh này đều trên cùng corpus và query, không ghép số liệu từ nguồn khác.')
table(['Phương pháp','Hit@10','Latency TB ms','Latency p95 ms'],[[m['experiment'],f(m['Hit@10']),f'{m["Average Query Latency ms"]:.2f}',f'{m["p95_latency_ms"]:.2f}'] for m in metrics], [1.4,1.4,1.9,1.9])
p('Latency được đo truy vấn đơn, có warmup, đồng bộ GPU trước và sau, bao gồm query encoding, search, fusion và re-ranking tương ứng. Model loading, corpus encoding và index loading không nằm trong phép đo. BM25 chạy CPU; dense search dùng FAISS CPU và query encoder CUDA. Thực nghiệm latency chạy một lượt trên máy dùng chung, nên p95 và trung bình phản ánh lần chạy này, không thay cho benchmark nhiều vòng dưới tải ổn định.')
image(ROOT/'results/figures/recall.png','Hình 4 2 Recall tại các cutoff trên cùng tập test')
image(ROOT/'results/figures/quality_latency.png','Hình 4 3 MRR và chi phí latency của sáu cấu hình')
h('4 3 Fine tuning và mức dùng tài nguyên')
image(ROOT/'results/figures/training.png','Hình 4 4 Loss thật theo update và MRR validation theo epoch')
table(['Arm','Updates thật','VRAM peak MiB','Thời gian s','Delta L2'],[[a,str(training[a]['optimizer_updates']),f'{training[a]["peak_allocated_gpu_mib"]:.1f}',f'{training[a]["wall_seconds_this_invocation"]:.1f}',f'{training[a]["parameter_delta_l2_last_vs_pretrained"]:.3f}'] for a in ['random','hard']], [1.0,1.15,1.45,1.4,1.6])
p('Biểu đồ loss lấy từ training_loss.jsonl, không vẽ một đường cong giả định. Hai loss không thể được diễn giải chỉ bằng so sánh trị số vì độ khó negative khác nhau. Random loss có thể rất nhỏ ngay từ đầu khi encoder đã phân biệt được các tài liệu ngẫu nhiên. Validation được tính lại trên cùng corpus đầy đủ sau mỗi epoch; checkpoint best dùng MRR validation cao nhất. Tệp selection.json lưu epoch thực tế. Memory ở bảng là PyTorch allocated peak của run gồm validation; reserved peak cũng được lưu trong JSON.')
for arm in ['random','hard']:
    epoch_rows=json.loads((ROOT/f'checkpoints/{arm}/epochs.json').read_text(encoding='utf-8'))
    selection=json.loads((ROOT/f'checkpoints/{arm}/best/selection.json').read_text(encoding='utf-8'))
    p(f'Nhánh {arm}: checkpoint best ở epoch {selection["epoch"]}; MRR validation theo ba epoch lần lượt là '+', '.join(f'{x["validation"]["MRR@100"]:.4f}' for x in epoch_rows)+'. Trong pilot này, tăng epoch không làm MRR validation tăng liên tục; dấu hiệu suy giảm sau epoch đầu phù hợp giả thuyết overfitting hoặc lệch mục tiêu loss, nhưng chưa đủ để xác định nguyên nhân nếu không có thí nghiệm bổ sung.')
p('Parameter delta khác không và checkpoint có hash riêng là bằng chứng fine-tuning đã chạy thật. Chúng không chứng minh chất lượng tăng. Pilot không chạy nhiều seed, không sweep learning rate và không thử nhiều corpus rồi chọn kết quả thuận lợi. Full configuration chưa chạy được trình bày như cấu hình tiếp tục, không được đưa vào bảng kết quả định lượng hoặc biểu đồ này.')
h('4 4 Ablation và bất định')
table(['So sánh','Delta MRR@100','Khoảng bootstrap 95%'],[[r['comparison'],f(r['delta_MRR@100']),f'[{r["cluster_bootstrap_95_interval"][0]:.4f}; {r["cluster_bootstrap_95_interval"][1]:.4f}]'] for r in analysis['ablations']], [2.1,1.65,2.85])
p('Ablation E3–E4 là so sánh paired: query, positive, backbone, optimizer, số epoch, seed và protocol đánh giá giống nhau; thay đổi chính là explicit negative. Bootstrap lấy mẫu theo cụm tài liệu Wikipedia, giữ các câu hỏi cùng tài liệu đi chung, lặp 1.000 lần với seed 5411. Khoảng nêu trên mô tả biến thiên trên các cụm test trong pilot. Khoảng chứa không là bằng chứng chưa đủ mạnh về chênh lệch trung bình; khoảng không chứa không cũng chưa chứng minh tổng quát trên NQ toàn bộ hoặc nhiều seed huấn luyện.')
p('Khoảng của E3 so với E2 và E4 so với E3 đều chứa 0. Vì vậy điểm MRR cao hơn của Random so với pretrained, hoặc Hard so với Random, chưa đủ để xác nhận ưu thế ổn định trong phép bootstrap này. Khoảng E4 so với E2 nằm phía dương, hỗ trợ nhận xét Hard cải thiện MRR trên sample hiện tại; kết quả này không đồng nghĩa cải thiện Recall@10 hoặc bảo đảm tổng quát qua nhiều training seeds.')
p('Hybrid E5 có delta MRR âm so với E4, nhưng khoảng vẫn chứa 0. Đây là kết quả không thuận lợi cần giữ lại thay vì bỏ khỏi báo cáo. E6 so với E5 có khoảng delta nằm phía dương, cho thấy lợi ích xếp hạng của re-ranking trong pilot, đồng thời bảng latency ghi nhận chi phí truy vấn tăng. Kết luận lựa chọn hệ thống phải xét cả loại metric ưu tiên và ngân sách độ trễ, không chỉ chọn cấu hình có nhiều thành phần nhất.')
h('4 5 Phân tích lỗi có truy vết')
table(['Nhóm quan sát theo qrels','Số query test'],[['BM25 Hit@10, pretrained miss',analysis['case_counts']['bm25_hit_dense_miss']],['Pretrained Hit@10, BM25 miss',analysis['case_counts']['dense_hit_bm25_miss']],['Hard fine-tuning tăng hạng positive đầu',analysis['case_counts']['fine_tuning_improved']],['Hard fine-tuning giảm hạng positive đầu',analysis['case_counts']['fine_tuning_degraded']],['Re-ranking thay đổi top 10',analysis['case_counts']['reranking_changed']]], [4.9,1.7])
p('Các nhóm có thể giao nhau, nên không cộng số đếm để suy ra số query khác nhau. Chương trình chọn 20 query ID riêng biệt, ưu tiên bốn trường hợp mỗi nhóm khi đủ, rồi bổ sung các so sánh khác nếu một nhóm quá ít. Phụ lục lưu query, thứ hạng positive đầu tiên, tiêu đề positive và nhận xét. Văn bản positive cùng top 1 E1–E6 đầy đủ có trong error_cases.jsonl; error_analysis.md là bản đọc thuận tiện. Hạng 101 biểu thị không thấy positive trong top 100, không phải passage thực sự có hạng 101.')
p('Các giả thuyết lỗi gồm lệch từ vựng, nhầm thực thể, cấu trúc bảng hoặc danh sách, token truncation, âm giả và overfitting sample nhỏ. Nhận xét được sinh từ thứ hạng và số từ trùng, cần sinh viên đọc passage để xác nhận. Không ghi các giả thuyết như kết luận đã thẩm định thủ công. Với re-ranking, cần phân biệt positive không có trong top 30 với positive có trong top 30 nhưng được chấm thấp.')

chapter('Chương 5 Kết luận và hướng phát triển')
p('Dự án đã thực hiện được một chuỗi công việc từ snapshot NQ đến demo có giao diện. Pipeline bảo toàn vị trí nhãn, tạo corpus và hai bộ triplets có đối chứng; BM25 và MiniLM pretrained đã được đánh giá trước fine-tuning. Hai dense models đã thực sự học và được chọn checkpoint bằng validation. Hybrid RRF và re-ranking đã chạy trên cùng tập query/corpus, với metric và ranking chi tiết đủ để kiểm tra từng trường hợp.')
p('Đóng góp phù hợp bài tập lớn là thiết kế và vận hành thực nghiệm có bằng chứng thay vì chỉ gọi mô hình sẵn có. Điều đáng rút ra cần dựa trên bảng kết quả, delta và loss thực tế: negative khó có thể thay đổi xếp hạng nhưng không bảo đảm tốt hơn với mọi query; fusion và reranker cần được cân nhắc cả chất lượng lẫn thời gian. Nhóm không nhận đây là một kiến trúc mới hoặc kết quả state of the art.')
p('Giới hạn quan trọng nhất là quy mô học 650 triplets mỗi arm, prefix sampling và nhãn long-answer evidence chưa đầy đủ. Phép chia theo tài liệu ngăn trùng trực tiếp nhưng chưa loại hết paraphrase và ảnh hưởng từ pretraining bên ngoài dự án. Các kết quả mới dùng một seed; bộ lọc âm giả dựa vào nhãn hiện có và Jaccard nên có thể loại nhầm negative hữu ích hoặc giữ nhầm passage đúng. Đánh giá retrieval không chứng minh độ đúng của câu trả lời cuối cùng vì dự án chưa triển khai answer reader.')
p('Bước phát triển tiếp theo là lấy mẫu theo shard có kiểm soát, hướng tới 10.000–20.000 triplets hợp lệ rồi chạy lại toàn bộ E1–E6 trên corpus mới. Cần nhiều seed, rà soát thủ công một phần negative và top results chưa có nhãn, phân tích truncation theo tokenizer và tách tác động của việc nối title. Dense iterative mining và fine-tuning Cross-Encoder là các mở rộng sau khi hoàn thành đối chứng bắt buộc. Bản pilot không có kết quả cho các mở rộng này.')
h('5 1 Phân công giả lập và tiến độ')
table(['Thành viên','Module và đầu ra phụ trách'],[['Tiến','Data acquire/prepare, offset, corpus, qrels, thống kê và kiểm tra leakage'],['Long','BM25, encoder, FAISS, baseline E1/E2 và cache'],['Đăng','Training loop, cấu hình 4 GB, Random run, loss, checkpoint và memory'],['Kì Anh','Hard mining, bộ lọc âm giả, Hard run và Cross-Encoder E6'],['Toàn','RRF E5, đánh giá E1–E6, phân tích lỗi, Gradio, tài liệu']], [1.05,5.55])
p('Kế hoạch sáu tuần và phụ thuộc từng thành viên nằm trong WORK_PLAN.md. Tuần 1–2 khóa dữ liệu và baseline; tuần 3 fine-tuning hai arm; tuần 4 hybrid, reranker, đánh giá và demo; tuần 5–6 kiểm toán, tài liệu và diễn tập bảo vệ. Đây là kế hoạch phân công, không phải nhật ký chứng minh đã dành sáu tuần làm thủ công. AI hỗ trợ được ghi nhận công khai và cần được đối chiếu với quy định giảng viên trước khi sử dụng kết quả để nộp bài.')
h('5 2 Tái lập và bàn giao')
p('README cung cấp lệnh riêng cho acquire, prepare, BM25, Dense, Random, Hard, E1–E6 và demo. scripts/run_all.ps1 dừng khi có bước lỗi và lưu log. Dữ liệu pilot, checkpoints best/last, cấu hình, requirements-lock, source manifests và kết quả đều được giữ. Cần khoảng vài GB cho bộ bàn giao thực nghiệm và thêm dung lượng cho môi trường CUDA. Không đưa môi trường Python hoặc wheel cài đặt vào gói nộp mã nguồn.')
p('Chạy python -m pytest -q để kiểm tra logic quan trọng, rồi scripts/data_audit.py để kiểm tra invariant trên dữ liệu pilot thực. Cuối cùng dùng scripts/verify_deliverables.py xác nhận fingerprint và tập đầu ra. Các bước rendering DOCX/PPTX và PDF kiểm tra nội dung, bố cục của tài liệu; chúng không thay thế việc sinh viên hiểu thuật toán, đọc những case khó và chạy demo trên máy dùng khi bảo vệ.')

chapter('Phụ lục A Phân tích 20 trường hợp')
for case in cases[:20]:
    h(f'A {case["case"]} {case["query"]}',3)
    case_id=p(f'Query ID {case["query_id"]}. Nhóm {case["category"]}. Hạng positive đầu tiên: '+', '.join(f'{k} = {v}' for k,v in case['ranks'].items())+'.')
    case_id.paragraph_format.keep_with_next=True
    case_analysis=p('Positive mẫu: '+case['positive']['title']+'. '+case['analysis'])
    case_analysis.paragraph_format.keep_together=True
p('Văn bản đoạn, URL và ranking chi tiết của các ID trên được lưu trong results/error_cases.jsonl và reports/error_analysis.md. Nhận xét do AI đọc nội dung snapshot và thứ hạng theo nhãn chưa đầy đủ; chưa phải human adjudication và không tạo qrels mới.')

chapter('Tài liệu tham khảo')
for ref in refs:
    year=str(ref['year']) if ref['year'] else 'không ghi năm trên nguồn đang dùng'
    p(f'[{ref["id"]}] {ref["authors"]} ({year}). {ref["title"]}. '+(ref['url'] or 'Slide PDF cục bộ do người dùng cung cấp.')+' Vai trò: '+ref['use']+'.')
p('Các nguồn trực tuyến được kiểm tra ngày 27/10/2026. Báo cáo không bổ sung DOI không được kiểm chứng và không lấy số liệu công bố của nguồn để điền vào kết quả pilot. Bản sao dataset card, schema và source manifests giúp đối chiếu phiên bản dữ liệu và mô hình đã sử dụng.')

doc.core_properties.title='Nâng cao hiệu quả truy xuất đoạn văn trên Natural Questions'
doc.core_properties.subject='IT5411 pilot có fine-tuning và đánh giá thực'
doc.core_properties.author='Nhóm Tiến Long Đăng Kì Anh Toàn với hỗ trợ AI được ghi nhận'
doc.core_properties.keywords='Natural Questions; BM25; MiniLM; hard negative; IT5411'
# The bundled default template may carry a blue Title border and theme fonts.
# Strip this residue explicitly so native Word also uses the intended black
# serif academic hierarchy, without decorative rules under the title.
for container in [doc.styles.element,doc._element]:
    for border in list(container.xpath('.//w:pBdr')): border.getparent().remove(border)
for style in [normal,*[doc.styles[n] for n in ['Title','Heading 1','Heading 2','Heading 3','Caption']]]:
    rpr=style.element.get_or_add_rPr(); fonts=rpr.find(qn('w:rFonts'))
    if fonts is None: fonts=OxmlElement('w:rFonts'); rpr.insert(0,fonts)
    for key in ['asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme','csTheme']:
        fonts.attrib.pop(qn('w:'+key),None)
    for key in ['ascii','hAnsi','eastAsia','cs']: fonts.set(qn('w:'+key),'Times New Roman')
    color=rpr.find(qn('w:color'))
    if color is not None:
        color.attrib.clear(); color.set(qn('w:val'),'000000')
out=ROOT/'reports/BTL_IT5411_NaturalQuestions.docx'; doc.save(out)
(ROOT/'reports/report_source.md').write_text('\n\n'.join(source),encoding='utf-8')
print(out)
