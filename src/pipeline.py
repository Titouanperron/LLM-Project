"""P2–P4 contract lab pipeline. Synthetic contracts only.
Offline mode validates plumbing and retrieval, NOT model quality.
"""
import argparse,csv,json,re,os
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=Path(os.environ['LLM_OUTPUT_DIR']) if 'LLM_OUTPUT_DIR' in os.environ else ROOT/'outputs';OUT.mkdir(parents=True,exist_ok=True)

def rows(path):
 with open(path,encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def sections():
 return [json.loads(x) for x in (DATA/'sections_25.jsonl').read_text(encoding='utf8').splitlines() if x.strip()]
def words(s):return re.findall(r'\b\w+\b',str(s).lower(),flags=re.UNICODE)
def pa2(mode='offline'):
 from .pa2_r1b import process
 return process(mode)

def rank(q, corpus, top_k=3):
 terms=set(words(q));scores=[]
 for s in corpus:
  tok=set(words(s['supplier']+' '+s['section']+' '+s['text']+' '+s['contract_id']))
  overlap=len(terms&tok)/max(1,len(terms));bonus=3 if s['supplier'].lower() in q.lower() or s['contract_id'].lower() in q.lower() else 0
  scores.append((overlap+bonus,s))
 return [s for score,s in sorted(scores,key=lambda x:(-x[0],x[1]['source_id']))[:top_k]]
from .rag import run_rag

def pa3(mode='offline'):
 return run_rag(mode)

def exact_match(a,b):return int(' '.join(words(a))==' '.join(words(b)))
def token_f1(a,b):
 x,y=Counter(words(a)),Counter(words(b));hit=sum((x&y).values())
 return 2*hit/(sum(x.values())+sum(y.values())) if (x or y) else 1

def pa4():
 p=OUT/'pa3_answers.jsonl'
 if not p.exists():raise SystemExit('Run PA3 first: python -m src.pipeline pa3 --mode offline')
 from .rag import citation_ids, strip_citations
 records = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
 got = {row["question_id"]: row for row in records}
 golden = rows(DATA / "golden_25.csv")
 if len(got) != len(records) or set(got) != {q["question_id"] for q in golden}:
  raise ValueError("PA3 input must contain exactly one row per golden question")
 report = []
 for q in golden:
  a = got[q["question_id"]]
  if any(a[k] != q[k] for k in ("question", "expected_source_id")):
   raise ValueError("Dataset mismatch for " + q["question_id"])
  retrieved, answer = a["retrieved_ids"], a["answer"]
  cited = citation_ids(answer or "")
  factual = strip_citations(answer) if answer is not None else None
  report.append(dict(
   question_id=q["question_id"], dataset_consistent=True,
   retrieval_hit_at_3=q["expected_source_id"] in retrieved[:3],
   citation_ids_valid=bool(cited) and set(cited) <= set(retrieved) if factual not in (None, "UNKNOWN") else None,
   exact_match=exact_match(factual,q["expected_short_answer"]) if factual is not None else None,
   token_f1=round(token_f1(factual,q["expected_short_answer"]),4) if factual is not None else None,
   mode=a["mode"]))
 write_csv(OUT/'pa4_evaluation.csv',report)
 scored = sum(x['exact_match'] is not None for x in report)
 return {'questions':len(report),'retrieval_hit_rate':round(sum(x['retrieval_hit_at_3'] for x in report)/len(report),3),
         'scored_generation_count':scored,'output':str(OUT.relative_to(ROOT) / 'pa4_evaluation.csv') if OUT.is_relative_to(ROOT) else 'pa4_evaluation.csv',
         'WARNING':'No generated answers were scored.' if not scored else ''}

def write_csv(path,items):
 with path.open('w',newline='',encoding='utf8') as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader()
  for v in items:w.writerow({k:json.dumps(a) if isinstance(a,(list,dict)) else a for k,a in v.items()})
def write_jsonl(path,items):
 with path.open('w',encoding='utf8') as f:
  for v in items:f.write(json.dumps(v,ensure_ascii=False)+'\n')
def main():
 parser=argparse.ArgumentParser();parser.add_argument('activity',choices=['pa2','pa3','pa4','all']);parser.add_argument('--mode',choices=['offline','live'],default='offline');args=parser.parse_args()
 for name in (['pa2','pa3','pa4'] if args.activity=='all' else [args.activity]):
  f=globals()[name]; print(json.dumps({'activity':name,**(f() if name=='pa4' else f(args.mode))},indent=2))
if __name__=='__main__':main()
