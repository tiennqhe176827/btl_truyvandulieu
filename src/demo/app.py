import argparse, html, time, json
from functools import lru_cache
import gradio as gr
from src.common import ROOT, read_jsonl, seed_all
from src.evaluation.run import METHODS,MODELS
from src.retrieval.bm25 import BM25
from src.retrieval.dense import Dense,CrossReranker,synchronize
from src.retrieval.hybrid import rrf

@lru_cache(maxsize=1)
def corpus():
    rows=read_jsonl(ROOT/'data/processed/corpus.jsonl'); return rows,{p['passage_id']:p for p in rows}
@lru_cache(maxsize=1)
def lexical(): return BM25(corpus()[0])
@lru_cache(maxsize=3)
def dense(code): return Dense(corpus()[0],MODELS[code],ROOT/'results/indices'/code)
@lru_cache(maxsize=1)
def cross(): return CrossReranker()

def retrieve(query,method,k):
    code=method.split(' ')[0]; rows,lookup=corpus()
    # Load outside timer, like offline loading in evaluation.
    b=lexical() if code in ['E1','E5','E6'] else None
    d=dense('E4' if code in ['E5','E6'] else code) if code!='E1' else None
    r=cross() if code=='E6' else None
    synchronize(); start=time.perf_counter()
    if code=='E1': ranked=b.search(query,100)
    elif code in ['E2','E3','E4']: ranked=d.search(query,100)
    else:
        ranked=rrf([b.search(query,100),d.search(query,100)],k=60,limit=100)
        if r: ranked=r.rerank(query,ranked[:30],lookup)+ranked[30:]
    synchronize(); ms=(time.perf_counter()-start)*1000
    chunks=[]
    for i,(pid,score) in enumerate(ranked[:int(k)],1):
        p=lookup[pid]; title=html.escape(p['title']); text=html.escape(p['text']); url=html.escape(p['url'],quote=True)
        chunks.append(f'<article class="passage"><h3>{i}. {title}</h3><p class="score">Điểm {score:.4f} · ID {html.escape(pid)}</p><p>{text}</p><a href="{url}" target="_blank" rel="noopener noreferrer">Wikipedia nguồn ↗</a></article>')
    label={'E1':'BM25','E2':'cosine','E3':'cosine','E4':'cosine','E5':'RRF','E6':'Cross-Encoder logit'}[code]
    return f'<h2>{html.escape(method)}</h2><p>{ms:.1f} ms · thang điểm {label}</p>'+''.join(chunks),ms

def search(query,method,k,compare):
    if not query.strip(): return '<p>Hãy nhập câu hỏi tiếng Anh.</p>','','{}'
    left,ms=retrieve(query,method,k); right=''
    timing={'selected_ms':round(ms,2)}
    if compare:
        other='E2 Pretrained MiniLM' if not method.startswith('E2 ') else 'E4 MiniLM Hard'
        right,ms2=retrieve(query,other,k); timing['comparison_ms']=round(ms2,2)
    return left,right,json.dumps(timing,ensure_ascii=False)

def build_app():
    choices=[k+' '+v for k,v in METHODS.items()]
    css='body {font-family: Arial,sans-serif} .passage {padding:16px 0;border-bottom:1px solid #d9dfe8} .passage p {line-height:1.6} .score {color:#64748b;font-size:12px} h3 {color:#123b65}'
    with gr.Blocks(title='IT5411 • Natural Questions Retrieval',css=css,theme=gr.themes.Soft(primary_hue='blue')) as app:
        gr.Markdown('# Truy xuất đoạn văn Natural Questions\nSo sánh BM25, MiniLM trước và sau fine-tuning, Hybrid và Cross-Encoder. Corpus pilot có 93.984 passages; có thể chưa có đáp án cho câu hỏi ngoài tập con. Nhãn long answer chưa đầy đủ mọi passage đúng.')
        question=gr.Textbox(label='Câu hỏi tiếng Anh',placeholder='Who wrote the novel The Old Man and the Sea?')
        with gr.Row():
            method=gr.Dropdown(choices,value='E4 MiniLM Hard',label='Phương pháp')
            k=gr.Slider(1,20,value=5,step=1,label='Top-k')
            compare=gr.Checkbox(value=True,label='Hiển thị mô hình đối chiếu')
        button=gr.Button('Truy xuất',variant='primary')
        with gr.Row(): left=gr.HTML(); right=gr.HTML()
        timing=gr.Textbox(label='Độ trễ đồng bộ GPU (ms), chưa gồm tải model/index')
        button.click(search,[question,method,k,compare],[left,right,timing],api_name='search')
        question.submit(search,[question,method,k,compare],[left,right,timing])
        examples=[[q['query']] for q in read_jsonl(ROOT/'data/processed/queries_test.jsonl')[:3]]
        gr.Examples(examples,inputs=question,label='Câu hỏi có trong tập pilot')
        gr.Markdown('Điểm BM25, cosine, RRF và logit có thang đo khác nhau. Không so sánh trực tiếp giá trị điểm giữa các phương pháp. Lần đầu có thể chậm do nạp mô hình. Không gửi câu hỏi đến dịch vụ suy luận ngoài máy.')
    return app

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=7860); a=p.parse_args(); seed_all()
    build_app().queue(default_concurrency_limit=1).launch(server_name='127.0.0.1',server_port=a.port,share=False,show_error=True)
