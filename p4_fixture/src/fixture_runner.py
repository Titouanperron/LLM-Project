"""Deterministic teaching fixtures. NO LLM API is contacted."""
import argparse,json,csv
from pathlib import Path
from .evaluation import load_jsonl,score_records,pareto_frontier,cost_usd

def predictions(golden,variant):
    result=[]
    for i,item in enumerate(golden):
        # Illustrative errors, deliberately configured; not measurements of model performance.
        fail=(variant=='basic' and i%5==0) or (variant=='grounded' and i%11==0)
        answer='NOT VERIFIED' if fail else item['reference_answer']
        citation=[] if variant=='basic' or fail else [item['source_id']]
        result.append({'id':item['id'],'answer':answer,'citations':citation,
           'latency_ms':{'basic':300,'grounded':650,'guarded':950}[variant],
           'input_tokens':{'basic':220,'grounded':520,'guarded':760}[variant],
           'output_tokens':{'basic':45,'grounded':65,'guarded':75}[variant]})
    return result

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--variant',choices=['basic','grounded','guarded'],default='grounded')
    parser.add_argument('--input-rate',type=float,default=1.0);parser.add_argument('--output-rate',type=float,default=4.0)
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1];gold=load_jsonl(root/'data/golden_set.jsonl')
    pred=predictions(gold,args.variant);out=root/'outputs';out.mkdir(exist_ok=True)
    with (out/f'predictions_{args.variant}.jsonl').open('w') as f:
       for p in pred:f.write(json.dumps(p)+'\n')
    summary=score_records(gold,pred)
    total_cost=sum(cost_usd(p['input_tokens'],p['output_tokens'],args.input_rate,args.output_rate) for p in pred)
    print(json.dumps({'mode':'SIMULATED FIXTURE — not actual LLM performance','variant':args.variant,'n':summary['n'],
        'exact_match':summary['em'],'token_f1':summary['f1'],'citation_rate':summary['citation_rate'],
        'estimated_cost_usd':round(total_cost,6),'mean_latency_ms':sum(p['latency_ms'] for p in pred)/len(pred)},indent=2))
if __name__=='__main__':main()
