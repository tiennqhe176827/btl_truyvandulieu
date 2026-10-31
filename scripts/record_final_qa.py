"""Record the completed AI visual review; does not replace visual inspection.

The review was performed on all final Word/PowerPoint PDF page renders in the
authoring session. Run only after reviewing any newly generated artifacts.
"""
import sys, json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.common import dump_json, file_hash

now = datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat()
artifacts = [
    'reports/BTL_IT5411_NaturalQuestions.docx',
    'reports/BTL_IT5411_NaturalQuestions.pdf',
    'slides/BTL_IT5411_NaturalQuestions.pptx',
    'slides/BTL_IT5411_NaturalQuestions.pdf',
]
report_pages = len(PdfReader(ROOT / artifacts[1]).pages)
slide_pages = len(PdfReader(ROOT / artifacts[3]).pages)
assert (report_pages, slide_pages) == (26, 15)
assert all((ROOT / f'.build/report_render/page-{i}.png').exists() for i in range(1, 27))
assert all((ROOT / f'.build/slide_pdf_render/slide0001-{i:02}.png').exists() for i in range(1, 16))
dump_json(ROOT / 'results/visual_qa.json', {
    'status': 'passed', 'recorded_at': now,
    'reviewer': 'AI assistant visual inspection; not independent human approval',
    'report_pages_reviewed': list(range(1, 27)),
    'slide_pages_reviewed': list(range(1, 16)),
    'rendering': {
        'report': 'Installed Microsoft Word PDF export, then canonical render_docx rasterization with Poppler',
        'slides': 'Installed Microsoft PowerPoint PDF export, then Poppler rasterization',
    },
    'checks': ['Vietnamese glyphs and readable text', 'No visible clipping or overlaps',
               'Consistent report tables and slide layouts',
               'Real experiment charts and declared pilot limits',
               '20 grouped error cases and 15 slides with speaker notes'],
    'sha256': {p: file_hash(ROOT / p) for p in artifacts},
    'presentation_validation': 'results/presentation_validation.json',
    'limits': ['Visual inspection does not constitute scientific peer review',
               'Rendered equations are images in DOCX',
               'No claim of manual GUI editing by students'],
})
observation = (ROOT / 'results/demo_ui_observation.txt').read_text(encoding='utf-8')
assert all(s in observation for s in ['E4 MiniLM Hard', 'E2 Pretrained MiniLM',
                                    'Điểm 0.6592', 'Wikipedia nguồn', 'Trade winds'])
assert (ROOT / 'results/demo_screenshot.png').stat().st_size > 1000
api = json.loads((ROOT / 'results/demo_api_checks.json').read_text(encoding='utf-8'))
assert api['status'] == 'passed' and len(api['methods']) == 6
dump_json(ROOT / 'results/demo_verification.json', {
    'status': 'passed', 'recorded_at': now, 'url': 'http://127.0.0.1:7860',
    'query': 'what purpose did seasonal monsoon winds have on trade',
    'ui_methods': ['E4', 'E2'], 'ui_top_k': 5,
    'observed': ['Query and selected method', 'Before/after columns',
                 'Rank, passage text, score, passage ID and Wikipedia URL',
                 'Synchronized latency: selected 67.71 ms, comparison 59.41 ms'],
    'screenshot': 'results/demo_screenshot.png',
    'observation': 'results/demo_ui_observation.txt',
    'api_checks': 'results/demo_api_checks.json',
    'limits': ['UI timing is an individual demo request, not the evaluation benchmark'],
})
print('Recorded 26 report pages, 15 slides and observed Gradio results')
