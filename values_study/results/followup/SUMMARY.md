# Follow-up analyses on the governance sources (G1 to G7)

Computed by `values_study/scripts/53_followup_analyses.py` from the same closed-layer matrix as Part D, after the first round of simulated review of the second draft. The script first reproduces the 16 family models of Part D (5,279 normative main sources; 2,018 physical AI, 3,261 general AI; 3,108 organizations). 'Adjusted' means the model of Part D: logistic regression with voice, region, form, year and log length as covariates and standard errors clustered by organization. All figures are produced by language-model coding of one family; none has been checked against human coders.

## G1. What the 'coverage gap' is and is not

Coverage of a list = the share of all coded principle expressions of a group of sources that fall on the list. The second draft reported that a list of the 20 principles most stated in general-AI sources covers 50.9% of the expressions of general-AI sources and 35.1% of those of physical-AI sources. A reviewer objected that the list was chosen on the group it was then scored on. Three designs answer this.

| Units | List chosen on | Coverage, physical AI | Coverage, general AI | Gap (general minus physical, points) |
|---|---|---|---|---|
| 128 principles, top 20 | general-AI sources | 35.1% | 50.9% | +15.8 |
| 128 principles, top 20 | physical-AI sources | 39.7% | 45.7% | +5.9 |
| 100 non-specific principles, top 20 | general-AI sources | 43.2% | 51.8% | +8.6 |
| 100 non-specific principles, top 20 | physical-AI sources | 48.3% | 46.8% | -1.6 |
| 16 families, top 5 | general-AI sources | 44.6% | 44.7% | +0.0 |
| 16 families, top 5 | physical-AI sources | 46.9% | 43.2% | -3.7 |

Split-sample version (500 random halvings; the list is chosen on one half of a group and scored on the other half, so no source is scored by a list it helped to choose; halves are drawn by organization, and drawing them by source gives the same picture, see `G1_coverage_split_sample.csv`). Mean and central 95% range over the splits:

| Units | Split by | Quantity | Mean | 2.5% | 97.5% |
|---|---|---|---|---|---|
| 128 principles, top 20 | organizations | Gap under a list chosen on the other general-AI half (general minus physical) | 15.3 | 13.8 | 16.7 |
| 128 principles, top 20 | organizations | Optimism from scoring general-AI sources on their own list | 0.2 | -1.7 | 2.2 |
| 128 principles, top 20 | organizations | Gap under a list chosen on the other physical-AI half (physical minus general) | -3.9 | -6.7 | -0.8 |
| 128 principles, top 20 | organizations | Each group scored on its own held-out list: general minus physical | 11.3 | 9.8 | 12.9 |
| 128 principles, top 20 | organizations | Physical-AI sources: own list minus the general-AI list | 4.0 | 2.7 | 5.2 |
| 128 principles, top 20 | organizations | General-AI sources: own list minus the physical-AI list | 7.4 | 4.9 | 10.8 |
| 100 non-specific principles, top 20 | organizations | Gap under a list chosen on the other general-AI half (general minus physical) | 8.0 | 6.0 | 9.8 |
| 100 non-specific principles, top 20 | organizations | Optimism from scoring general-AI sources on their own list | 0.2 | -1.6 | 2.3 |
| 100 non-specific principles, top 20 | organizations | Gap under a list chosen on the other physical-AI half (physical minus general) | 1.5 | -0.6 | 3.5 |
| 100 non-specific principles, top 20 | organizations | Each group scored on its own held-out list: general minus physical | 3.5 | 1.5 | 5.6 |
| 100 non-specific principles, top 20 | organizations | Physical-AI sources: own list minus the general-AI list | 4.5 | 3.1 | 5.7 |
| 100 non-specific principles, top 20 | organizations | General-AI sources: own list minus the physical-AI list | 5.0 | 4.5 | 7.1 |
| 16 families, top 5 | organizations | Gap under a list chosen on the other general-AI half (general minus physical) | 0.8 | -1.3 | 6.0 |
| 16 families, top 5 | organizations | Optimism from scoring general-AI sources on their own list | 0.4 | -0.8 | 1.6 |
| 16 families, top 5 | organizations | Gap under a list chosen on the other physical-AI half (physical minus general) | 3.8 | 2.6 | 5.1 |
| 16 families, top 5 | organizations | Each group scored on its own held-out list: general minus physical | -2.6 | -4.0 | -1.4 |
| 16 families, top 5 | organizations | Physical-AI sources: own list minus the general-AI list | 3.3 | 1.9 | 9.0 |
| 16 families, top 5 | organizations | General-AI sources: own list minus the physical-AI list | 1.2 | 0.5 | 1.7 |

**What this shows.**
- The gap is not produced by scoring the general-AI sources on their own list: held out, it is 15.3 points (13.8 to 16.7; split by organization), and the optimism from in-sample scoring is 0.2 points.
- Most of the gap is not about where the list comes from. When each group is scored on a list chosen on its own other half, physical-AI sources are still covered 11.3 points less (9.8 to 12.9). Their demands are spread over more principles: any 20-item list covers less of them. Giving physical-AI sources their own list instead of the general-AI list gains 4.0 points (2.7 to 5.2).
- The asymmetry runs both ways: a list chosen on physical-AI sources covers general-AI sources less well than their own list does (last row of each block).
- With the 28 physical-AI-specific principles left out the gap shrinks, and at the level of the 16 families it vanishes or reverses (first table).
- **How to report it.** Do not write that 'a general-AI list fails physical AI' or that the list 'misses' physical AI by 15.8 points as a property of general-AI lists. Write that physical-AI sources spread their demands over more principles, so that a short list covers less of what they ask, whichever group the list is taken from, and that the part attributable to using a general-AI list is about four points at the level of principles and none at the level of families.

## G2. The contrasts within one document form

Physical-AI and general-AI sources differ in form: academic_paper 761 physical / 282 general; law_or_regulation 249 physical / 216 general; web_page 156 physical / 537 general; news_or_press_release 149 physical / 682 general; report 124 physical / 381 general; strategy_or_plan 122 physical / 205 general (normative main sources; forms with at least 100 sources in each group). The table gives the adjusted odds ratio (physical against general) within each form; 'n.s.' marks q of 0.05 or more (Benjamini-Hochberg within the table).

| Family | All forms | academic paper | law or regulation | web page | news or press release | report | strategy or plan |
|---|---|---|---|---|---|---|---|
| Fairness | 0.27 (0.23 to 0.32) | 0.47 (0.35 to 0.63) | 0.21 (0.10 to 0.45) | 0.16 (0.07 to 0.37) | 0.19 (0.08 to 0.45) | 0.21 (0.12 to 0.35) | 0.33 (0.18 to 0.59) |
| Privacy | 0.27 (0.23 to 0.33) | 0.46 (0.34 to 0.63) | 0.38 (0.21 to 0.66) | 0.14 (0.07 to 0.29) | 0.10 (0.03 to 0.33) | 0.14 (0.07 to 0.27) | 0.50 (0.25 to 1.03) n.s. (q 0.061) |
| Dignity and ethics | 0.27 (0.23 to 0.33) | 1.14 (0.81 to 1.60) n.s. (q 0.47) | 0.03 (0.01 to 0.06) | 0.17 (0.09 to 0.34) | 0.14 (0.07 to 0.25) | 0.40 (0.22 to 0.71) | 0.47 (0.20 to 1.10) n.s. (q 0.099) |
| Transparency | 0.49 (0.41 to 0.59) | 0.62 (0.46 to 0.84) | 0.48 (0.25 to 0.95) | 0.23 (0.13 to 0.41) | 0.11 (0.03 to 0.46) | 0.56 (0.34 to 0.94) | 0.74 (0.42 to 1.29) n.s. (q 0.28) |
| Democracy and participation | 0.38 (0.32 to 0.44) | 0.50 (0.37 to 0.68) | 0.24 (0.13 to 0.45) | 0.40 (0.23 to 0.72) | 0.32 (0.18 to 0.57) | 0.32 (0.18 to 0.57) | 1.04 (0.42 to 2.61) n.s. (q 0.93) |
| Safety | 1.71 (1.45 to 2.01) | 1.38 (1.03 to 1.86) n.s. (q 0.063) | 5.08 (2.80 to 9.23) | 1.58 (1.01 to 2.47) n.s. (q 0.065) | 1.60 (0.97 to 2.64) n.s. (q 0.077) | 1.94 (1.16 to 3.24) | 1.63 (0.65 to 4.08) n.s. (q 0.29) |
| Peace and use of force | 3.29 (2.52 to 4.29) | 2.06 (1.16 to 3.67) | 1.40 (0.75 to 2.58) n.s. (q 0.29) | 5.91 (3.05 to 11.45) | 3.78 (2.11 to 6.77) | 8.12 (4.44 to 14.86) | 1.67 (0.78 to 3.57) n.s. (q 0.22) |

Fairness is lower in physical-AI sources within every one of the six forms; privacy within five (not significant in strategies and plans). The dignity-and-ethics contrast is absent among academic papers. Transparency, participation and dignity are not significant among strategies and plans. The higher share for safety is significant within two of the six forms (laws and regulations, reports); the higher share for peace and the use of force within four.

## G3. The contrasts within terciles of text length

Terciles of the word count of the text read, over normative main sources: short 3 to 1,121 words (496 physical, 1,264 general); middle 1,122 to 5,431 words (633 physical, 1,126 general); long 5,431 to 652,073 words (889 physical, 871 general).

| Family | Short | Middle | Long |
|---|---|---|---|
| Fairness | 0.17 (0.11 to 0.27) | 0.26 (0.20 to 0.34) | 0.36 (0.26 to 0.48) |
| Privacy | 0.22 (0.15 to 0.33) | 0.23 (0.18 to 0.31) | 0.39 (0.30 to 0.50) |
| Dignity and ethics | 0.20 (0.14 to 0.28) | 0.29 (0.21 to 0.40) | 0.34 (0.25 to 0.47) |
| Transparency | 0.34 (0.22 to 0.51) | 0.43 (0.33 to 0.56) | 0.73 (0.53 to 1.00) n.s. (q 0.053) |
| Democracy and participation | 0.33 (0.24 to 0.46) | 0.37 (0.28 to 0.48) | 0.45 (0.34 to 0.61) |
| Safety | 1.49 (1.11 to 2.00) | 2.03 (1.56 to 2.65) | 1.88 (1.37 to 2.58) |
| Peace and use of force | 4.15 (2.78 to 6.18) | 4.86 (3.29 to 7.19) | 2.07 (1.37 to 3.14) |

The fairness, privacy, dignity and participation contrasts hold in every tercile and are weaker in long texts. Transparency is the least robust: it is not significant in the long tercile.

## G4. Emphasized codes only

The criterion check (Part J) found that the coder marks 'present' far more readily than the human reference and that 'emphasized' codes are much more specific (specificity 0.876 against 0.573). Here a family counts only if one of its principles is coded emphasized (code 2).

| Family | Physical AI, emphasized | General AI, emphasized | Adjusted odds ratio, emphasized | Same, without the 28 physical-AI-specific principles | Adjusted odds ratio, present or emphasized (Part D) |
|---|---|---|---|---|---|
| Fairness | 8.3% (168) | 17.7% (578) | 0.38 (0.28 to 0.51) | 0.37 (0.27 to 0.50) | 0.27 |
| Privacy | 10.4% (210) | 19.0% (618) | 0.37 (0.28 to 0.47) | 0.33 (0.26 to 0.43) | 0.27 |
| Dignity and ethics | 17.0% (343) | 23.2% (758) | 0.44 (0.36 to 0.53) | 0.43 (0.36 to 0.52) | 0.27 |
| Transparency | 10.2% (205) | 18.6% (605) | 0.41 (0.31 to 0.55) | 0.41 (0.31 to 0.55) | 0.49 |
| Democracy and participation | 8.2% (165) | 14.0% (458) | 0.50 (0.39 to 0.64) | 0.50 (0.39 to 0.64) | 0.38 |
| Safety | 22.1% (445) | 14.2% (463) | 2.02 (1.63 to 2.51) | 1.00 (0.80 to 1.27) n.s. (q 0.97) | 1.71 |
| Peace and use of force | 14.6% (294) | 2.5% (83) | 10.89 (7.44 to 15.94) | 2.12 (1.33 to 3.36) | 3.29 |
| Human control | 8.3% (167) | 10.1% (330) | 0.68 (0.52 to 0.89) | 0.49 (0.36 to 0.66) | 1.02 |
| Environment | 3.1% (62) | 6.4% (208) | 0.57 (0.38 to 0.84) | 0.51 (0.33 to 0.77) | 1.01 |

With emphasized codes only, the five lower families stay lower (odds ratios 0.37 to 0.50) and are unchanged when the physical-AI-specific principles are left out. The safety contrast again depends on those principles (1.00 without them). Human control and environment differ only under emphasis.

## G5. How much differential over-marking would be needed

Model: observed share = s x true share + f x (1 - true share), with one sensitivity s for both groups and a false-positive rate f that may differ by group. The table gives the smallest difference in f (general minus physical, in points) that would produce the observed unadjusted contrast if the true shares were equal ('whole gap') or if the true difference were half the observed one.

| Target | Observed, physical / general | s | Whole gap | Half the gap (points) | Half the gap (log odds) |
|---|---|---|---|---|---|
| Fairness, inclusion and non-discrimination (family) | 28.0% / 50.3% | 0.80 | 22.3 | 18.6 | 22.3 |
| Fairness, inclusion and non-discrimination (family) | 28.0% / 50.3% | 0.93 | 22.3 | 16.9 | 20.6 |
| Fairness, inclusion and non-discrimination (family) | 28.0% / 50.3% | 1.00 | 22.3 | 16.1 | 19.2 |
| Non-discrimination and bias prevention (most common principle of the family) | 17.3% / 34.2% | 0.80 | 16.9 | 12.7 | 14.3 |
| Non-discrimination and bias prevention (most common principle of the family) | 17.3% / 34.2% | 0.93 | 16.9 | 11.5 | 13.1 |
| Non-discrimination and bias prevention (most common principle of the family) | 17.3% / 34.2% | 1.00 | 16.9 | 10.8 | 12.6 |
| Privacy, data and surveillance (family) | 29.3% / 49.8% | 0.80 | 20.5 | 17.1 | 20.5 |
| Privacy, data and surveillance (family) | 29.3% / 49.8% | 0.93 | 20.5 | 15.6 | 19.1 |
| Privacy, data and surveillance (family) | 29.3% / 49.8% | 1.00 | 20.5 | 14.8 | 17.7 |
| Protect privacy and personal data (most common principle of the family) | 22.6% / 43.5% | 0.80 | 20.8 | 16.6 | 20.1 |
| Protect privacy and personal data (most common principle of the family) | 22.6% / 43.5% | 0.93 | 20.8 | 15.1 | 17.7 |
| Protect privacy and personal data (most common principle of the family) | 22.6% / 43.5% | 1.00 | 20.8 | 14.3 | 16.7 |

(When half of the contrast is taken on the odds scale, the smallest difference can be reached where both true shares are near zero; there a contrast in odds is a negligible difference in points, which is why that column can equal the whole-gap column.)

No human-coded data in this study can exclude a difference of this size: the criterion check puts the false-positive rate against the human reference near 0.43 on general-AI guidelines and says nothing about physical-AI sources. The only direct evidence is between models. In the sources coded by a second model (main corpus), the share of the first coder's positives that the second coder did not confirm:

| Pair | Unit | Positives counted | Physical AI: unconfirmed / positives | General AI: unconfirmed / positives | Difference, general minus physical (points, 95% interval) |
|---|---|---|---|---|---|
| Haiku vs Sonnet | Fairness, inclusion and non-discrimination (family) | primary present or emphasized | 4 / 45 | 2 / 52 | -5.0 (-17.2 to +5.6) |
| Haiku vs Sonnet | Non-discrimination and bias prevention (principle) | primary present or emphasized | 1 / 26 | 2 / 30 | +2.8 (-13.0 to +17.8) |
| Haiku vs Sonnet | Privacy, data and surveillance (family) | primary present or emphasized | 3 / 49 | 2 / 54 | -2.4 (-13.2 to +7.3) |
| Haiku vs Sonnet | Protect privacy and personal data (principle) | primary present or emphasized | 3 / 38 | 1 / 45 | -5.7 (-18.7 to +5.0) |

Between models, unconfirmed positives are not more frequent in general-AI sources. For the two families the upper limits of the difference (5.6 and 7.3 points) lie well below the 16 to 22 points that would be needed; for single principles the samples are too small to say. Counts for emphasized codes only and for the largest model (22 sources) are in `G5_audit_unconfirmed_positives.csv`; they are too small to add anything. This is a comparison between models of one family and does not replace a check by people (Part E).

## G6. Agreement on the physical-AI label

A source counts as physical AI when the first-pass reading (the small model) rates its relevance to physical AI 'central' or 'relevant'. The mid-sized model read the same first pass for 460 sources.

| Sources | n | Agreement | Kappa | Both physical | Small model physical, mid-sized general | Small model general, mid-sized physical | Both general |
|---|---|---|---|---|---|---|---|
| all double-read sources | 460 | 91.3% | 0.83 | 208 | 38 | 2 | 212 |
| main corpus (analysis set main) | 324 | 90.1% | 0.79 | 181 | 30 | 2 | 111 |
| normative main sources | 259 | 91.9% | 0.84 | 137 | 19 | 2 | 101 |

Disagreements are almost all sources that the small model rates 'relevant' and the mid-sized model 'passing'. A stricter label is available for the 4,601 normative main sources that are in both of the earlier collection's relevance-filter sets, whose physical-AI ratings come from two earlier filters run with other models. Restricted to the 4,282 sources on which those two filters and this study's reading agree (1,648 physical, 2,634 general), the adjusted odds ratios are:

| Family | All three readers agree | All sources in both filter sets |
|---|---|---|
| Fairness | 0.23 (0.19 to 0.28) | 0.28 (0.23 to 0.33) |
| Privacy | 0.24 (0.20 to 0.29) | 0.28 (0.23 to 0.34) |
| Dignity and ethics | 0.24 (0.19 to 0.30) | 0.28 (0.23 to 0.34) |
| Transparency | 0.43 (0.36 to 0.53) | 0.51 (0.42 to 0.61) |
| Democracy and participation | 0.35 (0.29 to 0.43) | 0.38 (0.32 to 0.45) |
| Safety | 1.54 (1.29 to 1.84) | 1.63 (1.37 to 1.94) |
| Peace and use of force | 3.73 (2.81 to 4.93) | 3.22 (2.45 to 4.23) |

A cleaner label makes the contrasts slightly stronger, as expected if label noise dilutes them.

## G7. Sources by voice under three bases

Counts that the paper must not mix. The main analysis set has 6,765 sources; its normative sources number 5,279; with the purposive supplement of thin voices the normative base is 5,529.

| Voice | Main analysis set | Normative main sources | Normative with supplement |
|---|---|---|---|
| government | 2,692 | 2,497 | 2,499 |
| regulator | 535 | 483 | 483 |
| intergovernmental | 766 | 722 | 727 |
| standards body | 32 | 29 | 29 |
| industry | 169 | 136 | 136 |
| academia | 2,299 | 1,149 | 1,152 |
| think tank | 83 | 83 | 87 |
| professional body | 9 | 9 | 24 |
| civil society | 40 | 40 | 117 |
| labor | 1 | 1 | 81 |
| faith | 1 | 1 | 43 |
| indigenous | 0 | 0 | 19 |
| multistakeholder | 39 | 38 | 40 |
| news media | 54 | 48 | 48 |
| other | 45 | 43 | 44 |
| total | 6,765 | 5,279 | 5,529 |

Figures and shares by voice in the paper use the normative base with the supplement unless stated; the corpus description uses the main analysis set. State the base wherever a count by voice appears.
