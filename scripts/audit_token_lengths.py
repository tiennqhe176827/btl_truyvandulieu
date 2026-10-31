import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.common import ROOT,read_jsonl,dump_json
from transformers import AutoTokenizer
import numpy as np
corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl')
tokenizer=AutoTokenizer.from_pretrained(ROOT/'checkpoints/all-MiniLM-L6-v2')
lengths=[]
for start in range(0,len(corpus),1000):
    batch=corpus[start:start+1000]
    rows=tokenizer([p['title']+' [SEP] '+p['text'] for p in batch],truncation=False,return_length=True,verbose=False)
    lengths.extend(rows['length'])
dump_json(ROOT/'results/token_length_audit.json',{'passages':len(lengths),'max_model_length':192,
 'truncated_passages':sum(n>192 for n in lengths),'truncation_fraction':sum(n>192 for n in lengths)/len(lengths),
 'subword_length_median':float(np.median(lengths)),'subword_length_p95':float(np.percentile(lengths,95)),
 'includes_title_and_special_tokens':True,'definition':'tokenizer length before truncation, including title prefix and special tokens'})
print('Tokenized',len(lengths),'passages')
