import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.common import ROOT,dump_json,read_jsonl
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
dump_json(ROOT/'.build/deck_source.json',{'stats':read('data/processed/statistics.json'),
 'metrics':[read(f'results/test/E{i}_metrics.json') for i in range(1,7)],'analysis':read('results/analysis_summary.json'),
 'training':{arm:read(f'checkpoints/{arm}/training_summary.json') for arm in ['random','hard']},
 'loss_logs':{arm:read_jsonl(ROOT/f'checkpoints/{arm}/training_loss.jsonl') for arm in ['random','hard']},
 'triplets':len(read_jsonl(ROOT/'data/processed/train_hard.jsonl'))})
print('Prepared actual deck evidence')
