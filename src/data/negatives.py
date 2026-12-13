"""Filters shared by both hard negative pools."""
from src.common import normal, terms


def safe_negative(q,p,positive_passages,*,allow_same_document=False):
    if p['split']!='train' or (not allow_same_document and p['document_id']==q['document_id']): return False
    text=' '+normal(p['text'])+' '
    if any(' '+ans+' ' in text for ans in q['short_answers']): return False
    if p['passage_id'] in q['positive_ids']: return False
    pt=set(terms(p['text']))
    for pos in positive_passages:
        if p['text_hash']==pos['text_hash']: return False
        a=set(terms(pos['text']))
        if len(pt&a)/max(1,len(pt|a))>.5: return False
    return True
