# P2 · Validated contract extraction

The offline run processed all 25 canonical sections from five fictional contracts and returned 25 validated rows, all with status `ok` and one attempt. The deterministic provider copies metadata and uses regex for the first amount and percentage. A genuine model extraction, three-row API pilot and live accuracy audit remain pending because the configured project returned HTTP 429 `credit_balance_exhausted` during the live pilot.

## Validation and retry policy

The Pydantic schema requires the expected fields, forbids extra keys and rejects incorrect data types. Category uses the five-label taxonomy. Review requires a substantive reason. The provenance check compares the exact source ID, contract ID, supplier and section against the input. The evidence and any numeric mentions must occur verbatim in the section. These checks do not prove that the extraction selected the principal obligation or associated a number with the right condition.

Transient timeouts, connection failures, rate limits and provider server errors trigger up to three total attempts with 1- and 2-second waits. Invalid schema, provenance mismatches and other non-transient errors end the row immediately. A terminal error still emits a row with an attempt count and sanitized diagnostic. The SDK's automatic retries are disabled in the live extractor so each retry is auditable.

## Manual spot check of the fixture output

Each row below has matching source metadata, a verbatim source quote and status `ok`. Amount and percentage fields are null where applicable. These are checks of the offline fixture.

| Source ID | Verified evidence and fields | Review note |
|---|---|---|
| CTR-001::TERM | 24 months through 2027-12-31. Renewal requires written agreement 60 days in advance. | Dates and durations are retained in the quote. |
| CTR-001::FEES | EUR 120,000 annually, billed quarterly in advance. First percentage is the 3% renewal cap. | Preserve the conditions attached to the increase. |
| CTR-001::SERVICE_LEVEL | 99.90% monthly availability with a scheduled maintenance exclusion. | The additional 5% service credit survives in the quote and is outside the single percentage field. |
| CTR-001::SECURITY | Notify of confirmed personal-data breaches within 24 hours after confirmation. EEA hosting. | The deadline starts at confirmation. |
| CTR-001::TERMINATION | A 30-day cure period follows written notice for material breach. | Either party may terminate only if the breach remains uncured. |

## Demonstration record

| Scenario | Expected → observed | Evidence inspected |
|---|---|---|
| S1 | `ok` → `ok` | `CTR-001::FEES`, schema and verbatim evidence |
| S2 | `review` → `review` | `DEMO::SECURITY_REVIEW`, synthetic ambiguous deadline and two potential obligation types |
| S3 | `error` → `error` | Injected timeout against the S1 fixture source, three attempts, controlled stop |

The scenario artifact is `outputs/pa2_r1b_demo_evidence.json`. All demonstrations were run locally. Python 3.13.15 and Pydantic 2.13.5 were used. Route ambiguity, competing obligations and numerical conditions through a human reviewer before relying on the extraction.

## Supplementary Ollama extraction

The Qwen 2.5 3B Q4_K_M pilot returned three validated Aurora records. In the full batch, 25 of 25 source IDs produced a row. **22 passed schema and provenance checks, three failed validation, and zero were flagged for review by the model.** Only **11/25** had a successful extraction whose selected category matched the reference section. The 25-row mean was 6.22 s and nearest-rank p95 was 7.03 s. Each row recorded one attempt. Repeating an unchanged deterministic validation failure would not satisfy the retry policy. External API cost was USD 0.00. [Observed extraction rows](../outputs/ollama/pa2_ollama.jsonl)

| Source | Audit against the original |
|---|---|
| CTR-001::TERM | Correct TERM category and exact excerpt covering 24 months and written renewal. The obligation label was terse and the excerpt preserves the legal conditions. |
| CTR-001::FEES | Correct FEES category, EUR 120,000 and 3%. The exact excerpt ties 3% to renewal rather than the current annual fee. |
| CTR-001::SERVICE_LEVEL | The 5% value is a service credit and the cited sentence states its 99.90% trigger. The single percentage field does not represent both figures. |
| CTR-001::SECURITY | The quote gives the 24-hour breach-notification deadline correctly, but the model selected SERVICE LEVEL. This is a semantic category error even though validation passed. |
| CTR-001::TERMINATION | The exact quote gives the 30-day cure condition. The model labeled the category and obligation as service level, a semantic error. |
| CTR-005::FEES | The model put `0.04` into the percentage field. The source says EUR 0.04 per page. This passed the source-substring check and demonstrates the need for separate currency and percent-format validation. |

CTR-003::SERVICE_LEVEL, CTR-004::SERVICE_LEVEL and CTR-004::SECURITY failed provenance or numeric-span validation with `ValueError`. The output preserves their IDs and error status, but the sanitized diagnostic does not identify which field failed. Do not rely on `status=ok` for category or obligations without claim-level review.
