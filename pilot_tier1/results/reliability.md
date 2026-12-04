# Model-to-model agreement, codebook v1 and v2

[Project hub](https://cjimmylin.github.io/embodied-ai-governance/docs/index.html)

Same 50 sources, coded by Claude Sonnet 5.5 and Claude Opus 5.5 under codebook v1 and v2. Cohen's kappa with raw agreement in brackets. Written by `scripts/reliability.py` and `scripts/bootstrap.py`.

## Kappa by field

| Field | v1: Sonnet vs Opus | v2: Sonnet vs Opus | Sonnet: v1 vs v2 |
|---|---|---|---|
| page quality | 0.82 (90%) | 0.74 (86%) | 0.89 (94%) |
| issuer type | 1.00 (100%) | 0.95 (96%) | 0.98 (98%) |
| jurisdiction level | 0.87 (92%) | 0.84 (90%) | 0.94 (96%) |
| document form | 0.90 (92%) | 0.90 (92%) | 0.98 (98%) |
| is governance document | 0.95 (98%) | 0.90 (96%) | 0.95 (98%) |
| legal force | 0.96 (98%) | 0.91 (96%) | 0.96 (98%) |
| status | 0.87 (94%) | 0.83 (92%) | 0.96 (98%) |
| year issued | 0.88 (90%) | 0.91 (92%) | 0.95 (96%) |
| embodiment | 0.72 (80%) | 0.75 (84%) | 0.77 (84%) |
| physical AI relevance (4 levels) | 0.88 (92%) | 0.85 (90%) | 0.85 (90%) |
| physical AI relevance (relevant or central) | 1.00 (100%) | 0.96 (98%) | 0.96 (98%) |
| AI scope | 0.82 (90%) | 0.85 (92%) | 0.96 (98%) |
| main physical AI type | 0.79 (88%) | 0.83 (90%) | 0.90 (94%) |
| approach | 0.86 (94%) | 0.86 (94%) | 0.95 (98%) |
| AI body or sector regulator | 0.63 (76%) | 0.65 (78%) | 0.83 (90%) |
| primary topic | 0.59 (64%) | 0.56 (62%) | 0.86 (88%) |
| physical AI system types (mean set overlap) | 92% (n=50) | 92% (n=50) | 96% (n=50) |
| governance tools, governance documents (mean set overlap) | 60% (n=14) | 72% (n=14) | 88% (n=15) |
| sectors (mean set overlap) | 83% (n=50) | 86% (n=50) | 89% (n=50) |
| governance topics (mean set overlap) | 66% (n=50) | 67% (n=50) | 74% (n=50) |
| wider AI categories (mean set overlap) | 87% (n=50) | 86% (n=50) | 95% (n=50) |
| principles 0/1/2, pooled | 0.80 (91%) | 0.75 (89%) | 0.81 (92%) |
| principles present/absent, pooled | 0.84 (94%) | 0.81 (92%) | 0.86 (94%) |
| principles coded 2 or not, pooled | 0.82 (97%) | 0.79 (97%) | 0.79 (97%) |
| governance tools, each tool present/absent, pooled (governance documents) | 0.74 (90%) | 0.77 (91%) | 0.88 (96%) |

Per principle, present/absent kappa:

| Principle | v1: Sonnet vs Opus | v2: Sonnet vs Opus | Sonnet: v1 vs v2 |
|---|---|---|---|
| transparency | 0.92 (96%) | 0.84 (92%) | 0.84 (92%) |
| justice_fairness | 0.96 (98%) | 0.92 (96%) | 1.00 (100%) |
| non_maleficence | 0.74 (88%) | 0.58 (80%) | 0.85 (94%) |
| responsibility_accountability | 0.80 (90%) | 0.80 (90%) | 0.76 (88%) |
| privacy | 0.84 (92%) | 0.84 (92%) | 0.92 (96%) |
| beneficence | 0.79 (90%) | 0.80 (90%) | 0.78 (90%) |
| freedom_autonomy | 0.75 (90%) | 0.61 (84%) | 0.83 (94%) |
| trust | 0.88 (94%) | 0.88 (94%) | 1.00 (100%) |
| sustainability | 0.94 (98%) | 0.79 (94%) | 0.86 (96%) |
| dignity | 0.94 (98%) | 0.94 (98%) | 0.94 (98%) |
| solidarity | 1.00 (100%) | 0.46 (92%) | 0.48 (96%) |
| human_oversight | 0.70 (88%) | 0.68 (88%) | 0.70 (90%) |
| robustness_security | 0.72 (86%) | 0.72 (86%) | 0.71 (86%) |
| inclusive_growth | 0.75 (90%) | 0.66 (84%) | 0.69 (88%) |
| physical_safety | 0.72 (90%) | 0.88 (96%) | 0.88 (96%) |
| human_robot_proximity | 0.63 (94%) | 1.00 (100%) | 0.52 (86%) |
| liability_for_physical_damage | 1.00 (100%) | 1.00 (100%) | 1.00 (100%) |
| autonomy_level_control | 0.73 (96%) | 0.63 (94%) | 1.00 (100%) |
| conformity_assessment_certification | 1.00 (100%) | 0.90 (98%) | 0.90 (98%) |
| dual_use_military | 0.73 (96%) | 0.73 (96%) | 1.00 (100%) |

## Bootstrap 95% intervals (resampling sources)

| Sonnet vs Opus | v1 | v2 | v2 minus v1 |
|---|---|---|---|
| physical AI relevance (4 levels) | 0.88 (0.75 to 0.97) | 0.85 (0.71 to 0.97) | -0.03 (-0.16 to +0.10) |
| principles present/absent, pooled | 0.84 (0.79 to 0.89) | 0.81 (0.75 to 0.86) | -0.03 (-0.09 to +0.02) |
| principles 0/1/2, pooled | 0.80 (0.74 to 0.84) | 0.75 (0.70 to 0.80) | -0.04 (-0.11 to +0.02) |
| governance tools, each present/absent (governance documents) | 0.74 (0.56 to 0.85) | 0.77 (0.59 to 0.90) | +0.03 (-0.16 to +0.20) |
