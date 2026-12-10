"""Dependency-free deterministic evaluation utilities for PA4."""
import json,re,string,hashlib,time
from pathlib import Path
from collections import Counter

def load_jsonl(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]

def normalize(text):
    text=text.lower().strip()
    text=''.join(ch for ch in text if ch not in string.punctuation)
    return ' '.join(text.split())

def exact_match(pred,ref): return int(normalize(pred)==normalize(ref))

def token_f1(pred,ref):
    p=normalize(pred).split(); r=normalize(ref).split()
    if not p or not r:return 1.0 if p==r else 0.0
    overlap=sum((Counter(p)&Counter(r)).values())
    if not overlap:return 0.0
    precision=overlap/len(p);recall=overlap/len(r)
    return 2*precision*recall/(precision+recall)

def citations_valid(prediction, allowed_source_ids):
    citations=prediction.get('citations',[])
    return bool(citations) and all(x in allowed_source_ids for x in citations)

def score_records(golden,predictions):
    by_id={x['id']:x for x in predictions}
    if len(by_id)!=len(predictions):raise ValueError('Duplicate prediction IDs')
    rows=[]
    for g in golden:
        if g['id'] not in by_id:raise ValueError(f"Missing prediction: {g['id']}")
        pred=by_id[g['id']]
        rows.append({'id':g['id'], 'exact_match':exact_match(pred['answer'],g['reference_answer']),
            'token_f1':round(token_f1(pred['answer'],g['reference_answer']),4),
            'citation_valid':citations_valid(pred,[g['source_id']]),
            'latency_ms':pred.get('latency_ms',0),'input_tokens':pred.get('input_tokens',0),
            'output_tokens':pred.get('output_tokens',0)})
    n=len(rows)
    return {'n':n,'em':round(sum(r['exact_match'] for r in rows)/n,4),
        'f1':round(sum(r['token_f1'] for r in rows)/n,4),
        'citation_rate':round(sum(r['citation_valid'] for r in rows)/n,4), 'rows':rows}

def cost_usd(input_tokens,output_tokens,input_rate_per_million,output_rate_per_million):
    return input_tokens*input_rate_per_million/1_000_000+output_tokens*output_rate_per_million/1_000_000

def cache_key(model,system_prompt,user_prompt,context,parameters):
    payload={'model':model,'system':system_prompt,'user':user_prompt,'context':context,'parameters':parameters}
    return hashlib.sha256(json.dumps(payload,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def pareto_frontier(variants):
    """Non-dominated variants: maximize quality, minimize cost and latency."""
    result=[]
    for v in variants:
        dominated=any(w['quality']>=v['quality'] and w['cost']<=v['cost'] and w['latency']<=v['latency']
          and (w['quality']>v['quality'] or w['cost']<v['cost'] or w['latency']<v['latency']) for w in variants if w is not v)
        if not dominated:result.append(v['name'])
    return result
