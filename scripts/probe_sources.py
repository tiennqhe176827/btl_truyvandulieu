"""Inspect the exact public dataset without loading its full contents."""
import json, urllib.request, time, pathlib, gzip, io

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / 'results' / 'source_probe'
OUT.mkdir(parents=True, exist_ok=True)
REV = '440f897b86f89278e310fc28e6f5d57df5fc3039'

def get(url, headers=None):
    for i in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=45)
        except Exception:
            if i == 4: raise
            time.sleep(i + 1)

if __name__ == '__main__':
    for name in ['dataset_info.json', 'README.md', 'train/state.json', 'validation/state.json']:
        try:
            with get(f'https://huggingface.co/datasets/rongzhangibm/NaturalQuestionsV2/raw/{REV}/{name}') as r:
                data = r.read()
            (OUT / name.replace('/', '_')).write_bytes(data)
            print(name, len(data), data[:200], flush=True)
        except Exception as e: print(name, repr(e), flush=True)
    for name in ['train/dataset.arrow.00.gz','validation/dataset.arrow']:
        try:
            with get(f'https://huggingface.co/datasets/rongzhangibm/NaturalQuestionsV2/resolve/{REV}/{name}', {'Range':'bytes=0-1048575'}) as r:
                data = r.read(1048576)
                print(name, r.status, dict(r.headers), data[:24], flush=True)
            (OUT / name.replace('/', '_')).write_bytes(data)
        except Exception as e: print(name, repr(e), flush=True)
