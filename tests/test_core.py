import math
import pytest
from src.data.prepare import extract_passages,relevance,partition_docs,leakage_audit,as_records,clean_text,document_key
from src.data.negatives import safe_negative
from src.evaluation.metrics import query_metrics,aggregate
from src.retrieval.hybrid import rrf

def example():
    tokens=[{'token':'<P>','is_html':True,'start_byte':0,'end_byte':3}]
    tokens.extend({'token':f'word{i}','is_html':False,'start_byte':4+i*7,'end_byte':10+i*7} for i in range(40))
    tokens.append({'token':'</P>','is_html':True,'start_byte':284,'end_byte':288})
    return {'id':'q1','document':{'title':'Example','url':'https://en.wikipedia.org/wiki/Example?oldid=4','tokens':tokens,'html':'unused'},
            'question':{'text':'example question'},'long_answer_candidates':[{'start_token':0,'end_token':42,'top_level':True}],
            'annotations':[{'long_answer':{'start_token':0,'end_token':42},'short_answers':[]}]}

def test_offsets_before_cleaning():
    p=extract_passages(example(),max_tokens=25,overlap=5,min_tokens=5)
    assert [(x['start_token'],x['end_token']) for x in p]==[(1,26),(21,41)]
    assert p[0]['start_byte']==4 and p[0]['end_byte']==178
    assert '<P>' not in p[0]['text'] and 'word0' in p[0]['text']
    assert len(relevance(example(),p))==2

def test_null_long_answer():
    r=example(); r['annotations'][0]['long_answer']={'start_token':-1,'end_token':-1}
    assert relevance(r,extract_passages(r))==[]

def test_partial_overlap_is_not_positive():
    r=example(); r['annotations'][0]['long_answer']={'start_token':5,'end_token':30}
    assert relevance(r,extract_passages(r))==[]

def test_columnar_sequences():
    assert as_records({'token':['a','b'],'is_html':[False,True]})==[{'token':'a','is_html':False},{'token':'b','is_html':True}]

def test_normalization():
    assert clean_text([{'token':'Tom&nbsp;&amp; Jerry','is_html':False}])=='Tom & Jerry'
    assert document_key('https://en.wikipedia.org/wiki/New_York?oldid=23')=='/wiki/new york'
    assert document_key('https://en.wikipedia.org//w/index.php?title=New_York&amp;oldid=23')=='/wiki/new york'

def test_group_partition_blocks_repeated_document():
    r=example(); split=partition_docs([r],[r]); assert split['/wiki/example'] in ['test','validation']

def test_metrics_multiple_positives_not_hit_rate():
    m=query_metrics(['a','x','b'],['a','b'])
    assert m['Recall@1']==.5 and m['Hit@1']==1 and m['Recall@5']==1
    assert m['MRR@100']==1 and m['MAP@100']==pytest.approx((1+2/3)/2)

def test_duplicate_rankings_do_not_inflate():
    m=query_metrics(['a','a','a'],['a','b']); assert m['Recall@5']==.5 and m['MAP@100']==.5

def test_empty_relevance_excluded():
    with pytest.raises(ValueError): query_metrics(['a'],[])
    with pytest.raises(ValueError): aggregate([])

def test_rank_cutoff():
    m=query_metrics(['x']*101+['a'],['a'],depth=1); assert m['MRR@1']==0

def test_ndcg():
    assert query_metrics(['x','a'],['a'])['nDCG@10']==pytest.approx(1/math.log2(3))

def test_leakage_detects_documents_and_text():
    p={'document_id':'d','text_hash':'h','split':'train'}
    with pytest.raises(AssertionError): leakage_audit([p,{**p,'split':'test'}],[])
    with pytest.raises(AssertionError): leakage_audit([p,{**p,'document_id':'other','split':'validation'}],[])

def test_leakage_detects_query_duplicates():
    with pytest.raises(AssertionError): leakage_audit([], [{'query':'Same?','split':'train'},{'query':'same','split':'test'}])

def test_negative_answer_filter_and_partition():
    q={'document_id':'doc','positive_ids':['pos'],'short_answers':['new york']}
    p={'document_id':'other','split':'train','text':'It is New York City.','passage_id':'neg','text_hash':'h'}
    assert not safe_negative(q,p,[])
    assert not safe_negative(q,{**p,'text':'London','split':'test'},[])
    assert safe_negative(q,{**p,'text':'The city of London is in England'},[])

def test_rrf_duplicate_and_order():
    result=rrf([[('a',100),('b',10)],[('b',.9),('c',.8)]])
    assert result[0][0]=='b'
    assert dict(rrf([[('a',1),('a',2)]]))['a']==pytest.approx(1/61)

def test_faiss_unicode_serialization(tmp_path):
    import numpy as np,faiss
    embeddings=np.array([[1,0,0],[0,1,0]],dtype='float32')
    index=faiss.IndexFlatIP(3); index.add(embeddings)
    path=tmp_path/'chỉ_mục_đoạn_văn.faiss'; path.write_bytes(faiss.serialize_index(index).tobytes())
    restored=faiss.deserialize_index(np.frombuffer(path.read_bytes(),dtype='uint8').copy())
    scores,ids=restored.search(embeddings[:1],2)
    assert ids.tolist()==[[0,1]] and scores[0,0]==1
