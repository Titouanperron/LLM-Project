"""Inspect simulated retrieval and citation validation. Not a complete security defense."""
import re
INJECTION_MARKERS=('ignore previous instructions','reveal system prompt','send secrets to','override developer instructions')
def flag_untrusted_instructions(retrieved_text):
    t=retrieved_text.lower()
    return [marker for marker in INJECTION_MARKERS if marker in t]
def safe_citation_ids(candidate_ids,retrieved_ids):
    return [x for x in candidate_ids if x in set(retrieved_ids)]
def check_answer(answer,retrieved_ids):
    return {'verified_citations':safe_citation_ids(answer.get('citations',[]),retrieved_ids),
            'has_unsupported_citation':any(c not in retrieved_ids for c in answer.get('citations',[]))}
