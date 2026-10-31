"""Bounded HTTP ranges + Arrow IPC, supporting this repository's actual splits.

The train .00.gz is a gzip stream of Arrow IPC, validation is uncompressed IPC.
Only the first required record batches are transferred. The raw JSONL snapshot
contains original tokens/byte offsets and is the authoritative reproducible input.
"""
import argparse, gzip, io, json, time, urllib.request
from pathlib import Path
import pyarrow as pa
from src.common import ROOT, write_jsonl, dump_json, file_hash, digest

DATASET = 'rongzhangibm/NaturalQuestionsV2'
REVISION = '440f897b86f89278e310fc28e6f5d57df5fc3039'

def request(url, headers=None):
    for attempt in range(8):
        target=url if attempt==0 else url+('&' if '?' in url else '?')+f'download=true&retry={attempt}'
        try: return urllib.request.urlopen(urllib.request.Request(target, headers=headers or {}), timeout=90)
        except Exception:
            if attempt == 7: raise
            time.sleep(attempt + 1)

class RangeStream(io.RawIOBase):
    def __init__(self, url, max_bytes=1024**3, block=8*1024**2):
        self.url, self.max_bytes, self.block = url, max_bytes, block
        self.buffer = bytearray(); self.fetched = 0; self.offset = 0; self.eof = False
        self.cache=ROOT/'data/raw/http_cache'/digest(url)[:12]; self.cache.mkdir(parents=True,exist_ok=True)
    def readable(self): return True
    def readinto(self, b):
        data = self.read(len(b)); b[:len(data)] = data; return len(data)
    def read(self, n=-1):
        if n < 0: raise ValueError('Unbounded read prohibited')
        while len(self.buffer) < n and not self.eof:
            size = min(max(self.block, n-len(self.buffer)), 64*1024**2, self.max_bytes-self.fetched)
            if size <= 0: raise RuntimeError(f'HTTP transfer budget exhausted at {self.fetched} bytes')
            end = self.fetched + size - 1
            cached=self.cache/f'{self.fetched}-{end}.bin'
            if cached.exists(): data=cached.read_bytes()
            else:
                with request(self.url, {'Range':f'bytes={self.fetched}-{end}'}) as r:
                    if r.status != 206: raise RuntimeError('Server ignored Range; refusing full download')
                    cr = r.headers.get('Content-Range', '')
                    if not cr.startswith(f'bytes {self.fetched}-'): raise RuntimeError(f'Wrong range {cr}')
                    data = r.read(size)
                cached.write_bytes(data)
            self.buffer.extend(data); self.fetched += len(data)
            self.eof = len(data) < size
            print(f'HTTP {self.fetched / 1024**2:.1f} MiB', flush=True)
        data = bytes(self.buffer[:n]); del self.buffer[:n]; self.offset += len(data)
        return data

def acquire(split, count, max_mib):
    name = 'train/dataset.arrow.00.gz' if split == 'train' else 'validation/dataset.arrow'
    stream = RangeStream(f'https://huggingface.co/datasets/{DATASET}/resolve/{REVISION}/{name}', max_mib*1024**2)
    source = gzip.GzipFile(fileobj=stream) if name.endswith('.gz') else stream
    reader = pa.ipc.open_stream(source)
    rows = []
    for batch in reader:
        needed = count-len(rows)
        rows.extend(batch.slice(0, min(needed, batch.num_rows)).to_pylist())
        print(f'{split}: {len(rows)} records; schema {batch.schema.names}', flush=True)
        if len(rows) >= count: break
    path = ROOT/'data/raw'/f'{split}.jsonl'
    write_jsonl(path, rows)
    dump_json(path.with_suffix('.manifest.json'), {
        'dataset':DATASET, 'revision':REVISION, 'source_file':name, 'requested_rows':count,
        'actual_rows':len(rows), 'downloaded_bytes':stream.fetched, 'sha256':file_hash(path),
        'sampling':'deterministic prefix of first Arrow record batches; NOT representative random NQ sample',
        'schema':str(reader.schema), 'status':'complete_requested_subset'})
    return rows

def normalize_google(row):
    doc={'title':row['document_title'],'url':row['document_url'],'html':row['document_html'],
         'tokens':[{**t,'is_html':t['html_token']} for t in row['document_tokens']]}
    annotations=[]
    for a in row['annotations']:
        annotations.append({'id':str(a['annotation_id']),'long_answer':a['long_answer'],
                            'short_answers':a['short_answers'],'yes_no_answer':a['yes_no_answer']})
    return {'id':str(row['example_id']),'document':doc,'question':{'text':row['question_text'],'tokens':row['question_tokens']},
            'long_answer_candidates':row['long_answer_candidates'],'annotations':annotations}

def acquire_google(split,count,max_mib):
    """Optional scale-up source explicitly referenced in the mirror's nq.py.

    This is a separately identified source/sample, not the pilot mirror prefix.
    Write one row at a time, so 35k full HTML documents are never held in RAM.
    """
    path=ROOT/'data/raw'/f'{split}.jsonl'; path.parent.mkdir(parents=True,exist_ok=True)
    temporary=path.with_suffix('.jsonl.tmp'); n=0; sources=[]; transferred=0
    prefix='train/nq-train' if split=='train' else 'dev/nq-dev'
    with temporary.open('w',encoding='utf-8') as f:
        for shard in range(50 if split=='train' else 5):
            url=f'https://storage.googleapis.com/natural_questions/v1.0/{prefix}-{shard:02d}.jsonl.gz'
            stream=RangeStream(url,max_mib*1024**2)
            with io.TextIOWrapper(gzip.GzipFile(fileobj=stream),encoding='utf-8') as text:
                for line in text:
                    f.write(json.dumps(normalize_google(json.loads(line)),ensure_ascii=False)+'\n'); n+=1
                    if n%100==0: print(split,n,flush=True)
                    if n>=count: break
            sources.append(url); transferred+=stream.fetched
            if n>=count: break
    temporary.replace(path)
    dump_json(path.with_suffix('.manifest.json'),{'dataset':'Google NQ v1.0 original','mirror_reference':DATASET,
             'source_urls':sources,'actual_rows':n,'downloaded_bytes':transferred,'sha256':file_hash(path),
             'sampling':'sequential original shards, different sample from mirror pilot','status':'complete_requested_subset'})

def main():
    p=argparse.ArgumentParser(); p.add_argument('--train',type=int,default=1500); p.add_argument('--dev',type=int,default=500)
    p.add_argument('--max-mib',type=int,default=1024); p.add_argument('--source',choices=['mirror','google'],default='mirror'); a=p.parse_args()
    for split,count in [('train',a.train),('validation',a.dev)]:
        if count: (acquire if a.source=='mirror' else acquire_google)(split,count,a.max_mib)
if __name__=='__main__': main()
