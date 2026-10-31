"""Integration check against SentenceTransformer's actual mean-pooling modules."""
import sys,gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,torch
from sentence_transformers import SentenceTransformer
from src.retrieval.dense import Encoder
from src.common import ROOT,dump_json,seed_all,file_hash
seed_all(); texts=['Who wrote this book?','Example title [SEP] A book about natural language processing.','An unrelated passage.']
results={}
for name in ['all-MiniLM-L6-v2','random/best','hard/best']:
    path=ROOT/'checkpoints'/name
    own=Encoder(str(path),max_length=192,device='cpu'); reference=SentenceTransformer(str(path),device='cpu'); reference.max_seq_length=192
    a=own.encode(texts,batch_size=3); b=reference.encode(texts,normalize_embeddings=True)
    error=float(np.abs(a-b).max()); assert error<2e-5,(name,error)
    assert a.shape==(3,384) and np.allclose(np.linalg.norm(a,axis=1),1,atol=1e-6)
    results[name]={'max_absolute_error_vs_sentence_transformers':error,'shape':list(a.shape),'weights_sha256':file_hash(path/'model.safetensors')}
    del own,reference; gc.collect()
assert results['random/best']['weights_sha256']!=results['all-MiniLM-L6-v2']['weights_sha256']
assert results['hard/best']['weights_sha256']!=results['all-MiniLM-L6-v2']['weights_sha256']
dump_json(ROOT/'results/model_conformance.json',{'status':'passed','device':'cpu','models':results})
print(results)
