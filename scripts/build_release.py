"""Package the 20-epoch experiment without runtimes, duplicate indexes or resumes."""
import sys,zipfile,json,hashlib,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.common import dump_json,file_hash
verification=json.loads((ROOT/'results/v2/audit.json').read_text(encoding='utf-8'))
assert verification['status']=='passed','Run final verification first'
assert json.loads((ROOT/'results/v2/demo.json').read_text(encoding='utf-8'))['status']=='passed'
for split, digest in verification['hashes'].items():
    assert file_hash(ROOT/f'results/v2/{split}/comparison.json')==digest
for stage in ('cross','dense'):
    folder=ROOT/'checkpoints/v2'/stage
    assert len(json.loads((folder/'epochs.json').read_text(encoding='utf-8')))==20
    assert file_hash(folder/'best/model.safetensors')==json.loads((folder/'selection.json').read_text(encoding='utf-8'))['weights']
release=ROOT/'BTL_IT5411_NaturalQuestions_V2.zip'
excluded_dirs={'.git','.venv','.venv_ml','.pytest_cache','__pycache__','.build','http_cache','indices','last'}
allowed_roots={'src','scripts','configs','tests','data','checkpoints','results','reports','slides'}
files=[]
for current,dirs,names in os.walk(ROOT):
    current=Path(current)
    dirs[:]=[d for d in dirs if d not in excluded_dirs and (current!=ROOT or d in allowed_roots)]
    if current==ROOT/'checkpoints/v2':
        dirs[:]=[d for d in dirs if d not in {'initial','continuation','final'}]
    for name in names:
        p=current/name; relative=p.relative_to(ROOT)
        if relative.as_posix()=='results/v2/release_manifest.json': continue
        if p.suffix in {'.whl','.pt','.pyc','.tmp','.log'} or p==release: continue
        if len(relative.parts)==1 and p.suffix not in {'.md','.txt','.yaml','.toml','.ini'} and p.name!='.gitignore': continue
        files.append((p,relative.as_posix()))
with zipfile.ZipFile(release,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as archive:
    for p,name in sorted(files,key=lambda x:x[1]): archive.write(p,'project/'+name)
with zipfile.ZipFile(release,'r') as archive:
    bad=archive.testzip(); assert bad is None,bad
dump_json(ROOT/'results/v2/release_manifest.json',{'archive':release.name,'size_bytes':release.stat().st_size,
 'sha256':file_hash(release),'files':len(files),'includes':['raw NQ subset','processed corpus and qrels','training pools',
 'pretrained models and best fine-tuned weights','source code','configs','metrics and rankings','reports'],
 'excludes':['Python environments and install wheels','duplicate dense embeddings/FAISS caches','intermediate checkpoints','private build and visual QA PNGs']})
print(release,release.stat().st_size,len(files))
