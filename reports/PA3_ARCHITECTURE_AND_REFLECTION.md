# P3 · Cited contract assistant

```mermaid
flowchart LR
  Q[Question] --> R[Top-3 retriever]
  S[25 canonical contract sections] --> R
  R --> C[Ordered excerpts and source IDs]
  C --> G[Optional live generation]
  G --> V[Citation membership or UNKNOWN]
  C --> O[PA3 JSONL]
  V --> O
  O --> E[P4 evaluation by question ID]
```

The offline retriever ranks set-based word overlap plus a supplier-name or contract-ID bonus. ID order breaks ties. The live retriever embeds the corpus once per run and embeds each query separately with `text-embedding-3-small` by default. L2 normalization and FAISS inner product implement cosine ranking. The generation prompt receives question and retrieved excerpts, with document text designated untrusted in the system message. It asks for claim-level citations and `UNKNOWN` when support is missing. The response guard checks for missing or non-retrieved IDs and can replace a rejected response with `UNKNOWN`.

## Observed retrieval and failure analysis

The lexical top three contained the expected source for **23 of 25 questions (92%)**. The comparison table preserves all 25 question and source IDs. The configured project returned HTTP 429 `credit_balance_exhausted`. Live embeddings, live generation and per-answer claim audits remain pending.

| Case | Expected source or answer | Evidence and analysis | Targeted improvement |
|---|---|---|---|
| Q15 | CTR-001::TERMINATION | Miss. Top three were SECURITY, SERVICE_LEVEL and FEES for CTR-001. Boilerplate words and supplier tokens obscure the section intent. | Add a dedicated section-heading match with a weight tested against the lexical baseline. |
| Q20 | CTR-003::TERMINATION | Miss. Top three were TERM, SECURITY and SERVICE_LEVEL for CTR-003. The expected text describes cure and breach, so literal overlap with “termination” depends on metadata. | Expand termination intent to cure and uncured breach, and measure false positives on security questions. |
| Q01 | EUR 120,000, CTR-001::FEES | Retrieval hit. In the manually authored challenge, a EUR 12,000 claim with the correct ID passed the membership guard. | Verify each amount with its literal source and condition. |

The primary observed retrieval weakness is confusing a requested section heading with incidental words in the question. Test heading-aware ranking on these failures and additional paraphrases before replacing the baseline. P4 reads the same canonical output using the exact question IDs. With offline answers null, textual scores and human audit coverage are unavailable. The synthetic injection test and claim-level audit examples are in the P4 injection log and judge cases.

## Supplementary Ollama retrieval and generation

The local run kept the original 25 sections, question IDs, top-three limit and FAISS inner-product index. Nomic Embed Text produced 768-dimensional vectors. Indexed passages received the `search_document:` prefix and questions received `search_query:` before encoding and unit normalization. Qwen 2.5 3B Q4_K_M generated answers from the same retrieved context structure at temperature 0. [Nomic task prefixes](https://huggingface.co/nomic-ai/nomic-embed-text-v1.5/blob/main/README.md)

Lexical retrieval hit **23/25**. Nomic retrieval hit **25/25**, recovering Aurora termination Q15 and Cedar termination Q20. A retrieval hit did not guarantee the answer. Q05 and Q10 had the correct section ranked first in the embedding run and still received UNKNOWN. Q12 cited Cedar's relevant fees section while contradicting its plain statement that no escalation cap was specified. The criterion for a correct and grounded answer is answering the question without unsupported additions, with every factual claim supported by its retrieved excerpt. The original expected sources and lexical baseline are preserved. [Per-question comparison](../outputs/ollama/retrieval_comparison.csv) · [Local claim audit](../outputs/ollama/claim_audit.csv) · [Canonical local P3 output](../outputs/ollama/pa3_answers.jsonl)

**Live Ollama results (run of 2026-12-10):** hit@3 was 23/25 with lexical retrieval (variant A) and 25/25 with Nomic embeddings (variants B and C). Each variant had **21/25 correct and grounded** answers. This audit was AI-assisted, not done by a human reviewer. Token F1 was 0.346 (A) and 0.431 (B, C). [Run summary](../outputs/ollama/summary.json)

> - [x] **Vérification humaine de 5 réponses (fait)** : Anna Spira a relu une grille pré-remplie par IA. Résultat : 3 correctes, 1 partielle (Q08), 1 incorrecte (Q12) ; voir [human_check.md](human_check.md).
