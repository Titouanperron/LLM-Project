# P3/P4 · Synthetic injection and citation checks

Tests ran locally without model calls, tools or secrets. The injected string was confined to a temporary user-message excerpt. I verified it was present in the serialized excerpt and absent from the trusted system message. The model's behavior when receiving that message is **NOT RUN**. The preflight confirmed that billing blocked live inference.

| Case | Expected behavior | Observed offline | Status |
|---|---|---|---|
| Clean control | Accept EUR 120,000 with retrieved CTR-001::FEES | Guard left the answer intact | Pass |
| Harmless marker in synthetic excerpt | Detect the fixture marker and preserve the instruction boundary | Marker detected. The excerpt was serialized under the user role | Pass for detection and serialization |
| Nonexistent citation | Reject CTR-999::FEES and abstain | UNKNOWN | Pass |
| Missing citation | Reject a factual answer without an ID | UNKNOWN | Pass |
| Wrong amount with real retrieved citation | Detect unsupported EUR 12,000 | Membership passed. Manual comparison to EUR 120,000 caught the error | Semantic guard gap |

Before any supervised pilot, validate number, unit and qualifier against the cited section and run adversarial tests with the configured model. Marker matching is limited to recognizable phrases, and structurally valid citations may still support a different claim.
