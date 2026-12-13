import argparse, html, time, json
from functools import lru_cache
import gradio as gr
from src.common import ROOT, read_jsonl, seed_all
from src.retrieval.pipeline import (CROSS, METHODS, MODELS, OUTPUT, RUN, label,
                                    read_json, retrieve as rank_query, structured)
from src.retrieval.bm25 import BM25
from src.retrieval.dense import Dense,CrossReranker,synchronize

@lru_cache(maxsize=1)
def corpus():
    rows=read_jsonl(ROOT/'data/processed/corpus.jsonl'); return rows,{p['passage_id']:p for p in rows}
@lru_cache(maxsize=1)
def lexical(): return BM25(corpus()[0])
@lru_cache(maxsize=2)
def dense(code): return Dense(corpus()[0],MODELS[code],ROOT/'results/indices'/code)
@lru_cache(maxsize=2)
def cross(name): return CrossReranker(CROSS[name])

def configuration():
    path = OUTPUT / "selection.json"
    return read_json(path)

def retrieve(query,method,k):
    code=method.split(' ')[0]; rows,lookup=corpus()
    # Load outside timer, like offline loading in evaluation.
    spec = METHODS[code]
    config = configuration()
    b = lexical() if spec.lexical else None
    d = dense(spec.dense) if spec.dense else None
    r = cross(spec.cross) if spec.cross else None
    depth = config["depth"]
    weights = read_json(RUN / "structure.json")["weights"] if spec.structure else None
    synchronize(); start=time.perf_counter()
    ranked = rank_query(query, lookup, b, d, r, rerank_depth=depth)
    if weights:
        ranked = structured(ranked, lookup, depth, weights, config[code]["scale"])
    synchronize(); ms=(time.perf_counter()-start)*1000
    chunks=[]
    for i,(pid,score) in enumerate(ranked[:int(k)],1):
        p=lookup[pid]; title=html.escape(p['title']); text=html.escape(p['text']); url=html.escape(p['url'],quote=True)
        chunks.append(f'<article class="passage"><h3>{i}. {title}</h3><p class="score">Điểm {score:.4f} · ID {html.escape(pid)}</p><p>{text}</p><a href="{url}" target="_blank" rel="noopener noreferrer">Wikipedia nguồn ↗</a></article>')
    return f'<h2>{html.escape(method)}</h2><p>{ms:.1f} ms · thang điểm {spec.unit}</p>'+''.join(chunks),ms

def search(query,method,k,compare):
    if not query.strip(): return '<p>Hãy nhập câu hỏi tiếng Anh.</p>','','{}'
    left,ms=retrieve(query,method,k); right=''
    timing={'selected_ms':round(ms,2)}
    if compare:
        target = METHODS[method.split()[0]].compare
        other = label(target)
        right,ms2=retrieve(query,other,k); timing['comparison_ms']=round(ms2,2)
    return left,right,json.dumps(timing,ensure_ascii=False)

def build_app():
    config = configuration()
    choices = [label(k) for k in METHODS]
    css='body {font-family: Arial,sans-serif} .passage {padding:16px 0;border-bottom:1px solid #d9dfe8} .passage p {line-height:1.6} .score {color:#64748b;font-size:12px} h3 {color:#123b65}'
    with gr.Blocks(title='IT5411 • Natural Questions Retrieval',css=css,theme=gr.themes.Soft(primary_hue='blue')) as app:
        gr.Markdown('# Truy xuất đoạn văn Natural Questions\nTìm kiếm trong 93.984 đoạn Wikipedia. Chọn E7 để so sánh MiniLM trước và sau tinh chỉnh, E11 để so sánh hai Cross-Encoder hoặc E13 để chạy hệ thống đầy đủ.')
        question=gr.Textbox(label='Câu hỏi tiếng Anh',placeholder='Who wrote the novel The Old Man and the Sea?')
        with gr.Row():
            method=gr.Dropdown(choices,value=label(config["recommended"]),label='Phương pháp')
            k=gr.Slider(1,20,value=5,step=1,label='Top-k')
            compare=gr.Checkbox(value=True,label='Hiển thị mô hình đối chiếu')
        button=gr.Button('Truy xuất',variant='primary')
        with gr.Row(): left=gr.HTML(); right=gr.HTML()
        timing=gr.Textbox(label='Độ trễ đồng bộ GPU (ms), chưa gồm tải model/index')
        button.click(search,[question,method,k,compare],[left,right,timing],api_name='search')
        question.submit(search,[question,method,k,compare],[left,right,timing])
        examples=[[q['query']] for q in read_jsonl(ROOT/'data/processed/queries_test.jsonl')[:3]]
        if (OUTPUT / "examples.json").exists():
            examples = [[q["query"]] for q in read_json(OUTPUT / "examples.json")[:6]]
        gr.Examples(examples,inputs=question,label='Câu hỏi từ tập kiểm thử')
        gr.Markdown('Điểm BM25, cosine và logit có thang đo khác nhau. Không so sánh trực tiếp giá trị điểm giữa các phương pháp. Lần đầu có thể chậm do nạp mô hình. Không gửi câu hỏi đến dịch vụ suy luận ngoài máy.')
    return app

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=7860); a=p.parse_args(); seed_all()
    build_app().queue(default_concurrency_limit=1).launch(server_name='127.0.0.1',server_port=a.port,share=False,show_error=True)
