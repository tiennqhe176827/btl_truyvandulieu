import gc, json
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
import faiss
from transformers import AutoTokenizer, AutoModel, AutoModelForSequenceClassification
from src.common import ROOT, dump_json, file_hash

DEFAULT_MODEL='sentence-transformers/all-MiniLM-L6-v2'
def preferred_device(): return 'cuda' if torch.cuda.is_available() else 'cpu'
def synchronize():
    if torch.cuda.is_available(): torch.cuda.synchronize()

def model_location(model):
    path=Path(model)
    if path.exists(): return str(path)
    cached=ROOT/'checkpoints'/model.split('/')[-1]
    return str(cached) if cached.exists() else model

class Encoder(torch.nn.Module):
    """Official MiniLM mean-pooling + L2-normalization with shared weights."""
    def __init__(self, model=DEFAULT_MODEL, max_length=192, device=None, attention='eager'):
        super().__init__(); location=model_location(model)
        self.tokenizer=AutoTokenizer.from_pretrained(location)
        self.backbone=AutoModel.from_pretrained(location,attn_implementation=attention)
        self.max_length=max_length; self.device_name=device or preferred_device(); self.to(self.device_name)
    def forward(self,texts):
        t=self.tokenizer(texts,padding=True,truncation=True,max_length=self.max_length,return_tensors='pt').to(self.device_name)
        return self.embed_tokens(t)
    def embed_tokens(self,t):
        h=self.backbone(**t).last_hidden_state
        mask=t['attention_mask'].unsqueeze(-1).to(h.dtype)
        return F.normalize((h*mask).sum(1)/mask.sum(1).clamp_min(1),p=2,dim=1)
    @torch.inference_mode()
    def encode(self,texts,batch_size=64):
        self.eval(); batches=[]; offset=0
        while offset<len(texts):
            try:
                batches.append(self(texts[offset:offset+batch_size]).float().cpu().numpy()); offset+=batch_size
                if len(texts)>1000 and offset%8192==0: print(f'Encoded {min(offset,len(texts))}/{len(texts)}',flush=True)
            except torch.cuda.OutOfMemoryError:
                if batch_size==1: raise
                gc.collect(); torch.cuda.empty_cache(); batch_size=max(1,batch_size//2)
        return np.concatenate(batches,axis=0).astype('float32') if batches else np.zeros((0,384),dtype='float32')
    def save(self,path):
        path=Path(path); path.mkdir(parents=True,exist_ok=True)
        self.backbone.save_pretrained(path,safe_serialization=True); self.tokenizer.save_pretrained(path)
        # Also loadable by SentenceTransformer, preserving the pooling protocol.
        dump_json(path/'modules.json',[{'idx':0,'name':'0','path':'','type':'sentence_transformers.models.Transformer'},
                    {'idx':1,'name':'1','path':'1_Pooling','type':'sentence_transformers.models.Pooling'},
                    {'idx':2,'name':'2','path':'2_Normalize','type':'sentence_transformers.models.Normalize'}])
        dump_json(path/'sentence_bert_config.json',{'max_seq_length':self.max_length,'do_lower_case':False})
        dump_json(path/'1_Pooling/config.json',{'word_embedding_dimension':384,'pooling_mode_cls_token':False,
                    'pooling_mode_mean_tokens':True,'pooling_mode_max_tokens':False,'pooling_mode_mean_sqrt_len_tokens':False})

class Dense:
    def __init__(self,corpus,model=DEFAULT_MODEL,cache_dir=None,max_length=192):
        self.corpus=corpus; self.encoder=Encoder(model,max_length=max_length)
        self.index=faiss.IndexFlatIP(384); self.cache_dir=Path(cache_dir) if cache_dir else None
        fingerprint={'ids':[p['passage_id'] for p in corpus],'model':str(model_location(model)),
                     'max_length':max_length,'corpus_sha256':file_hash(ROOT/'data/processed/corpus.jsonl')}
        weights=Path(model_location(model))/'model.safetensors'
        fingerprint['weights_sha256']=file_hash(weights) if weights.exists() else None
        meta=self.cache_dir/'manifest.json' if self.cache_dir else None
        if meta and meta.exists() and (self.cache_dir/'index.faiss').exists() and json.loads(meta.read_text(encoding='utf-8'))==fingerprint:
            self.index=faiss.deserialize_index(np.frombuffer((self.cache_dir/'index.faiss').read_bytes(),dtype='uint8').copy())
        else:
            # Group similar lengths for less padding, then restore the original FAISS ID mapping.
            order=sorted(range(len(corpus)),key=lambda i: corpus[i].get('length_tokens',0))
            texts=[corpus[i]['title']+' [SEP] '+corpus[i]['text'] for i in order]
            embeddings=self.encoder.encode(texts)[np.argsort(order)]
            self.index.add(embeddings)
            if self.cache_dir:
                self.cache_dir.mkdir(parents=True,exist_ok=True)
                (self.cache_dir/'index.faiss').write_bytes(faiss.serialize_index(self.index).tobytes()); dump_json(meta,fingerprint)
    def search(self,query,k=100):
        emb=self.encoder.encode([query]); scores,idx=self.index.search(emb,min(k,len(self.corpus)))
        return [(self.corpus[int(i)]['passage_id'],float(s)) for i,s in zip(idx[0],scores[0]) if i>=0]

class CrossReranker:
    def __init__(self,model='cross-encoder/ms-marco-MiniLM-L6-v2',max_length=256):
        location=model_location(model); self.tokenizer=AutoTokenizer.from_pretrained(location)
        self.model=AutoModelForSequenceClassification.from_pretrained(location).to(preferred_device()).eval()
        self.max_length=max_length
    @torch.inference_mode()
    def rerank(self,query,ranked,lookup,batch_size=8):
        scores=[]
        for start in range(0,len(ranked),batch_size):
            batch=ranked[start:start+batch_size]
            t=self.tokenizer([query]*len(batch),[lookup[pid]['title']+' [SEP] '+lookup[pid]['text'] for pid,_ in batch],
                             padding=True,truncation=True,max_length=self.max_length,return_tensors='pt').to(preferred_device())
            scores.extend(self.model(**t).logits.flatten().float().cpu().tolist())
        return sorted([(pid,float(s)) for (pid,_),s in zip(ranked,scores)],key=lambda x:(-x[1],x[0]))
