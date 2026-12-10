"""PA1 R1A: reproducible prompting comparison on the integrated contract portfolio.
Offline uses keyword heuristics, never gold labels; not an LLM score.
Live requires an authorized OpenAI API key and incurs charges.
"""
import argparse, csv, os, re, time
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone
ROOT = Path(__file__).resolve().parents[1]
LABELS = ('TERM','FEES','SERVICE LEVEL','SECURITY','TERMINATION')
PROMPT_DIR=ROOT/'prompts'/'pa1'
DATA=ROOT/'data'/'clauses_50.csv'

def load_rows():
    with DATA.open(encoding='utf-8', newline='') as f: rows=list(csv.DictReader(f))
    if len(rows)!=50 or len({r['clause_id'] for r in rows})!=50:
        raise ValueError('Shared dataset must contain 50 distinct clause IDs.')
    if set(r['section'] for r in rows)!=set(LABELS):
        raise ValueError('Unexpected label taxonomy.')
    return rows

def prompt_for(variant, clause):
    text=(PROMPT_DIR/f'{variant}.txt').read_text(encoding='utf-8')
    return text.replace('{{CLAUSE}}',clause)

def normalize(text):
    label=text.strip().upper().strip('` \n\t.,:;')
    return label if label in LABELS else 'INVALID'

def offline_predict(clause):
    s=clause.lower()
    patterns=[('SECURITY',['breach','security incident','encryption','vulnerability','data access']),
              ('SERVICE LEVEL',['availability','uptime','service credit','restore service','response time']),
              ('TERMINATION',['terminate','termination','early exit','cancel the agreement']),
              ('FEES',['fee','invoice','price','payment','bill','eur ','usd ']),
              ('TERM',['term','renewal','renew','expires','initial period'])]
    for label,keys in patterns:
        if any(k in s for k in keys):return label
    return 'INVALID'

def call_live(client, model, prompt):
    from openai import OpenAIError
    started=time.perf_counter()
    try:
        result=client.chat.completions.create(model=model,
                 messages=[{'role':'system','content':'You classify synthetic supplier contracts. Follow the given label taxonomy. Never infer a different topic.'},
                           {'role':'user','content':prompt}],
                 temperature=0, max_tokens=24)
        raw=result.choices[0].message.content or ''
        usage=getattr(result,'usage',None)
        return raw,'ok',int((time.perf_counter()-started)*1000),getattr(usage,'prompt_tokens',None),getattr(usage,'completion_tokens',None)
    except (OpenAIError, TimeoutError, ConnectionError) as err:
        return '',type(err).__name__,int((time.perf_counter()-started)*1000),None,None

def run(variant,mode='offline',limit=50,output_dir=None):
    if variant not in ('zero_shot','few_shot','guided'):raise ValueError('Unsupported variant')
    entries=load_rows()[:limit]
    output_dir=Path(output_dir) if output_dir else ROOT/'results'/'pa1'
    output_dir.mkdir(parents=True,exist_ok=True)
    model=os.getenv('OPENAI_MODEL','gpt-4o-mini') if mode=='live' else 'keyword_heuristic_fixture'
    if mode=='live':
        if not os.getenv('OPENAI_API_KEY'):raise RuntimeError('OPENAI_API_KEY missing. Offline mode is available.')
        from openai import OpenAI
        client=OpenAI(timeout=20,max_retries=2)
    else:client=None
    records=[]
    for row in entries:
        prompt=prompt_for(variant,row['clause_text']) # Crucially never include gold section.
        if mode=='live':raw,status,latency,inp,out=call_live(client,model,prompt)
        else:raw,status,latency,inp,out=offline_predict(row['clause_text']),'offline_heuristic_not_llm',0,None,None
        label=normalize(raw)
        records.append(dict(clause_id=row['clause_id'],contract_id=row['contract_id'],source_id=row['source_id'],gold_label=row['section'],predicted_label=label,raw_response=raw,status=status,origin='api' if mode=='live' else 'keyword_heuristic_not_llm',variant=variant,model=model,input_tokens=inp,output_tokens=out,latency_ms=latency,run_timestamp=datetime.now(timezone.utc).isoformat()))
    file=output_dir/f'{variant}_predictions.csv'
    with file.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0].keys());w.writeheader();w.writerows(records)
    print(f'{variant}: {len(records)} rows, {mode}, {file}')
    return file

def compare(output_dir=None):
    output_dir=Path(output_dir) if output_dir else ROOT/'results'/'pa1'
    names=('zero_shot','few_shot','guided'); tables=[]; base=None; origins=set()
    for name in names:
        file=output_dir/f'{name}_predictions.csv'
        if not file.exists():raise FileNotFoundError(f'Missing {file}; run the corresponding variant.')
        with file.open(encoding='utf-8',newline='') as f:records=list(csv.DictReader(f))
        ids={r['clause_id'] for r in records}
        if base is None:base=ids
        if len(ids) != len(records) or not ids:
            raise ValueError(f'Empty or duplicate predictions: {name}')
        if ids!=base:raise ValueError(f'Comparison must use identical IDs: {name}')
        origins|={r['origin'] for r in records}
        correct=sum(r['predicted_label']==r['gold_label'] for r in records)
        invalid=sum(r['predicted_label']=='INVALID' for r in records)
        errors=sum(r['status'] not in ('ok','offline_heuristic_not_llm') for r in records)
        counts = Counter((r['gold_label'], r['predicted_label']) for r in records)
        with (output_dir / f'{name}_confusion_matrix.csv').open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            columns = (*LABELS, 'INVALID')
            writer.writerow(('gold_label', *columns))
            for gold in LABELS:
                writer.writerow((gold, *(counts[gold, predicted] for predicted in columns)))
        tables.append(dict(variant=name,n=len(records),correct=correct,accuracy=f'{correct/len(records):.3f}',invalid=invalid,api_errors=errors,origin=records[0]['origin']))
    if len(origins)>1:raise ValueError('Do not compare offline fixture outputs with real API outputs.')
    with (output_dir/'comparison.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=tables[0].keys());w.writeheader();w.writerows(tables)
    for r in tables:print(r)
    if 'keyword_heuristic_not_llm' in origins:print('WARNING: Offline heuristic results are NOT LLM accuracy measurements.')
    return tables

def main():
    p=argparse.ArgumentParser(description='PA1 R1A standalone prompt experiment')
    p.add_argument('--variant',choices=['zero_shot','few_shot','guided','all'],default='all')
    p.add_argument('--mode',choices=['offline','live'],default='offline')
    p.add_argument('--limit',type=int,default=50)
    p.add_argument('--compare',action='store_true')
    p.add_argument('--output-dir', type=Path)
    args=p.parse_args()
    if args.compare: compare(args.output_dir);return
    if not 1<=args.limit<=50:raise SystemExit('--limit must be 1..50')
    for name in (['zero_shot','few_shot','guided'] if args.variant=='all' else [args.variant]):run(name,args.mode,args.limit,args.output_dir)
if __name__=='__main__':main()
