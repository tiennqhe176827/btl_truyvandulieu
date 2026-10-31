import argparse, csv, gc, json, time
from pathlib import Path
import numpy as np
import torch
from src.common import ROOT, read_jsonl, write_jsonl, dump_json, file_hash, seed_all
from src.evaluation.metrics import query_metrics,aggregate
from src.retrieval.bm25 import BM25
from src.retrieval.dense import Dense,CrossReranker,synchronize
from src.retrieval.hybrid import rrf

METHODS={'E1':'BM25','E2':'Pretrained MiniLM','E3':'MiniLM Random','E4':'MiniLM Hard','E5':'BM25 + Hard + RRF','E6':'Hybrid + Cross-Encoder'}
MODELS={'E2':'sentence-transformers/all-MiniLM-L6-v2','E3':str(ROOT/'checkpoints/random/best'),
        'E4':str(ROOT/'checkpoints/hard/best')}

def evaluate(method,split,corpus,queries,bm25,dense=None,reranker=None,depth=100,rrf_k=60,rerank_depth=30):
    lookup={p['passage_id']:p for p in corpus}; rows=[]; times=[]; metrics=[]
    # Warm GPU and lexical code outside the timed queries. Index/model loading is offline.
    if dense: dense.search('warmup passage retrieval',10)
    bm25.search('warmup passage retrieval',10)
    if reranker: reranker.rerank('warmup',[(corpus[0]['passage_id'],0)],lookup)
    for i,q in enumerate(queries):
        synchronize(); t=time.perf_counter()
        if method=='E1': result=bm25.search(q['query'],depth)
        elif method in ['E2','E3','E4']: result=dense.search(q['query'],depth)
        else:
            result=rrf([bm25.search(q['query'],depth),dense.search(q['query'],depth)],k=rrf_k,limit=depth)
            if method=='E6':
                # Keep the tail in its original order; only head is rescored.
                head=reranker.rerank(q['query'],result[:rerank_depth],lookup)
                result=head+result[rerank_depth:]
        synchronize(); latency=(time.perf_counter()-t)*1000; times.append(latency)
        m=query_metrics([pid for pid,_ in result],q['positive_ids'],depth); metrics.append(m)
        rows.append({'query_id':q['query_id'],'query':q['query'],'positive_ids':q['positive_ids'],
                     'ranking':[{'passage_id':pid,'score':score} for pid,score in result],
                     'latency_ms':latency,'metrics':m})
        if (i+1)%50==0: print(method,split,i+1,flush=True)
    out=ROOT/'results'/split; out.mkdir(parents=True,exist_ok=True)
    write_jsonl(out/f'{method}_rankings.jsonl',rows)
    summary={'experiment':method,'method':METHODS[method],'split':split,'n_queries':len(queries),'n_passages':len(corpus),
             **aggregate(metrics),'Average Query Latency ms':float(np.mean(times)),'p95_latency_ms':float(np.percentile(times,95)),
             'corpus_sha256':file_hash(ROOT/'data/processed/corpus.jsonl'),
             'queries_sha256':file_hash(ROOT/'data/processed'/f'queries_{split}.jsonl'),
             'depth':depth,'rerank_depth':rerank_depth if method=='E6' else None,'rrf_k':rrf_k if method in ['E5','E6'] else None,
             'latency_protocol':'single queries, synchronized GPU, warmup excluded, includes query encoding/search/fusion/reranking, excludes model/index loading; not a repeated latency benchmark',
             'device':'cuda' if method!='E1' and torch.cuda.is_available() else 'cpu'}
    dump_json(out/f'{method}_metrics.json',summary); print(json.dumps(summary,indent=2),flush=True)
    return summary

def main():
    p=argparse.ArgumentParser(); p.add_argument('--methods',nargs='+',choices=list(METHODS),default=list(METHODS))
    p.add_argument('--splits',nargs='+',default=['validation','test']); p.add_argument('--depth',type=int,default=100)
    p.add_argument('--rrf-k',type=int,default=60); p.add_argument('--rerank-depth',type=int,default=30); a=p.parse_args(); seed_all()
    corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); bm25=BM25(corpus)
    for method in a.methods:
        dense=None; reranker=None
        if method!='E1':
            key='E4' if method in ['E5','E6'] else method
            dense=Dense(corpus,MODELS[key],ROOT/'results/indices'/key)
        if method=='E6': reranker=CrossReranker()
        for split in a.splits:
            queries=read_jsonl(ROOT/'data/processed'/f'queries_{split}.jsonl')
            evaluate(method,split,corpus,queries,bm25,dense,reranker,a.depth,a.rrf_k,a.rerank_depth)
        del dense,reranker; gc.collect()
        if torch.cuda.is_available(): torch.cuda.empty_cache()
    # Regenerate tables from recorded runs; never manufacture missing experiments.
    for split in a.splits:
        out=ROOT/'results'/split; summaries=[json.loads(path.read_text(encoding='utf-8')) for path in sorted(out.glob('E*_metrics.json'))]
        fields=['experiment','method','n_queries','n_passages','Recall@1','Recall@5','Recall@10','Hit@10','MRR@100','MAP@100','nDCG@10','Average Query Latency ms']
        with (out/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); writer.writeheader(); writer.writerows(summaries)
if __name__=='__main__': main()
