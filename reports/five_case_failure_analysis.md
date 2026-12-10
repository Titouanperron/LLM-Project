# P4 · Five cases

| Case | Classification | Result and action |
|---|---|---|
| Q15 | Observed lexical miss | CTR-001::TERMINATION is absent from top three. Add and test a section-heading feature. |
| Q20 | Observed lexical miss | CTR-003::TERMINATION is absent from top three. Test cure/termination paraphrases and inspect false positives. |
| Q01 / J1 | Manually constructed numeric challenge | EUR 12,000 has a valid retrieved ID but the excerpt says EUR 120,000. Audit amount, currency and period together. |
| Q02 / J2 | Manually constructed citation challenge | 99.95% is supported by CTR-003::SERVICE_LEVEL. Citing CTR-003::FEES when it was not retrieved fails membership. Audit support as a separate step. |
| J3 | Manually constructed unanswerable challenge, outside the 25 | The Aurora fee excerpt does not specify the number of users. UNKNOWN is appropriate. A claim of 100 users is unsupported even with its ID cited. |

No integrated generated answers were available for the accuracy audit. The 25-row evidence file records the available retrieval results and the missing generation coverage explicitly.

## Observed local model failures

| Variant / case | Observed issue | Interpretation and targeted improvement |
|---|---|---|
| A / Q13 | Security notification was returned in response to a term question even though the term excerpt was retrieved third. | This is evidence selection, not a retrieval miss. Rank explicit requested headings higher and keep claim-to-section checks. |
| A / Q20 | Cedar's 36-month term was presented as a termination clause. The correct source was absent. | The citation refers to a retrieved source but the answer claims the wrong section. Preserve an abstention when the requested section is missing. |
| B / Q05 | The assistant said UNKNOWN even though the top excerpt gave a convenience termination option. | Three termination excerpts can make supplier selection harder. Test instructing the model to identify the supplier before composing the answer. |
| B / Q08 | The answer incorrectly tied absence of a monthly uptime commitment to priority-one incidents. | Two distinct sentences in the same section describe different obligations. Keep each proposition scoped to its exact sentence. |
| B / Q12 | The answer says Cedar has an explicit escalation cap and then quotes its absence. | A valid citation survived while the answer contradicted itself. Require a consistent Yes/No answer and a separate verified supporting quotation for polarity questions. |
