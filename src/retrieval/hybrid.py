def rrf(rankings,k=60,limit=100):
    if k<0: raise ValueError('RRF k must be nonnegative')
    scores={}
    for ranking in rankings:
        seen=set()
        for rank,(pid,_) in enumerate(ranking,1):
            if pid in seen: continue
            seen.add(pid); scores[pid]=scores.get(pid,0)+1/(k+rank)
    return sorted(scores.items(),key=lambda x:(-x[1],x[0]))[:limit]
