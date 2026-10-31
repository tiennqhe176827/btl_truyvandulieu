"""Pin and locally download only required inference weights, without remote code."""
import json, os, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.common import ROOT, dump_json, file_hash
from src.data.acquire import request

for model in ['sentence-transformers/all-MiniLM-L6-v2','cross-encoder/ms-marco-MiniLM-L6-v2']:
    with request('https://huggingface.co/api/models/'+model) as r: info=json.load(r)
    revision=info['sha']; folder=ROOT/'checkpoints'/model.split('/')[-1]; folder.mkdir(parents=True,exist_ok=True)
    available={s['rfilename'] for s in info['siblings']}
    files=['config.json','tokenizer.json','tokenizer_config.json','special_tokens_map.json','vocab.txt',
           'model.safetensors','sentence_bert_config.json','modules.json','1_Pooling/config.json','config_sentence_transformers.json']
    if 'model.safetensors' not in available: files.append('pytorch_model.bin')
    hashes={}
    for name in files:
        if name not in available: continue
        target=folder/name; target.parent.mkdir(parents=True,exist_ok=True)
        if not target.exists():
            print(model,name,flush=True)
            route='resolve' if name.endswith(('.safetensors','.bin')) else 'raw'
            with request(f'https://huggingface.co/{model}/{route}/{revision}/{name}') as response, open(str(target)+'.tmp','wb') as f:
                while b:=response.read(1024**2): f.write(b)
            os.replace(str(target)+'.tmp',target)
        hashes[name]=file_hash(target)
    dump_json(folder/'source_manifest.json',{'model':model,'revision':revision,'sha256':hashes})
    print('Downloaded',model,revision,flush=True)
