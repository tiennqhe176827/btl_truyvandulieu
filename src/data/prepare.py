"""Candidate extraction uses token spans BEFORE normalization, without qrels.

Every top-level candidate is chunked in visible-token space. Chunks retain
original token and UTF-8 byte offsets. Relevance is assigned afterwards: a chunk
must be fully inside any annotated long answer. These are partial long-answer
evidence labels, not exhaustive answerability labels or official NQ QA scores.
"""
import argparse, html, json, re, statistics
from collections import Counter
from urllib.parse import urlsplit, unquote, parse_qs
from src.common import ROOT, read_jsonl, iter_jsonl, write_jsonl, dump_json, digest, normal, file_hash
from itertools import chain

def as_records(value):
    if isinstance(value, list): return value
    if not value: return []
    n = len(next(iter(value.values())))
    return [{k:v[i] for k,v in value.items()} for i in range(n)]

def document_key(url, title=''):
    parsed=urlsplit(html.unescape(url)); query=parse_qs(parsed.query)
    # Real NQ URLs often use //w/index.php?title=...&amp;oldid=..., not /wiki/.
    name=query.get('title',[None])[0]
    if name: return '/wiki/'+unquote(name).replace('_',' ').lower()
    return unquote(parsed.path).replace('_',' ').lower() or title.lower().strip()

def clean_text(tokens):
    return re.sub(r'\s+', ' ', html.unescape(' '.join(t['token'] for t in tokens if not t.get('is_html',t.get('html_token',False))))).strip()

def extract_passages(row, max_tokens=160, overlap=32, min_tokens=20):
    doc=row['document']; tokens=as_records(doc['tokens']); key=document_key(doc['url'],doc['title'])
    output={}
    for candidate in as_records(row['long_answer_candidates']):
        if not candidate['top_level']: continue
        a,b=candidate['start_token'],candidate['end_token']
        if not 0 <= a < b <= len(tokens): continue
        visible=[i for i in range(a,b) if not tokens[i].get('is_html', False)]
        for start in range(0,len(visible),max_tokens-overlap):
            ix=visible[start:start+max_tokens]
            if len(ix)<min_tokens: continue
            x,y=ix[0],ix[-1]+1; text=clean_text(tokens[x:y])
            if len(normal(text))<30: continue
            pid=digest(key)[:16]+f':{x}:{y}:'+digest(normal(text))[:8]
            output[pid]={'passage_id':pid,'document_id':key,'title':doc['title'],'url':html.unescape(doc['url']),
                         'text':text,'start_token':x,'end_token':y,
                         'start_byte':tokens[x].get('start_byte',-1),'end_byte':tokens[y-1].get('end_byte',-1),
                         'candidate_start_token':a,'candidate_end_token':b,'text_hash':digest(normal(text)),
                         'length_tokens':len(ix)}
            if start+max_tokens>=len(visible): break
    return list(output.values())

def long_spans(row):
    result=[]
    for a in as_records(row['annotations']):
        x=a['long_answer']
        if x['start_token']>=0 and x['end_token']>x['start_token']: result.append(x)
    return result

def relevance(row, passages):
    spans=long_spans(row)
    return [p['passage_id'] for p in passages if any(s['start_token']<=p['start_token'] and p['end_token']<=s['end_token'] for s in spans)]

def answers(row):
    result=[]; tokens=as_records(row['document']['tokens'])
    for a in as_records(row['annotations']):
        for s in as_records(a['short_answers']):
            text=s.get('text') or clean_text(tokens[s['start_token']:s['end_token']])
            if normal(text): result.append(normal(text))
    return sorted(set(result))

def partition_docs(train, dev, seed=5411):
    dev_docs={document_key(r['document']['url'],r['document']['title']) for r in dev}
    mapping={d:('validation' if int(digest(f'{seed}:{d}')[:8],16)%2==0 else 'test') for d in dev_docs}
    for r in train:
        d=document_key(r['document']['url'],r['document']['title'])
        if d not in mapping: mapping[d]='train'
    return mapping

def leakage_audit(corpus, queries, triples=None):
    doc_splits={}; text_splits={}; query_splits={}
    for p in corpus:
        doc_splits.setdefault(p['document_id'],set()).add(p['split'])
        text_splits.setdefault(p['text_hash'],set()).add(p['split'])
    for q in queries: query_splits.setdefault(normal(q['query']),set()).add(q['split'])
    assert all(len(v)==1 for v in doc_splits.values()), 'Document leakage'
    assert all(len(v)==1 for v in text_splits.values()), 'Exact normalized passage leakage'
    assert all(len(v)==1 for v in query_splits.values()), 'Query leakage'
    if triples:
        train_ids={p['passage_id'] for p in corpus if p['split']=='train'}
        train_qids={q['query_id'] for q in queries if q['split']=='train'}
        for row in triples:
            assert row['query_id'] in train_qids
            assert row['positive_passage_id'] in train_ids and row['negative_passage_id'] in train_ids
    return {'document_overlap':0,'exact_text_overlap':0,'normalized_query_overlap':0,'passed':True}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--max-tokens',type=int,default=160); p.add_argument('--overlap',type=int,default=32)
    a=p.parse_args(); assert 0<=a.overlap<a.max_tokens
    train_path=ROOT/'data/raw/train.jsonl'; dev_path=ROOT/'data/raw/validation.jsonl'
    mapping=partition_docs(iter_jsonl(train_path),iter_jsonl(dev_path))
    all_rows=chain((('train',r) for r in iter_jsonl(train_path)),(('dev',r) for r in iter_jsonl(dev_path)))
    corpus={}; provisional=[]; stats=Counter(); seen_questions=set()
    for origin,r in all_rows:
        stats['raw_questions']+=1; doc=document_key(r['document']['url'],r['document']['title']); split=mapping[doc]
        if origin=='train' and split!='train': stats['excluded_train_document_overlap']+=1; continue
        passages=extract_passages(r,a.max_tokens,a.overlap)
        stats['with_long_answer']+=bool(long_spans(r)); stats['without_long_answer']+=not bool(long_spans(r))
        for passage in passages: passage['split']=split; corpus.setdefault(passage['passage_id'],passage)
        qn=normal(r['question']['text'])
        if qn in seen_questions: stats['duplicate_questions_dropped']+=1; continue
        seen_questions.add(qn)
        provisional.append({'query_id':str(r['id']),'query':r['question']['text'],'split':split,'document_id':doc,
                            'positive_ids':relevance(r,passages),'short_answers':answers(r),'has_long_answer':bool(long_spans(r))})
    # Duplicate text across splits is quarantined completely, without choosing a
    # canonical passage using held-out relevance. Within a split, retain IDs.
    text_splits={}
    for passage in corpus.values(): text_splits.setdefault(passage['text_hash'],set()).add(passage['split'])
    conflict={h for h,s in text_splits.items() if len(s)>1}
    corpus={k:v for k,v in corpus.items() if v['text_hash'] not in conflict}
    stats['passages_quarantined_cross_split_duplicates']=sum(len(s)>1 for s in text_splits.values())
    queries=[]; excluded=[]
    for q in provisional:
        q['positive_ids']=[pid for pid in q['positive_ids'] if pid in corpus]
        if q['positive_ids']: queries.append(q)
        else:
            q['exclusion_reason']='no_long_answer' if not q['has_long_answer'] else 'no_contained_chunk_after_filtering'
            excluded.append(q); stats['excluded_'+q['exclusion_reason']]+=1
    rows=sorted(corpus.values(),key=lambda x:x['passage_id'])
    audit=leakage_audit(rows,queries)
    out=ROOT/'data/processed'; write_jsonl(out/'corpus.jsonl',rows); write_jsonl(out/'queries.jsonl',queries); write_jsonl(out/'excluded_queries.jsonl',excluded)
    for split in ['train','validation','test']:
        qs=[q for q in queries if q['split']==split]; write_jsonl(out/f'queries_{split}.jsonl',qs)
        write_jsonl(out/f'qrels_{split}.jsonl',({'query_id':q['query_id'],'passage_id':pid,'relevance':1} for q in qs for pid in q['positive_ids']))
    lengths=sorted(p['length_tokens'] for p in rows)
    summary={**dict(stats),'queries_by_split':dict(Counter(q['split'] for q in queries)),
             'passages_by_split':dict(Counter(p['split'] for p in rows)),'corpus_size':len(rows),
             'qrels_by_split':{s:sum(len(q['positive_ids']) for q in queries if q['split']==s) for s in ['train','validation','test']},
             'long_answer_rate':stats['with_long_answer']/max(1,stats['with_long_answer']+stats['without_long_answer']),
             'length_visible_tokens':{'min':min(lengths),'median':statistics.median(lengths),'p95':lengths[int(.95*(len(lengths)-1))],'max':max(lengths)},
             'max_tokens':a.max_tokens,'overlap':a.overlap,'seed':5411,'leakage_audit':audit,
             'corpus_sha256':file_hash(out/'corpus.jsonl'),'query_sha256':file_hash(out/'queries.jsonl'),
             'protocol':'top-level candidates -> independent visible-token windows -> fully contained annotated long-answer chunks; binary partial qrels; unjudged treated 0 for metrics only'}
    dump_json(out/'statistics.json',summary); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
