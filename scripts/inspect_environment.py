import json, os, platform, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import torch
from src.common import ROOT,dump_json
def ps(cmd):
    return subprocess.check_output(['powershell','-NoProfile','-Command',cmd],encoding='utf-8',errors='replace').strip()
record={'platform':platform.platform(),'python':sys.version,'executable':sys.executable,'cpu':platform.processor(),
        'logical_cpus':os.cpu_count(),'torch':torch.__version__,'cuda_available':torch.cuda.is_available(),'torch_cuda':torch.version.cuda,
        'storage_free_bytes':shutil.disk_usage(ROOT).free,'memory':ps('Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory | ConvertTo-Json'),
        'cpu_detail':ps('Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors | ConvertTo-Json'),
        'nvidia_smi':subprocess.check_output(['nvidia-smi'],encoding='utf-8',errors='replace')}
if torch.cuda.is_available(): record['gpu']={'name':torch.cuda.get_device_name(0),'total_vram_bytes':torch.cuda.get_device_properties(0).total_memory}
dump_json(ROOT/'results/environment.json',record)
print(json.dumps(record,indent=2,ensure_ascii=False))
