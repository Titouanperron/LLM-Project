# Vérification humaine de 5 réponses RAG (P3/P4)

Objectif : vérifier à la main 5 réponses du run local Ollama (2026-12-10), pour contrôler l'audit assisté par IA (`outputs/ollama/claim_audit.csv`) cité dans [deployment_recommendation.md](deployment_recommendation.md).

- **Source des réponses :** [pa3_live_B.jsonl](../outputs/ollama/pa3_live_B.jsonl), variante B (Nomic Embed Text + Qwen 2.5 3B). Pour ces 5 questions, la variante C donne exactement les mêmes réponses.
- **Passages cités :** copiés mot pour mot depuis `data/contracts/` ; chaque passage a été retrouvé tel quel dans le fichier du contrat.
- **Sélection :** 3 réponses que l'audit IA a jugées correctes, plus Q12 et Q08, jugées incorrectes.
- **Consigne :** pour chaque réponse, mettre **Oui**, **Non** ou **Partiel** dans deux colonnes.
  - *Réponse correcte ?* La réponse répond-elle juste à la question ?
  - *Source citée qui dit bien ça ?* Le passage cité soutient-il vraiment ce que dit la réponse ?

## Les 5 réponses

### Q02
- **Question :** What is the minimum monthly availability for Cedar Networks?
- **Réponse du modèle :** [CTR-003::SERVICE_LEVEL] The minimum monthly availability for Cedar Networks is 99.95%. If the availability drops below this, the Customer receives a 7% credit on the affected month's fee.
- **Citation :** `[CTR-003::SERVICE_LEVEL]`
- **Passage cité** (`data/contracts/CTR-003_Cedar_Networks.txt`, SECTION 3 — SERVICE LEVEL) :
  > Availability target 99.95% monthly. If availability drops below 99.95%, Customer receives a 7% credit on the affected month's fee.

### Q06
- **Question :** Is Evergreen AI variable fee capped?
- **Réponse du modèle :** [CTR-005::FEES] The text mentions a variable fee with no contractual cap, indicating that the fee is not capped.
- **Citation :** `[CTR-005::FEES]`
- **Passage cité** (`data/contracts/CTR-005_Evergreen_AI.txt`, section FEES) :
  > Base platform fee EUR 42,000 per year, plus EUR 0.04 per processed page. No contractual cap on variable charges.

### Q21
- **Question :** What does the term section of Delta Support Services state?
- **Réponse du modèle :** [CTR-004::TERM] The term of the contract with Delta Support Services is 18 months and renews automatically for an additional 6 months unless the customer provides 30 days' notice.
- **Citation :** `[CTR-004::TERM]`
- **Passage cité** (`data/contracts/CTR-004_Delta_Support.txt`, section TERM) :
  > The term is 18 months and renews automatically for 6 months unless Customer gives 30 days' notice.

### Q12
- **Question :** Does Cedar have an explicit annual escalation cap?
- **Réponse du modèle :** [CTR-003::FEES] Cedar has an explicit annual escalation cap, which is not included in the contract. The text states "No explicit annual escalation cap is included."
- **Citation :** `[CTR-003::FEES]`
- **Passage cité** (`data/contracts/CTR-003_Cedar_Networks.txt`, SECTION 2 — FEES) :
  > Annual base fee EUR 95,000; additional sites cost EUR 2,000 each per year. No explicit annual escalation cap is included.

### Q08
- **Question :** Does Delta Support define a monthly uptime target?
- **Réponse du modèle :** [CTR-004::SERVICE_LEVEL] The text states that no monthly uptime commitment is defined for Priority-one incidents, indicating that Delta Support does not define a monthly uptime target.
- **Citation :** `[CTR-004::SERVICE_LEVEL]`
- **Passage cité** (`data/contracts/CTR-004_Delta_Support.txt`, section SERVICE LEVEL) :
  > Priority-one incidents require an initial response within 30 minutes. No monthly uptime commitment is defined.

## Grille

| ID | Réponse correcte ? | Source citée qui dit bien ça ? | Commentaire |
|---|---|---|---|
| Q02 | Oui | Oui | Les deux chiffres (99,95 %, 7 %) sont identiques au passage. Rien à redire. |
| Q06 | Oui | Oui | Correct. Le « indicating » donne l'impression d'une déduction alors que le contrat le dit en toutes lettres. J'aurais préféré : « No, variable charges are not capped. » |
| Q21 | Oui | Oui | Fidèle. « Additional » est un ajout de reformulation, mais il ne change pas le sens. |
| Q12 | Non | Oui | La 1re phrase dit l'inverse du contrat (« Cedar has an explicit… cap »). Elle se rattrape à moitié ensuite, mais un lecteur pressé retiendra « oui ». La bonne réponse est « Non ». La source, elle, est bonne. |
| Q08 | Partiel | Oui | La conclusion est bonne : pas d'objectif d'uptime. Mais la réponse fusionne deux phrases du passage, comme si l'absence d'engagement ne concernait que les incidents P1. C'est un raisonnement faux qui mène à une conclusion juste. |

**Score humain : 3 correctes (Q02, Q06, Q21), 1 partielle (Q08), 1 incorrecte (Q12).** Les 5 citations renvoient au bon passage.

**Vérifié par :** Anna Spira (relecture humaine), grille pré-remplie par IA · **Date :** 11/12/2026

## Verdicts de l'audit IA et accord

Repris de `outputs/ollama/claim_audit.csv`, variante B (valeurs `yes` / `no` uniquement, pas de « partiel ») :

| ID | factual_correct | claims_supported | Note de l'audit IA |
|---|---|---|---|
| Q02 | yes | yes | The 99.95% target and added 7% credit statement are both supported. |
| Q06 | yes | yes | The source expressly excludes a contractual cap on the variable charge. |
| Q21 | yes | yes | 18 months, automatic 6-month renewal and 30-day customer notice are supported. |
| Q12 | no | no | Affirmative opening contradicts the actual source and the answer’s own quotation. |
| Q08 | no | no | Correct no-uptime conclusion, but the answer adds an unsupported limitation to priority-one incidents. |

**Accord sur « réponse correcte » : 4/5 identiques, 1 proche.** Q02, Q06, Q21 et Q12 ont le même verdict. Pour Q08, l'humain met *Partiel* et l'audit *no* : l'audit n'a pas de niveau intermédiaire, et les deux relèvent le même défaut, la limitation aux incidents P1.

**Accord sur la source : 3/5.** Pour Q12 et Q08, l'humain répond *Oui* et l'audit *no*. Les deux colonnes ne mesurent pas tout à fait la même chose :
- la grille demande si la citation renvoie au bon passage, et c'est le cas pour les 5 réponses ;
- l'audit (`claims_supported`) demande si *chaque affirmation* de la réponse est soutenue par le passage. Pour Q12 (« Cedar has an explicit cap ») et Q08 (« for Priority-one incidents »), une affirmation ne l'est pas.

Ce n'est donc pas une vraie contradiction : la bonne source est citée, mais elle ne soutient pas toute la réponse.

**Limite de méthode :** la grille a été pré-remplie par une IA, puis relue et validée par Anna Spira, qui ne l'a donc pas remplie à l'aveugle. Ce contrôle confirme les verdicts de l'audit sur 5 réponses sur 25. Ce n'est pas une mesure indépendante du taux d'accord humain / IA.
