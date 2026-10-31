"""Recover embeddings from the interrupted FAISS Unicode-path write.

This script is specific to the saved pilot. It verifies sampled vectors against
the current encoder and records the corpus/weight fingerprints before recovery.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np,faiss
from src.common import ROOT,read_jsonl,dump_json,file_hash,seed_all
from src.retrieval.dense import Encoder,model_location,DEFAULT_MODEL
seed_all(); corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); folder=ROOT/'results/indices/E2'
emb=np.load(folder/'embeddings.npy'); assert emb.shape==(len(corpus),384)
indices=[0,len(corpus)//2,len(corpus)-1]; model=Encoder()
actual=model.encode([corpus[i]['title']+' [SEP] '+corpus[i]['text'] for i in indices])
error=float(np.max(np.abs(actual-emb[indices]))); assert error<3e-5,error
assert np.allclose(np.linalg.norm(emb,axis=1),1,atol=1e-5)
fingerprint={'ids':[p['passage_id'] for p in corpus],'model':str(model_location(DEFAULT_MODEL)),
             'max_length':192,'corpus_sha256':file_hash(ROOT/'data/processed/corpus.jsonl'),
             'weights_sha256':file_hash(Path(model_location(DEFAULT_MODEL))/'model.safetensors')}
index=faiss.IndexFlatIP(384); index.add(emb)
(folder/'index.faiss').write_bytes(faiss.serialize_index(index).tobytes()); dump_json(folder/'manifest.json',fingerprint)
dump_json(ROOT/'results/index_recovery.json',{'reason':'FAISS narrow C file API does not handle Vietnamese Windows paths',
          'solution':'serialize/deserialize index through Python Unicode-aware bytes IO','sample_indices':indices,'max_absolute_vector_error':error,
          'embedding_shape':list(emb.shape),'weights_sha256':fingerprint['weights_sha256'],'corpus_sha256':fingerprint['corpus_sha256']})
print('Recovered',emb.shape,'max sample error',error)
