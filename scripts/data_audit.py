import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from collections import Counter
from src.common import ROOT,read_jsonl,dump_json,terms
from src.data.prepare import leakage_audit
from src.data.negatives import safe_negative
corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); queries=read_jsonl(ROOT/'data/processed/queries.jsonl'); lookup={p['passage_id']:p for p in corpus}; qlookup={q['query_id']:q for q in queries}
random=read_jsonl(ROOT/'data/processed/train_random.jsonl'); hard=read_jsonl(ROOT/'data/processed/train_hard.jsonl')
assert [(r['query_id'],r['positive_passage_id']) for r in random]==[(r['query_id'],r['positive_passage_id']) for r in hard]
for r in random+hard:
    q=qlookup[r['query_id']]; assert safe_negative(q,lookup[r['negative_passage_id']],[lookup[p] for p in q['positive_ids']])
    assert r['positive_passage_id'] in q['positive_ids']
audit=leakage_audit(corpus,queries,random+hard)
summary={'audit':audit,'paired_training_rows':len(random),'negative_filter_violations':0,'documents_by_split':{},'query_length_words':{},'positive_count_per_query':{}}
import numpy as np
for split in ['train','validation','test']:
    qs=[q for q in queries if q['split']==split]; sizes=[len(terms(q['query'])) for q in qs]
    positives=[len(q['positive_ids']) for q in qs]
    summary['documents_by_split'][split]=len({p['document_id'] for p in corpus if p['split']==split})
    summary['query_length_words'][split]={'min':min(sizes),'median':float(np.median(sizes)),'max':max(sizes)}
    summary['positive_count_per_query'][split]={'min':min(positives),'mean':float(np.mean(positives)),'max':max(positives)}
dump_json(ROOT/'results/data_audit.json',summary); print(json.dumps(summary,indent=2))
