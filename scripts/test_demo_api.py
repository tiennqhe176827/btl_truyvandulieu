import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from gradio_client import Client
from src.common import ROOT,read_jsonl,dump_json
from src.evaluation.run import METHODS
query=read_jsonl(ROOT/'data/processed/queries_test.jsonl')[0]['query']
client=Client('http://127.0.0.1:7860',verbose=False)
checks=[]
for code,name in METHODS.items():
    left,right,timing=client.predict(query,code+' '+name,3,False,api_name='/search')
    assert 'Wikipedia nguồn' in left and '<article' in left and code in left
    assert right=='' and json.loads(timing)['selected_ms']>0
    checks.append({'method':code,'returned_passages':left.count('<article'),'timing':json.loads(timing)})
left,right,timing=client.predict(query,'E4 MiniLM Hard',3,True,api_name='/search')
assert 'E4' in left and 'E2' in right
dump_json(ROOT/'results/demo_api_checks.json',{'status':'passed','url':'http://127.0.0.1:7860','query':query,'methods':checks,'before_after_comparison':True,
 'scope':'Local API integration; UI verification is recorded separately; demo timing is not the experiment benchmark.'})
print('Passed all six methods and E4/E2 comparison')
