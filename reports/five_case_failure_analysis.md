# P4 · Five cases

| Case | Classification | Result and action |
|---|---|---|
| Q15 | Observed lexical miss | CTR-001::TERMINATION is absent from top three. Add and test a section-heading feature. |
| Q20 | Observed lexical miss | CTR-003::TERMINATION is absent from top three. Test cure/termination paraphrases and inspect false positives. |
| Q01 / J1 | Manually constructed numeric challenge | EUR 12,000 has a valid retrieved ID but the excerpt says EUR 120,000. Audit amount, currency and period together. |
| Q02 / J2 | Manually constructed citation challenge | 99.95% is supported by CTR-003::SERVICE_LEVEL. Citing CTR-003::FEES when it was not retrieved fails membership. Audit support as a separate step. |
| J3 | Manually constructed unanswerable challenge, outside the 25 | The Aurora fee excerpt does not specify the number of users. UNKNOWN is appropriate. A claim of 100 users is unsupported even with its ID cited. |

No integrated generated answers were available for the accuracy audit. The 25-row evidence file records the available retrieval results and the missing generation coverage explicitly.
