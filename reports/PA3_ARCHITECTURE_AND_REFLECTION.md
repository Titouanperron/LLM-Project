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
