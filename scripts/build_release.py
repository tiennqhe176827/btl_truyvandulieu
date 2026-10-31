"""Package the reproducible pilot without runtimes, duplicate indexes or resumes."""
import sys,zipfile,json,hashlib,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.common import dump_json,file_hash
verification=json.loads((ROOT/'results/verification.json').read_text(encoding='utf-8'))
assert verification['status']=='passed','Run final verification first'
release=ROOT/'BTL_IT5411_NaturalQuestions_Pilot.zip'
excluded_dirs={'.git','.venv','.venv_ml','.pytest_cache','__pycache__','.build','http_cache','indices','last'}
allowed_roots={'src','scripts','configs','tests','data','checkpoints','results','reports','slides'}
files=[]
for current,dirs,names in os.walk(ROOT):
    current=Path(current)
    dirs[:]=[d for d in dirs if d not in excluded_dirs and (current!=ROOT or d in allowed_roots)]
    for name in names:
        p=current/name; relative=p.relative_to(ROOT)
        if p.suffix in {'.whl','.pt','.pyc','.tmp'} or p==release: continue
        if len(relative.parts)==1 and p.suffix not in {'.md','.txt','.yaml','.toml','.ini'} and p.name!='.gitignore': continue
        files.append((p,relative.as_posix()))
with zipfile.ZipFile(release,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1,allowZip64=True) as archive:
    for p,name in sorted(files,key=lambda x:x[1]): archive.write(p,'project/'+name)
with zipfile.ZipFile(release,'r') as archive:
    bad=archive.testzip(); assert bad is None,bad
dump_json(ROOT/'results/release_manifest.json',{'archive':release.name,'size_bytes':release.stat().st_size,
 'sha256':file_hash(release),'files':len(files),'includes':['raw pilot snapshots','processed corpus and qrels','training triplets',
 'pretrained models and best fine-tuned weights','source code','configs','metrics/rankings/logs','reports/slides'],
 'excludes':['Python environments and install wheels','duplicate dense embeddings/FAISS caches','last/resume checkpoints retained locally','private build and visual QA PNGs']})
print(release,release.stat().st_size,len(files))
