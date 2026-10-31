"""Matched paired-negative fine-tuning with explicit two-candidate contrastive loss.

No in-batch negatives: accumulation only changes the optimizer batch, not the
negative pool. An OOM restarts the current epoch from its saved state with half
the microbatch and twice accumulation; a microbatch of one fails explicitly.
"""
import argparse, gc, json, math, random, time
from pathlib import Path
import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader
import yaml
from src.common import ROOT, seed_all, read_jsonl, dump_json, write_jsonl, file_hash
from src.retrieval.dense import Encoder,Dense,synchronize
from src.evaluation.metrics import aggregate,query_metrics

@torch.inference_mode()
def validate(model,corpus,queries):
    import faiss
    model.eval(); emb=model.encode([p['title']+' [SEP] '+p['text'] for p in corpus]); index=faiss.IndexFlatIP(384); index.add(emb)
    qemb=model.encode([q['query'] for q in queries]); _,idx=index.search(qemb,min(100,len(corpus)))
    ms=[query_metrics([corpus[int(i)]['passage_id'] for i in ranking],q['positive_ids']) for q,ranking in zip(queries,idx)]
    return aggregate(ms)

def collate(batch): return batch

def train(cfg,arm,resume=False):
    seed=cfg['seed']; seed_all(seed); out=ROOT/'checkpoints'/arm; out.mkdir(parents=True,exist_ok=True)
    data_path=ROOT/'data/processed'/f'train_{arm}.jsonl'; rows=read_jsonl(data_path)
    if not rows: raise ValueError('No training triplets')
    corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); validation=read_jsonl(ROOT/'data/processed/queries_validation.jsonl')
    model=Encoder(max_length=cfg['max_length']); device=model.device_name
    if cfg['gradient_checkpointing']: model.backbone.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    optimizer=torch.optim.AdamW(model.parameters(),lr=cfg['learning_rate'],weight_decay=cfg['weight_decay'])
    use_amp=device=='cuda' and cfg['mixed_precision']; scaler=torch.amp.GradScaler('cuda',enabled=use_amp)
    micro=cfg['batch_size']; accum=cfg['gradient_accumulation']; logs=[]; epoch_logs=[]; best=-1; start_epoch=0; updates=0
    if resume and (out/'resume.pt').exists():
        state=torch.load(out/'resume.pt',map_location=device,weights_only=False)
        model.load_state_dict(state['model']); optimizer.load_state_dict(state['optimizer']); scaler.load_state_dict(state['scaler'])
        start_epoch=state['epoch']; best=state['best']; updates=state['updates']; logs=state['logs']; epoch_logs=state['epoch_logs']
        micro=state.get('micro',micro); accum=state.get('accum',accum)
    config={**cfg,'arm':arm,'device':device,'train_rows':len(rows),'train_data_sha256':file_hash(data_path),
            'corpus_sha256':file_hash(ROOT/'data/processed/corpus.jsonl'),'loss':'two-candidate softmax on cosine/temperature; no in-batch negatives'}
    dump_json(out/'run_config.json',config)
    if device=='cuda': torch.cuda.reset_peak_memory_stats()
    synchronize(); started=time.perf_counter()
    for epoch in range(start_epoch,cfg['epochs']):
        # Persist rollback on CPU to avoid doubling VRAM, and deterministic replay.
        rollback={'model':{k:v.detach().cpu().clone() for k,v in model.state_dict().items()},
                  'optimizer':optimizer.state_dict(),'scaler':scaler.state_dict(),'updates':updates}
        torch.save(rollback,out/'epoch_start.pt')
        while True:
            try:
                seed_all(seed+epoch); model.train(); optimizer.zero_grad(set_to_none=True)
                loader=DataLoader(rows,batch_size=micro,shuffle=True,num_workers=0,collate_fn=collate,
                                  generator=torch.Generator().manual_seed(seed+epoch))
                total=len(loader); epoch_steps=[]; pending=[]
                for step,batch in enumerate(loader):
                    texts=[r['query'] for r in batch]+[r['positive_passage'] for r in batch]+[r['negative_passage'] for r in batch]
                    # Normalize by actual window length for the final partial window.
                    window=min(accum,total-(step//accum)*accum)
                    with torch.autocast(device_type=device,dtype=torch.float16,enabled=use_amp):
                        embeddings=model(texts); q,pos,neg=embeddings.chunk(3)
                        logits=torch.stack([(q*pos).sum(1),(q*neg).sum(1)],1)/cfg['temperature']
                        loss=F.cross_entropy(logits,torch.zeros(len(batch),device=device,dtype=torch.long))
                    if not torch.isfinite(loss): raise RuntimeError('Nonfinite training loss')
                    scaler.scale(loss/window).backward(); epoch_steps.append(float(loss.detach().cpu()))
                    if (step+1)%accum==0 or step+1==total:
                        scaler.unscale_(optimizer); grad=torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
                        old_scale=scaler.get_scale(); scaler.step(optimizer); scaler.update(); optimizer.zero_grad(set_to_none=True)
                        skipped=scaler.get_scale()<old_scale
                        if not skipped: updates+=1
                        pending.append({'epoch':epoch+1,'update':updates,'loss':float(np.mean(epoch_steps[-window:])),
                                        'grad_norm':float(grad) if torch.isfinite(grad) else None,'amp_update_skipped':skipped,
                                        'microbatch':micro,'accumulation':accum})
                        if updates%10==0: print(arm,'epoch',epoch+1,'update',updates,'loss',pending[-1]['loss'],flush=True)
                logs.extend(pending); break
            except torch.cuda.OutOfMemoryError:
                if micro<=1: raise RuntimeError('OOM at microbatch 1; reduce max_length in config')
                optimizer.zero_grad(set_to_none=True); gc.collect(); torch.cuda.empty_cache()
                rollback=torch.load(out/'epoch_start.pt',map_location=device,weights_only=False)
                model.load_state_dict(rollback['model']); optimizer.load_state_dict(rollback['optimizer']); scaler.load_state_dict(rollback['scaler'])
                updates=rollback['updates']; micro=max(1,micro//2); accum*=2
                print('OOM: restarting epoch with',micro,accum,flush=True)
        val=validate(model,corpus,validation); value=val['MRR@100']
        epoch_logs.append({'epoch':epoch+1,'mean_loss':float(np.mean(epoch_steps)),'validation':val,'updates':updates})
        model.save(out/'last')
        if value>best:
            best=value; model.save(out/'best'); dump_json(out/'best/selection.json',{'epoch':epoch+1,'validation_MRR@100':value,'selection':'validation only'})
        write_jsonl(out/'training_loss.jsonl',logs); dump_json(out/'epochs.json',epoch_logs)
        torch.save({'model':model.state_dict(),'optimizer':optimizer.state_dict(),'scaler':scaler.state_dict(),
                    'epoch':epoch+1,'best':best,'updates':updates,'logs':logs,'epoch_logs':epoch_logs,'micro':micro,'accum':accum},out/'resume.pt')
        print(arm,'epoch complete',epoch+1,json.dumps(val),flush=True)
    synchronize(); elapsed=time.perf_counter()-started
    # Genuine parameter-change evidence against original weights; not a claim of improvement.
    origin=Encoder(max_length=cfg['max_length'],device='cpu')
    change=sum((v.detach().cpu().float()-origin.state_dict()[k].float()).square().sum().item() for k,v in model.state_dict().items())**.5
    dump_json(out/'training_summary.json',{'status':'trained','arm':arm,'optimizer_updates':updates,'epochs':cfg['epochs'],
        'wall_seconds_this_invocation':elapsed,'peak_allocated_gpu_mib':torch.cuda.max_memory_allocated()/1024**2 if device=='cuda' else 0,
        'peak_reserved_gpu_mib':torch.cuda.max_memory_reserved()/1024**2 if device=='cuda' else 0,
        'best_validation_MRR@100':best,'parameter_delta_l2_last_vs_pretrained':change,'final_microbatch':micro,'final_accumulation':accum,
        'notes':'GPU figures are torch allocator peaks, not full nvidia-smi device/process usage. Resume timing is per invocation.'})

def main():
    p=argparse.ArgumentParser(); p.add_argument('--arm',choices=['random','hard'],required=True); p.add_argument('--config',default='configs/pilot.yaml'); p.add_argument('--resume',action='store_true')
    a=p.parse_args(); cfg=yaml.safe_load(Path(a.config).read_text(encoding='utf-8')); train(cfg['training'],a.arm,a.resume)
if __name__=='__main__': main()
