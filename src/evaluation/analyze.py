"""Generate tables, plots and traceable error cases from actual saved rankings."""
import csv, json, math
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.common import ROOT,read_jsonl,write_jsonl,dump_json,terms

def rank(row):
    pos=set(row['positive_ids'])
    return next((i for i,x in enumerate(row['ranking'],1) if x['passage_id'] in pos),101)

def main():
    out=ROOT/'results'; figures=out/'figures'; figures.mkdir(parents=True,exist_ok=True)
    corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); lookup={p['passage_id']:p for p in corpus}
    queries={q['query_id']:q for q in read_jsonl(ROOT/'data/processed/queries_test.jsonl')}
    data={f'E{i}':{r['query_id']:r for r in read_jsonl(out/f'test/E{i}_rankings.jsonl')} for i in range(1,7)}
    metrics=[json.loads((out/f'test/E{i}_metrics.json').read_text(encoding='utf-8')) for i in range(1,7)]
    colors=['#64748b','#2563eb','#0891b2','#0d9488','#d97706','#be123c']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
    fig,ax=plt.subplots(figsize=(10,4.6)); x=np.arange(6); w=.25
    for j,m in enumerate(['Recall@1','Recall@5','Recall@10']): ax.bar(x+(j-1)*w,[r[m] for r in metrics],width=w,label=m)
    ax.set_xticks(x,[r['experiment'] for r in metrics]); ax.set_ylim(0,1); ax.set_ylabel('Macro Recall trên qrels long answer'); ax.legend(ncol=3); ax.grid(axis='y',alpha=.2); fig.tight_layout(); fig.savefig(figures/'recall.png',dpi=180); plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10,4.4))
    axes[0].bar(x,[r['MRR@100'] for r in metrics],color=colors); axes[0].set_ylim(0,1); axes[0].set_title('MRR@100'); axes[0].set_xticks(x,[r['experiment'] for r in metrics])
    axes[1].bar(x,[r['Average Query Latency ms'] for r in metrics],color=colors); axes[1].set_title('Độ trễ trung bình mỗi truy vấn'); axes[1].set_ylabel('ms, warm single query'); axes[1].set_xticks(x,[r['experiment'] for r in metrics])
    for ax in axes: ax.grid(axis='y',alpha=.2)
    fig.tight_layout(); fig.savefig(figures/'quality_latency.png',dpi=180); plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(10,4.4)); summaries={}
    for arm,color in [('random','#2563eb'),('hard','#be123c')]:
        loss=read_jsonl(ROOT/f'checkpoints/{arm}/training_loss.jsonl'); epochs=json.loads((ROOT/f'checkpoints/{arm}/epochs.json').read_text(encoding='utf-8'))
        summaries[arm]=json.loads((ROOT/f'checkpoints/{arm}/training_summary.json').read_text(encoding='utf-8'))
        axes[0].plot([r['update'] for r in loss],[r['loss'] for r in loss],label=arm,color=color)
        axes[1].plot([r['epoch'] for r in epochs],[r['validation']['MRR@100'] for r in epochs],marker='o',label=arm,color=color)
    axes[0].set_title('Training loss thực'); axes[0].set_xlabel('Optimizer update'); axes[0].set_ylabel('Two-candidate contrastive loss')
    axes[1].set_title('Chọn checkpoint bằng validation'); axes[1].set_xlabel('Epoch'); axes[1].set_ylabel('MRR@100')
    for ax in axes: ax.legend(); ax.grid(alpha=.2)
    fig.tight_layout(); fig.savefig(figures/'training.png',dpi=180); plt.close(fig)
    lengths=[p['length_tokens'] for p in corpus]
    fig,ax=plt.subplots(figsize=(8,3.5)); ax.hist(lengths,bins=25,color='#2563eb'); ax.set_xlabel('Số token nội dung gốc mỗi passage'); ax.set_ylabel('Số passages'); fig.tight_layout(); fig.savefig(figures/'lengths.png',dpi=180); plt.close(fig)
    # Categories describe observed ranks under partial qrels, not human truth.
    categories={
        'bm25_hit_dense_miss':lambda q:rank(data['E1'][q])<=10<rank(data['E2'][q]),
        'dense_hit_bm25_miss':lambda q:rank(data['E2'][q])<=10<rank(data['E1'][q]),
        'fine_tuning_improved':lambda q:rank(data['E4'][q])<rank(data['E2'][q]),
        'fine_tuning_degraded':lambda q:rank(data['E4'][q])>rank(data['E2'][q]),
        'reranking_changed':lambda q:[r['passage_id'] for r in data['E5'][q]['ranking'][:10]]!=[r['passage_id'] for r in data['E6'][q]['ranking'][:10]]}
    counts={k:sum(fn(q) for q in queries) for k,fn in categories.items()}; selected=[]; used=set()
    for category,fn in categories.items():
        candidates=[q for q in queries if fn(q)]
        candidates.sort(key=lambda q:(-abs(rank(data['E4'][q])-rank(data['E2'][q])),q))
        chosen=[q for q in candidates if q not in used][:4]
        for qid in chosen: selected.append((category,qid)); used.add(qid)
    # If one category is rare, fill additional cases and disclose counts.
    for qid in sorted(queries):
        if len(selected)>=20: break
        if qid not in used: selected.append(('additional_comparison',qid)); used.add(qid)
    cases=[]; md=['# Phân tích lỗi trên dữ liệu test thực','',
        'Xếp hạng 101 có nghĩa là không thấy positive trong top 100. Đúng/sai ở đây chỉ theo qrels long answer chưa đầy đủ. Các nhận xét là phân tích định tính tự động cần sinh viên rà soát; không phải nhãn thẩm định mới.','',
        'Số trường hợp khả dụng: '+json.dumps(counts,ensure_ascii=False),'']
    for number,(category,qid) in enumerate(selected,1):
        q=queries[qid]; ranks={e:rank(data[e][qid]) for e in data}; snippets={}
        for e in data:
            pid=data[e][qid]['ranking'][0]['passage_id']; p=lookup[pid]
            snippets[e]={'passage_id':pid,'title':p['title'],'text':p['text'],'url':p['url']}
        positive=lookup[q['positive_ids'][0]]; bm=snippets['E1']; dn=snippets['E2']; hard=snippets['E4']
        overlap=lambda p:len(set(terms(q['query']))&set(terms(p['text'])))
        reason=f"Top 1 BM25 có {overlap(bm)} từ chung với câu hỏi; top 1 pretrained có {overlap(dn)} từ chung. "
        if category=='bm25_hit_dense_miss': reason+='BM25 tìm được đoạn có nhãn trong top 10, còn pretrained bỏ lỡ; cần kiểm tra tên riêng và từ khóa phân biệt trong câu hỏi.'
        elif category=='dense_hit_bm25_miss': reason+='Pretrained tìm được đoạn có nhãn khi BM25 bỏ lỡ top 10; sự khác biệt từ vựng hoặc sự trùng từ ở đoạn nhiễu là giả thuyết cần kiểm tra.'
        elif category=='fine_tuning_improved': reason+=f"Fine-tuning hard đưa positive đầu tiên từ hạng {ranks['E2']} lên {ranks['E4']}; thay đổi này là bằng chứng cục bộ, không khẳng định toàn bộ mô hình tốt hơn."
        elif category=='fine_tuning_degraded': reason+=f"Fine-tuning hard đưa positive đầu tiên từ hạng {ranks['E2']} xuống {ranks['E4']}; cần kiểm tra overfitting, âm giả và phần văn bản bị cắt."
        else: reason+=f"Positive đầu tiên ở Hybrid hạng {ranks['E5']} và sau re-ranking hạng {ranks['E6']}. Cross-Encoder chỉ đổi thứ tự trong 30 ứng viên, không tạo thêm bằng chứng ngoài tập ứng viên."
        if bm['passage_id']!=dn['passage_id'] and bm['title']==dn['title']: reason+=' Hai hệ thống chọn đoạn khác nhau trong cùng bài Wikipedia.'
        if not q['short_answers']: reason+=' Câu hỏi không có short answer để hỗ trợ kiểm tra heuristic; long-answer evidence vẫn là tiêu chuẩn gán nhãn.'
        case={'case':number,'category':category,'query_id':qid,'query':q['query'],'ranks':ranks,
              'positive':positive,'top1':snippets,'analysis':reason}
        cases.append(case)
        md.extend([f'## Trường hợp {number} — {category}',f"Query ID: `{qid}` — {q['query']}",
            'Hạng positive đầu tiên: '+', '.join(f'{e}: {r}' for e,r in ranks.items()),
            f"Positive mẫu: **{positive['title']}** — {positive['text'][:600]}",
            f"BM25 top 1: **{bm['title']}** — {bm['text'][:420]}",f"Pretrained top 1: **{dn['title']}** — {dn['text'][:420]}",
            f"Hard top 1: **{hard['title']}** — {hard['text'][:420]}",reason,''])
    write_jsonl(out/'error_cases.jsonl',cases); (ROOT/'reports').mkdir(exist_ok=True)
    (ROOT/'reports/error_analysis.md').write_text('\n\n'.join(md),encoding='utf-8')
    # Cluster bootstrap by Wikipedia document, since several questions can share a document.
    clusters=defaultdict(list)
    for q in queries.values(): clusters[q['document_id']].append(q['query_id'])
    keys=list(clusters); rng=np.random.default_rng(5411); ablations=[]
    for left,right in [('E2','E3'),('E2','E4'),('E3','E4'),('E4','E5'),('E5','E6')]:
        draws=[]
        for _ in range(1000):
            sampled=rng.choice(keys,len(keys),replace=True); ids=[q for key in sampled for q in clusters[key]]
            draws.append(np.mean([data[right][q]['metrics']['MRR@100']-data[left][q]['metrics']['MRR@100'] for q in ids]))
        differences=[data[right][q]['metrics']['MRR@100']-data[left][q]['metrics']['MRR@100'] for q in queries]
        ablations.append({'comparison':f'{right} minus {left}','delta_MRR@100':float(np.mean(differences)),
                          'cluster_bootstrap_95_interval':[float(x) for x in np.percentile(draws,[2.5,97.5])],
                          'n_document_clusters':len(keys),'replicates':1000,'seed':5411})
    dump_json(out/'analysis_summary.json',{'case_counts':counts,'selected_cases':len(cases),'ablations':ablations,'training':summaries})
    print(json.dumps({'case_counts':counts,'selected_cases':len(cases),'ablations':ablations},indent=2))
if __name__=='__main__': main()
