from pathlib import Path
import hashlib, json, random, re
ROOT = Path(__file__).resolve().parents[1]

def read_jsonl(path):
    return list(iter_jsonl(path))

def iter_jsonl(path):
    with open(path, encoding='utf-8') as f:
        for s in f:
            if s.strip(): yield json.loads(s)

def write_jsonl(path, rows):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as f:
        for row in rows: f.write(json.dumps(row, ensure_ascii=False) + '\n')

def dump_json(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')

def digest(text): return hashlib.sha256(text.encode('utf-8')).hexdigest()
def file_hash(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def terms(text): return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())
def normal(text): return ' '.join(terms(text))
def seed_all(seed=5411):
    random.seed(seed)
    import numpy as np, torch
    np.random.seed(seed); torch.manual_seed(seed)
    if torch.cuda.is_available(): torch.cuda.manual_seed_all(seed)
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    torch.set_num_threads(6)
