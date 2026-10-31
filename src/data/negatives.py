import argparse, json, random
from collections import Counter
from src.common import ROOT, read_jsonl, write_jsonl, dump_json, normal, terms
from src.data.prepare import leakage_audit
from src.retrieval.bm25 import BM25

def safe_negative(q,p,positive_passages):
    if p['split']!='train' or p['document_id']==q['document_id']: return False
    text=' '+normal(p['text'])+' '
    if any(' '+ans+' ' in text for ans in q['short_answers']): return False
    if p['passage_id'] in q['positive_ids']: return False
    pt=set(terms(p['text']))
    for pos in positive_passages:
        if p['text_hash']==pos['text_hash']: return False
        a=set(terms(pos['text']))
        if len(pt&a)/max(1,len(pt|a))>.5: return False
    return True

def main():
    p=argparse.ArgumentParser(); p.add_argument('--seed',type=int,default=5411); p.add_argument('--depth',type=int,default=200)
    a=p.parse_args(); rng=random.Random(a.seed)
    corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); queries=read_jsonl(ROOT/'data/processed/queries_train.jsonl')
    train=[p for p in corpus if p['split']=='train']; lookup={p['passage_id']:p for p in corpus}; bm25=BM25(train)
    random_rows=[]; hard_rows=[]; counts=Counter()
    for i,q in enumerate(queries):
        positives=[lookup[pid] for pid in q['positive_ids']]
        candidates=bm25.search(q['query'],a.depth)
        hard=next(((lookup[pid],score,rank) for rank,(pid,score) in enumerate(candidates,1)
                   if score>0 and safe_negative(q,lookup[pid],positives)),None)
        if hard is None: counts['dropped_no_safe_hard_negative']+=1; continue
        neg=None
        for _ in range(2000):
            p=rng.choice(train)
            if safe_negative(q,p,positives): neg=p; break
        if neg is None: counts['dropped_no_random_negative']+=1; continue
        # Both arms use the same query and positive for a paired sampling ablation.
        pos=sorted(positives,key=lambda p:p['passage_id'])[0]
        base={'query':q['query'],'query_id':q['query_id'],'positive_passage':pos['title']+' [SEP] '+pos['text'],
              'positive_passage_id':pos['passage_id']}
        random_rows.append({**base,'negative_passage':neg['title']+' [SEP] '+neg['text'],
                            'negative_passage_id':neg['passage_id'],'negative_type':'random'})
        hp,score,rank=hard
        hard_rows.append({**base,'negative_passage':hp['title']+' [SEP] '+hp['text'],
                          'negative_passage_id':hp['passage_id'],'negative_type':'bm25_hard',
                          'mining_bm25_score':score,'mining_bm25_rank':rank})
        if (i+1)%100==0: print(i+1,flush=True)
    all_queries=read_jsonl(ROOT/'data/processed/queries.jsonl')
    audit=leakage_audit(corpus,all_queries,random_rows+hard_rows)
    write_jsonl(ROOT/'data/processed/train_random.jsonl',random_rows); write_jsonl(ROOT/'data/processed/train_hard.jsonl',hard_rows)
    dump_json(ROOT/'data/processed/negative_statistics.json',{'random_triplets':len(random_rows),'hard_triplets':len(hard_rows),
        **dict(counts),'seed':a.seed,'bm25_depth':a.depth,'leakage_audit':audit,
        'filters':['train-only documents','other document','known positive ID/text','short answer exact normalized phrase','positive Jaccard > 0.5'],
        'remaining_risk':'Unjudged passages can still be relevant; filters are heuristic, not exhaustive human labels.'})
    print(len(random_rows),'paired triplets per arm')
if __name__=='__main__': main()
