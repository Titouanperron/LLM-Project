"""SHA-256 memoization demonstration; real cached responses need expiry and privacy review."""
from .evaluation import cache_key

def demo():
    cache={};hits=0;calls=0
    for i in range(100):
        question=f'Question {i%20}'
        key=cache_key('demo-model','Answer from evidence only',question,'DOC-X excerpt',{'temperature':0})
        if key in cache:hits+=1
        else:cache[key]='fixture response';calls+=1
    print({'requests':100,'misses':calls,'hits':hits,'hit_rate':hits/100})
if __name__=='__main__':demo()
