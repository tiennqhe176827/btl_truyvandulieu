"""Fail loudly on missing data, changed corpora, fake/untrained runs or artifacts."""
import sys,json,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.common import ROOT,read_jsonl,dump_json,file_hash
from src.evaluation.metrics import aggregate,query_metrics
from src.data.prepare import leakage_audit
corpus=read_jsonl(ROOT/'data/processed/corpus.jsonl'); queries=read_jsonl(ROOT/'data/processed/queries.jsonl')
leakage_audit(corpus,queries)
hashes={}; measured={}
for split in ['validation','test']:
    qids={q['query_id'] for q in queries if q['split']==split}
    qlookup={q['query_id']:q for q in queries if q['split']==split}
    for n in range(1,7):
        folder=ROOT/'results'/split; metric=json.loads((folder/f'E{n}_metrics.json').read_text(encoding='utf-8'))
        rankings=read_jsonl(folder/f'E{n}_rankings.jsonl')
        assert metric['corpus_sha256']==file_hash(ROOT/'data/processed/corpus.jsonl')
        assert metric['queries_sha256']==file_hash(ROOT/'data/processed'/f'queries_{split}.jsonl')
        assert {r['query_id'] for r in rankings}==qids
        for row in rankings:
            assert set(row['positive_ids'])==set(qlookup[row['query_id']]['positive_ids'])
            ids=[p['passage_id'] for p in row['ranking']]
            assert len(ids)==len(set(ids))
        recomputed=aggregate([query_metrics([x['passage_id'] for x in r['ranking']],qlookup[r['query_id']]['positive_ids']) for r in rankings])
        for name,value in recomputed.items(): assert abs(value-metric[name])<1e-10,(n,name)
        measured[f'{split}_E{n}']=True
for arm in ['random','hard']:
    summary=json.loads((ROOT/f'checkpoints/{arm}/training_summary.json').read_text(encoding='utf-8'))
    assert summary['status']=='trained' and summary['optimizer_updates']>0 and summary['parameter_delta_l2_last_vs_pretrained']>0
    assert (ROOT/f'checkpoints/{arm}/best/model.safetensors').exists()
    assert (ROOT/f'checkpoints/{arm}/resume.pt').exists()
    hashes[arm+'_best_weights']=file_hash(ROOT/f'checkpoints/{arm}/best/model.safetensors')
cases=read_jsonl(ROOT/'results/error_cases.jsonl'); assert len(cases)>=20 and len({c['query_id'] for c in cases})>=20
api=json.loads((ROOT/'results/demo_api_checks.json').read_text(encoding='utf-8')); assert api['status']=='passed' and len(api['methods'])==6
ui=json.loads((ROOT/'results/demo_verification.json').read_text(encoding='utf-8')); assert ui['status']=='passed'
visual=json.loads((ROOT/'results/visual_qa.json').read_text(encoding='utf-8')); assert visual['status']=='passed'
artifacts=['reports/BTL_IT5411_NaturalQuestions.docx','reports/BTL_IT5411_NaturalQuestions.pdf',
           'slides/BTL_IT5411_NaturalQuestions.pptx','slides/BTL_IT5411_NaturalQuestions.pdf',
           'slides/DEFENSE_SCRIPT.md','README.md','WORK_PLAN.md']
for name in artifacts:
    path=ROOT/name; assert path.exists() and path.stat().st_size>100,name; hashes[name]=file_hash(path)
    if name in visual['sha256']: assert hashes[name]==visual['sha256'][name],'Visual QA is stale: '+name
with zipfile.ZipFile(ROOT/artifacts[2]) as z:
    slides=[p for p in z.namelist() if p.startswith('ppt/slides/slide') and p.endswith('.xml')]
    assert len(slides)==15
    notes=[p for p in z.namelist() if p.startswith('ppt/notesSlides/notesSlide') and p.endswith('.xml')]
    assert len(notes)==15
with zipfile.ZipFile(ROOT/artifacts[0]) as z:
    text=z.read('word/document.xml').decode(); assert 'Chương 5' in text and '650' in text
dump_json(ROOT/'results/verification.json',{'status':'passed','measured_experiments':measured,'unique_error_cases':len(cases),'sha256':hashes,
     'limits':['Full 10k-20k training not run','One training seed','No Cross-Encoder fine-tuning','Partial long-answer qrels; not official NQ test']})
print('Verified data, trained weights, 12 evaluation files, 20 cases, 15 slides and deliverables')
