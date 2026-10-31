"""Content-based AI review of the locked pilot cases, with unchanged qrels.

This is not human adjudication and not a rule to tune on the test set. Expected
queries guard against accidentally attaching pilot comments to another run.
"""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.common import ROOT,read_jsonl,write_jsonl,dump_json,file_hash
reviews=[
('who lives in the blue house in balamory',
 'E1 tìm được chunk có nhãn ở hạng 7, E2 không có trong top 100. Cả hai top 1 đều là phần giới thiệu màu sắc/nhân vật của cùng bài Balamory; positive mẫu là bảng Character–Actor–Job–House. Đây là lỗi phân biệt đoạn trong cùng tài liệu và cấu trúc bảng, không đơn thuần tìm sai chủ đề. Hard đưa positive lên 11, còn re-ranking đưa lên 3, nhưng top 1 vẫn chưa phải positive theo nhãn.'),
('what do the films mean in high castle',
 'Có hai tài liệu gần tên nhau: tiểu thuyết và bản TV. Top 1 E2/E4 nói về newsreel, Juliana và Trudy nên có nội dung sát câu hỏi, nhưng qrel nằm trong phần so sánh truyện và TV ở bài tiểu thuyết. Hard làm hạng nhãn giảm từ 11 xuống 51; RRF đưa lên 1, re-ranking lại đưa xuống 5. Cần thẩm định đoạn newsreel trước khi gọi toàn bộ Dense là trả lời sai.'),
('who played ricky in secret life of the american teenager',
 'Positive trong bài Daren Kagasoff nêu rõ diễn viên đóng Ricky Underwood. E2 ưu tiên bảng tóm tắt tập mùa 3 có Ricky nhưng thiếu quan hệ diễn viên–vai diễn, nên positive ở hạng 33. Hard nâng positive lên 2; Cross-Encoder đưa chính đoạn giới thiệu Daren lên top 1. Đây là ví dụ quan hệ thực thể quan trọng hơn tần suất nhắc tên nhân vật.'),
('why did government sponsored surveys and land acts encourage migration to the west',
 'BM25 top 1 bị các từ government và migration kéo sang di cư Trung Quốc, dù vẫn tìm positive Homestead Acts ở hạng 6. Dense chọn Westward Expansion Trails, nhắc các đạo luật và di cư về phía Tây, có khả năng là bằng chứng thay thế chưa được gán nhãn. Theo qrels, E2 hạng 21 và Hard hạng 40; không thể kết luận đoạn Dense hoàn toàn không liên quan chỉ từ metric.'),
('what events occurred in the fighting at seas and near the great lakes',
 'E2 xác định đúng chủ đề Battle of Lake Erie, trong khi BM25 top 1 là lịch sử địa chất Bắc Mỹ, khớp từ địa lý nhưng lệch sự kiện hải chiến. Positive mô tả trận đánh năm 1813 và kết quả giữa hai hải quân. Hard đẩy positive từ 5 xuống 19; fusion đẩy xuống 40. E6 chỉ chấm top 30 nên không thể đưa positive hạng 40 lên đầu.'),
('what is the largest bill in american money',
 'Từ bill được dùng với nghĩa tiền giấy, trong khi BM25 ưu tiên một đoạn về nguồn tài trợ trong lịch sử dân quyền. Dense chọn đúng bài Large denominations of United States currency nhưng ưu tiên đoạn giao dịch tài chính thay vì đoạn qrel mở đầu. Positive E2 hạng 3, Hard hạng 14; re-ranking đưa trở lại 3. Cần phân biệt mệnh giá từng lưu hành với mệnh giá phát hành trong snapshot, không suy ra đáp án hiện tại từ ranking.'),
('when is the next scandal episode coming out',
 'Đây là câu hỏi phụ thuộc thời điểm. Nhãn nằm trong bảng lịch phát sóng mùa 7 của snapshot, còn E2 top 1 là phần tổng quan số tập. Hard tìm chunk bảng có nhãn ở top 1, nhưng Cross-Encoder ưu tiên bảng tổng quan các mùa và positive thành hạng 7. Kết quả chỉ phản ánh nhãn lịch sử trong corpus, không phải lịch phát sóng mới nhất vào ngày chạy dự án.'),
('where are most nutrients absorbed in the human digestive tract',
 'Positive là đoạn giới thiệu Small intestine. E2 tìm positive hạng 6; Hard hạ xuống 13 và ưu tiên mô tả đường đi thức ăn trong Human digestive system. Một số đoạn top 1 khác nhắc jejunum, ileum hoặc hấp thu chất dinh dưỡng nhưng không cùng ID qrel. Đây là ví dụ nhãn thiếu ở các bài liên quan có thể phạt một passage hữu ích; cần đọc đủ đoạn trước khi gán nhãn bổ sung.'),
('who painted the ceiling of the florence cathedral',
 'Các phương pháp cùng truy xuất Florence Cathedral nhưng dễ lẫn tranh tường, tượng đài với phần trang trí mái vòm. E2 top 1 là giới thiệu các tác phẩm nghệ thuật nói chung; Hard top 1 vẫn là mô tả tranh các condottieri. Tuy nhiên positive về mái vòm được nâng từ hạng 30 lên 3, rồi E6 đưa lên 1. Cải thiện ở đây là chọn đúng phần trong một tài liệu nhiều tác phẩm.'),
('where in the constitution is the concept of federalism established',
 'Positive nói Hiến pháp Hoa Kỳ không định nghĩa federalism trong một mục riêng mà phân bố quyền hạn. E2/E4 top 1 chỉ định nghĩa federalism nói chung; E6 thậm chí ưu tiên Hiến pháp Ấn Độ. Hard cải thiện hạng qrel từ 29 lên 12 nhưng vẫn miss@10. Câu hỏi cần ngữ cảnh pháp hệ và nhận diện mệnh đề phủ định, không chỉ khớp constitution và federalism.'),
('in what part of the digestive tube do you expect the initial digestion of starch',
 'Positive gắn oral mucosa, salivary glands, amylase với chuyển starch thành maltose. Top 1 Dense đã nói giai đoạn tiêu hóa đầu tại miệng nhưng chưa phải chunk có nhãn; Hard chỉ nâng qrel từ 62 lên 49. RRF đưa qrel vào top 30 ở hạng 15 và Cross-Encoder nâng lên 3. Đây là trường hợp fusion mở được tập ứng viên để re-ranking phát huy tác dụng.'),
('when was the first australian prime minister elected',
 'Positive mẫu là bảng nhiệm kỳ thủ tướng có Edmund Barton. Top 1 Dense lại là đoạn phân biệt ngày thành lập liên bang với thời điểm bầu quốc hội, tức vẫn rất liên quan nhưng không cùng qrel. Fine-tuning đưa chunk có nhãn từ hạng 13 lên 2. Cần thẩm định liệu đoạn giải thích có trả lời tốt hơn bảng hay không; tăng metric chưa tự động đồng nghĩa tăng tính đúng của câu trả lời cuối.'),
('when did the philadelphia eagles play in the super bowl last',
 'Qrel là câu ngắn trong Super Bowl XXXIX nói hai đội tái đấu tại Super Bowl LII sau mùa 2017. Hard chuyển trọng tâm sang bài Philadelphia Eagles và phần diễn biến mùa giải, làm qrel từ hạng 21 rơi ngoài top 100. RRF chỉ tìm lại ở hạng 44, ngoài cửa sổ re-ranking. Từ last còn phụ thuộc thời điểm snapshot; đây không phải đánh giá lịch thể thao hiện tại.'),
("when's the last time the philadelphia eagles played the new england patriots",
 'E2 top 1 mô tả diễn biến Eagles–Patriots dưới thời Foles, có thể chứa bằng chứng thay thế cho câu hỏi, còn qrel là câu tái đấu ở bài khác. Hard ưu tiên bảng thông tin đội và làm qrel từ hạng 14 xuống 89. Sau RRF qrel ở 32, chỉ ngoài ngưỡng top 30 hai vị trí nên E6 giữ nguyên hạng. Đây vừa là lỗi định vị đoạn vừa cho thấy giới hạn của nhãn và cutoff.'),
('an american colonist who did not support the fight for independence',
 'Đáp án theo qrel là định nghĩa Loyalists, đối lập với Patriots. Hard tìm đúng bài Loyalist nhưng ưu tiên danh sách tên từng người thay cho đoạn định nghĩa, làm qrel từ hạng 14 xuống 55. RRF loại qrel khỏi top 100 và E6 không cứu được. Truy xuất đúng tiêu đề chưa đủ khi query yêu cầu một khái niệm và quan hệ không ủng hộ độc lập.'),
('who warned europe to stay out of the americas',
 'BM25 top 1 là Honda Fit vì có Europe và Americas, hoàn toàn lệch chủ đề. Dense tìm đúng vùng nội dung Monroe Doctrine/Roosevelt Corollary nhưng ưu tiên đoạn bình luận, trong khi qrel là đoạn mở đầu. Hard làm hạng qrel từ 67 xuống 84. Câu hỏi thiếu ngữ cảnh thời điểm và liên quan hai học thuyết; không được suy ra một đáp án duy nhất chỉ từ tiêu đề đoạn có nhãn.'),
("what's the dog's name on tom and jerry",
 'Trong danh sách nhân vật có nhiều chó: Spike, chó nhỏ không tên và St. Bernard. Qrel mô tả Spike; E4 ưu tiên chó nhỏ không tên giống Spike, còn E6 ưu tiên St. Bernard. Fusion đặt qrel ở 49 nên re-ranking top 30 chỉ đổi các kết quả sai phía trên, không đổi hạng qrel. Việc top 10 thay đổi không đồng nghĩa chất lượng hoặc MRR được cải thiện.'),
('who played daisy duke in the new dukes of hazzard',
 'Dense ưu tiên bảng cast của series gốc với Catherine Bach, còn câu hỏi hướng đến bản phim mới. E6 top 1 là cast phim có Jessica Simpson đóng Daisy Duke, trong khi positive được gán ở đoạn tóm tắt cốt truyện cũng ghi Jessica Simpson. Vì nhãn thiếu, đoạn cast có đáp án không được tính positive; qrel vẫn ở hạng 5 dù re-ranking đã chọn bằng chứng ngữ nghĩa rất rõ.'),
('who turned out to be the mother on how i met your mother',
 'Hard top 1 là lịch sử sản xuất của series, bỏ lỡ chunk giới thiệu nhân vật ngoài top 100. BM25 bổ sung positive nên RRF giữ được ở hạng 26. Cross-Encoder nâng lên top 1 đoạn nêu Tracy McConnell là The Mother. Đây là minh họa rõ cho việc một nhánh bổ sung ứng viên đúng và re-ranking cải thiện thứ tự khi positive nằm trong cửa sổ 30.'),
('what is the first step in the evolution of the eye',
 'Positive mô tả photoreceptor proteins và eyespots, tức giai đoạn chức năng ban đầu. Top 1 Dense nói về diễn giải của Darwin, còn E6 ưu tiên hóa thạch mắt đầu tiên, một nghĩa khác của first. E4 đã có qrel hạng 21 nhưng RRF đẩy xuống 31, vừa ngoài top 30 nên E6 không đổi được hạng. Mở rộng candidate depth là giả thuyết nghiên cứu tiếp theo, phải lựa chọn bằng validation trong run mới.')
]
cases=read_jsonl(ROOT/'results/error_cases.jsonl'); assert len(cases)==len(reviews)==20
record=[]
for case,(query,comment) in zip(cases,reviews):
    assert case['query']==query,(case['case'],case['query'],query)
    case['automatic_rank_analysis']=case['analysis']; case['analysis']=comment
    case['analysis_source']='AI content review of saved excerpts and rankings; no human adjudication or new qrels'
    record.append({'query_id':case['query_id'],'query':query,'comment':comment})
write_jsonl(ROOT/'results/error_cases.jsonl',cases)
dump_json(ROOT/'reports/qualitative_review.json',{'reviewer':'AI assistance, not student/human adjudication',
 'ranking_sha256':{f'E{i}':file_hash(ROOT/f'results/test/E{i}_rankings.jsonl') for i in range(1,7)},'cases':record})
md=['# Phân tích 20 trường hợp trên test pilot','',
 'Nhận xét dựa trên AI đọc nội dung snapshot và ranking E1–E6. Đây không phải human adjudication; không sửa qrels và không dùng để thay hyperparameters của run đã khóa. Hạng 101 nghĩa là miss trong top 100.','']
for c in cases:
    md += [f'## {c["case"]} {c["query"]}',f'Query ID: `{c["query_id"]}` · Nhóm: {c["category"]}',
      'Hạng positive: '+', '.join(f'{k}={v}' for k,v in c['ranks'].items()),c['analysis'],
      '**Positive mẫu** — ['+c['positive']['title']+']('+c['positive']['url']+')\n\n'+c['positive']['text']]
    for e in ['E1','E2','E4','E6']: md += [f'**{e} top 1** — ['+c['top1'][e]['title']+']('+c['top1'][e]['url']+')\n\n'+c['top1'][e]['text']]
    md.append('')
(ROOT/'reports/error_analysis.md').write_text('\n\n'.join(md),encoding='utf-8')
print('Reviewed 20 locked pilot cases; qrels unchanged')
