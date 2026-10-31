"""Reuse the canonical DOCX renderer with Windows Word as the PDF converter.

The installed renderer requires LibreOffice, unavailable on this host. This
task-local adapter leaves skill files unchanged and replaces only conversion;
the original rasterize(), Poppler paths and page naming remain in use.
Requires desktop Microsoft Word; run using the bundled Python.
"""
import importlib.util,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
skill=Path('C:/Users/nqt00/.codex/plugins/cache/openai-primary-runtime/documents/26.1025.11240/skills/documents')
spec=importlib.util.spec_from_file_location('canonical_docx_renderer',skill/'render_docx.py'); renderer=importlib.util.module_from_spec(spec); spec.loader.exec_module(renderer)

def convert(doc_path,user_profile,convert_tmp_dir,stem,verbose=False):
    pdf=Path(convert_tmp_dir)/(stem+'.pdf')
    # Paths are supplied as script arguments, never interpolated shell code.
    subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'scripts/word_to_pdf.ps1'),
                    '-InputPath',str(doc_path),'-OutputPath',str(pdf)],check=True,capture_output=True,text=True)
    return str(pdf),'Converted by installed Microsoft Word COM; LibreOffice unavailable on this host.'
renderer.convert_to_pdf=convert
path=ROOT/'reports/BTL_IT5411_NaturalQuestions.docx'
pages=renderer.rasterize(str(path),str(ROOT/'.build/report_render'),144,verbose=True,emit_pdf=True)
import shutil
shutil.copy2(ROOT/'.build/report_render/BTL_IT5411_NaturalQuestions.pdf',ROOT/'reports/BTL_IT5411_NaturalQuestions.pdf')
print('Word PDF + canonical renderer:',len(pages),'pages')
