import math

def query_metrics(ranked,positive_ids,depth=100):
    positives=set(positive_ids)
    if not positives: raise ValueError('Queries without qrels must be excluded explicitly')
    # De-duplicate IDs so repeated hits cannot inflate recall or AP.
    ranked=list(dict.fromkeys(ranked))[:depth]; rel=[int(pid in positives) for pid in ranked]
    result={f'Recall@{k}':sum(rel[:k])/len(positives) for k in [1,5,10]}
    result.update({f'Hit@{k}':float(any(rel[:k])) for k in [1,5,10]})
    result[f'MRR@{depth}']=next((1/(i+1) for i,r in enumerate(rel) if r),0.)
    hits=0; ap=0
    for i,r in enumerate(rel,1):
        if r: hits+=1; ap+=hits/i
    result[f'MAP@{depth}']=ap/len(positives)
    dcg=sum(r/math.log2(i+2) for i,r in enumerate(rel[:10])); ideal=sum(1/math.log2(i+2) for i in range(min(10,len(positives))))
    result['nDCG@10']=dcg/ideal
    return result

def aggregate(rows):
    if not rows: raise ValueError('Empty evaluation set')
    return {k:sum(r[k] for r in rows)/len(rows) for k in rows[0]}
