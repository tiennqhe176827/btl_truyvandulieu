import json,sys
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.common import dump_json
def read(path): return json.loads((ROOT/path).read_text(encoding='utf-8'))
def exists(path): return (ROOT/path).exists()
now=datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat()
states={
 'Dữ liệu xử lý, corpus và relevance labels':exists('data/processed/statistics.json'),
 'BM25 baseline trên validation/test':exists('results/test/E1_metrics.json'),
 'Pretrained MiniLM baseline':exists('results/test/E2_metrics.json'),
 'Fine-tuning Random thật':exists('checkpoints/random/training_summary.json') and read('checkpoints/random/training_summary.json')['status']=='trained',
 'Fine-tuning Hard thật':exists('checkpoints/hard/training_summary.json') and read('checkpoints/hard/training_summary.json')['status']=='trained',
 'So sánh E1–E6 cùng corpus':all(exists(f'results/test/E{i}_metrics.json') for i in range(1,7)),
 'Hybrid và Cross-Encoder re-ranking':all(exists(f'results/test/E{i}_metrics.json') for i in [5,6]),
 'Phân tích ít nhất 20 lỗi và biểu đồ thật':exists('results/analysis_summary.json') and read('results/analysis_summary.json')['selected_cases']>=20,
 'Demo được kiểm thử giao diện và API':exists('results/demo_verification.json'),
 'README và hướng dẫn tái lập':exists('README.md'),
 'Báo cáo DOCX và PDF':exists('reports/BTL_IT5411_NaturalQuestions.docx') and exists('reports/BTL_IT5411_NaturalQuestions.pdf'),
 'PowerPoint và PDF':exists('slides/BTL_IT5411_NaturalQuestions.pptx') and exists('slides/BTL_IT5411_NaturalQuestions.pdf'),
 'Kịch bản và 10 câu hỏi phản biện':exists('slides/DEFENSE_SCRIPT.md'),
 'Mở file, render, kiểm tra và xác minh cuối':exists('results/verification.json') and read('results/verification.json')['status']=='passed'}
lines=['# Trạng thái bàn giao pilot','',f'Cập nhật {now}. Dấu hoàn thành chỉ áp dụng quy mô pilot, không áp dụng full experiment.','']
for name,done in states.items(): lines.append(f'- [{"x" if done else " "}] {name}')
lines+=['','## Chưa hoàn thành ở quy mô đầy đủ','',
 '- Chưa huấn luyện trên 10.000–20.000 triplets hợp lệ; pilot có 650/arm.',
 '- Chưa chạy nhiều training seeds hoặc kiểm toán nhãn/negative thủ công toàn bộ.',
 '- Chưa fine-tune Cross-Encoder; E6 dùng checkpoint pretrained.',
 '- Đường scale-up Google shards đã lập trình nhưng chưa chạy full; không ghép metric của corpus khác với pilot.',
 '- Nhãn là partial long-answer chunk evidence; test nội bộ từ development, không phải official hidden NQ test.',
 '', '## Bằng chứng định lượng','']
if states['So sánh E1–E6 cùng corpus']:
    lines += ['| ID | Recall@10 | MRR@100 | Latency ms |','|---|---:|---:|---:|']
    for i in range(1,7):
        m=read(f'results/test/E{i}_metrics.json'); lines.append(f'| E{i} | {m["Recall@10"]:.4f} | {m["MRR@100"]:.4f} | {m["Average Query Latency ms"]:.2f} |')
lines+=['','Đối chiếu README, reports/error_analysis.md, results/verification.json và results/milestones. Không suy ra phương pháp nào tốt hơn nếu chưa có bằng chứng tương ứng.']
(ROOT/'STATUS.md').write_text('\n'.join(lines),encoding='utf-8')
folder=ROOT/'results/milestones'; folder.mkdir(exist_ok=True)
if states['BM25 baseline trên validation/test'] and states['Pretrained MiniLM baseline']:
    dump_json(folder/'milestone1.json',{'status':'pilot_complete','recorded_at':now,'data':read('data/processed/statistics.json'),
             'baselines':{f'E{i}':read(f'results/test/E{i}_metrics.json') for i in [1,2]}})
if states['Fine-tuning Random thật'] and states['Fine-tuning Hard thật']:
    dump_json(folder/'milestone2.json',{'status':'pilot_complete','recorded_at':now,
             'training':{arm:read(f'checkpoints/{arm}/training_summary.json') for arm in ['random','hard']}})
if states['Phân tích ít nhất 20 lỗi và biểu đồ thật'] and states['So sánh E1–E6 cùng corpus']:
    dump_json(folder/'milestone3.json',{'status':'pilot_complete','recorded_at':now,'analysis':read('results/analysis_summary.json')})
if all(states.values()): dump_json(folder/'milestone4.json',{'status':'pilot_complete_with_declared_scale_limits','recorded_at':now,'criteria':states})
print(json.dumps(states,ensure_ascii=False,indent=2))
