# Analyses for the conference paper: adjusted contrasts and what a short list of principles covers

## A. Physical-AI against general-AI sources, with and without adjustment

Sample: 5,279 normative main sources (2,018 physical AI, 3,261 general AI) from 3,108 issuing organisations. Logistic regression of each family and principle on physical AI. The adjusted model adds issuer voice (6 levels), world region (10 levels including unknown), period (6 levels including undated), document form (14 levels), English against other languages, and the logarithm of text length. Standard errors are clustered by issuing organisation. q is the Benjamini-Hochberg adjusted p-value within families or within principles. Principles expressed by fewer than 100 sources are not modeled: the adjusted model has about 33 parameters, and with a lower threshold (30) four rare principles had adjusted standard errors less than half the unadjusted ones, a sign of too few events for the model.

| Family | Physical | General | Odds ratio, unadjusted (95% CI) | q unadjusted | Odds ratio, adjusted (95% CI) | q adjusted |
|---|---|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 50.3% | 63.8% | 0.57 (0.48 to 0.68) | 3.8e-10 | 0.27 (0.23 to 0.33) | 1.6e-39 |
| Safety of people and reliability of machines | 65.3% | 51.5% | 1.77 (1.51 to 2.08) | 6.1e-12 | 1.71 (1.45 to 2.01) | 4e-10 |
| Human control and oversight | 37.2% | 31.8% | 1.27 (1.08 to 1.50) | 0.0056 | 1.02 (0.86 to 1.22) | 0.93 |
| Accountability, liability and redress | 41.3% | 39.7% | 1.07 (0.90 to 1.27) | 0.44 | 0.74 (0.62 to 0.87) | 0.00048 |
| Transparency and explainability | 38.5% | 47.6% | 0.69 (0.59 to 0.81) | 8e-06 | 0.49 (0.41 to 0.59) | 1.1e-14 |
| Fairness, inclusion and non-discrimination | 28.0% | 50.3% | 0.38 (0.32 to 0.46) | 1.1e-22 | 0.27 (0.23 to 0.32) | 8.1e-45 |
| Privacy, data and surveillance | 29.3% | 49.8% | 0.42 (0.34 to 0.51) | 4.7e-16 | 0.27 (0.23 to 0.33) | 8.1e-45 |
| Work and economic justice | 21.5% | 22.7% | 0.94 (0.79 to 1.11) | 0.44 | 0.80 (0.65 to 0.99) | 0.054 |
| Care, education and protected groups | 12.3% | 14.9% | 0.81 (0.65 to 1.00) | 0.067 | 0.59 (0.48 to 0.73) | 1.1e-06 |
| Peace, security and the use of force | 27.4% | 13.9% | 2.34 (1.96 to 2.79) | 6.8e-21 | 3.29 (2.52 to 4.29) | 5e-18 |
| Democracy, participation and who decides | 32.7% | 50.4% | 0.48 (0.41 to 0.56) | 3.7e-21 | 0.38 (0.32 to 0.44) | 1.8e-29 |
| Sovereignty, global justice and plural worldviews | 33.2% | 39.9% | 0.75 (0.64 to 0.88) | 0.00072 | 0.78 (0.65 to 0.93) | 0.0071 |
| Environment and sustainable development | 19.9% | 22.8% | 0.84 (0.65 to 1.08) | 0.2 | 1.01 (0.81 to 1.25) | 0.99 |
| Innovation, knowledge, skills and public goals | 59.2% | 81.0% | 0.34 (0.29 to 0.40) | 1.5e-42 | 0.38 (0.32 to 0.45) | 4e-27 |
| Regulatory approach and legal frameworks | 46.8% | 40.9% | 1.27 (1.10 to 1.47) | 0.0019 | 1.00 (0.83 to 1.21) | 0.99 |
| Assurance and enforcement mechanisms | 62.6% | 55.2% | 1.36 (1.16 to 1.59) | 0.00019 | 1.52 (1.27 to 1.82) | 1.1e-05 |

- Families: 12 of 16 differ before adjustment (q < 0.05) and 12 after; 10 differ both before and after in the same direction; 2 change direction (Accountability, liability and redress; Environment and sustainable development). Families that differ before adjustment and not after: Human control and oversight; Regulatory approach and legal frameworks. Families that differ only after adjustment: Accountability, liability and redress; Care, education and protected groups.
- Principles: 108 of 128 modeled. 90 differ before adjustment (q < 0.05), 90 after, 81 both before and after in the same direction. 5 change direction, of which 0 differ significantly in both models. Pearson correlation of adjusted with unadjusted log odds ratios 0.983 (Spearman 0.976). Median absolute log odds ratio 0.75 unadjusted, 0.84 adjusted.

## B. How much of what each group expresses a short list of principles covers

An expression is one principle coded present or emphasised in one source. Coverage of a group by a list is the share of the group's expressions that fall on principles in the list. The pooled lists hold the k most common principles among all normative main sources; the general-AI lists hold the k most common among general-AI sources only. Voices are taken from the main corpus plus the purposive supplement (voices with at least 15 normative sources); labor, faith and Indigenous sources come almost entirely from the supplement, which was collected to make them visible, so their rows describe those documents and not a sample.

The lists: 109 of 128 principles have a nearest principle among the eleven of Jobin et al. (2019) and 19 have none; 100 are not specific to physical AI and 28 are.

| Group | Sources | Expressions | Pooled top 10 | Pooled top 20 | Pooled top 30 | General-AI top 20 | Nearest a Jobin et al. principle | Not specific to physical AI (codebook scope general or both) | Own top 10 inside pooled top 20 | Rank correlation with pooled profile |
|---|---|---|---|---|---|---|---|---|---|---|
| All normative main sources | 5,279 | 71,450 | 26.7% | 45.4% | 58.2% | 44.8% | 79.6% | 91.6% | 10 of 10 | 1.00 |
| Physical-AI sources | 2,018 | 27,453 | 20.5% | 37.3% | 48.0% | 35.1% | 78.6% | 81.2% | 9 of 10 | 0.85 |
| General-AI sources | 3,261 | 43,997 | 30.5% | 50.5% | 64.5% | 50.9% | 80.2% | 98.1% | 10 of 10 | 0.92 |
| Government | 2,499 | 33,727 | 26.9% | 45.7% | 58.8% | 44.8% | 77.9% | 91.3% | 10 of 10 | 0.98 |
| Regulator | 483 | 4,831 | 26.7% | 48.5% | 59.6% | 46.4% | 83.3% | 91.3% | 9 of 10 | 0.85 |
| Intergovernmental | 727 | 13,138 | 25.3% | 43.9% | 58.3% | 43.7% | 78.4% | 93.6% | 10 of 10 | 0.94 |
| Standards body | 29 | 442 | 27.4% | 52.7% | 62.4% | 47.3% | 81.7% | 90.0% | 10 of 10 | 0.78 |
| Industry | 136 | 1,545 | 31.1% | 54.9% | 68.0% | 54.8% | 84.1% | 95.8% | 9 of 10 | 0.91 |
| Academia | 1,152 | 13,384 | 26.8% | 43.9% | 54.7% | 44.0% | 83.1% | 90.1% | 9 of 10 | 0.84 |
| Think tank | 87 | 1,870 | 26.2% | 43.3% | 56.7% | 43.8% | 80.4% | 91.1% | 10 of 10 | 0.92 |
| Professional body | 24 | 548 | 26.3% | 43.8% | 53.5% | 43.6% | 88.9% | 95.1% | 10 of 10 | 0.75 |
| Civil society | 117 | 2,176 | 19.3% | 36.6% | 46.1% | 37.3% | 87.7% | 88.8% | 8 of 10 | 0.67 |
| Labor | 81 | 1,537 | 17.8% | 32.3% | 38.6% | 33.6% | 91.3% | 96.0% | 4 of 10 | 0.50 |
| Faith | 43 | 677 | 22.3% | 35.0% | 41.4% | 35.9% | 91.9% | 89.4% | 5 of 10 | 0.36 |
| Indigenous | 19 | 293 | 20.1% | 38.2% | 46.4% | 40.6% | 90.1% | 99.3% | 4 of 10 | 0.61 |
| Multistakeholder | 40 | 1,148 | 23.2% | 40.8% | 55.1% | 40.8% | 81.7% | 92.4% | 10 of 10 | 0.90 |
| News media | 48 | 355 | 31.3% | 50.4% | 62.8% | 48.2% | 69.0% | 93.2% | 8 of 10 | 0.79 |
| Other | 44 | 533 | 29.6% | 49.2% | 60.6% | 48.6% | 80.1% | 92.9% | 10 of 10 | 0.81 |

Pooled top 20, in order: Promote innovation and competitiveness (49.7%); Responsible and ethical AI (44.8%); Balance innovation and protection (38.6%); Safe and robust AI (38.4%); Protect privacy and personal data (35.5%); AI literacy and lifelong skills (34.0%); Transparency about AI systems (31.6%); Clear accountability for AI outcomes (29.9%); Multi-stakeholder governance (29.8%); International cooperation and harmonization (28.6%); Lifecycle testing and monitoring (28.4%); Human-centered AI serving humanity (28.1%); Non-discrimination and bias prevention (27.8%); Impact assessment and audit (26.8%); Cybersecurity of AI and machines (24.6%); Technical standards (24.5%); AI to improve public services (24.5%); Capable regulators and enforcement (23.5%); Respect for human rights (23.3%); Human oversight of AI systems (22.2%).

General-AI top 20, in order: Promote innovation and competitiveness (58.2%); Responsible and ethical AI (51.0%); Balance innovation and protection (43.9%); Protect privacy and personal data (43.5%); AI literacy and lifelong skills (41.9%); Safe and robust AI (39.1%); Transparency about AI systems (38.1%); Non-discrimination and bias prevention (34.2%); AI to improve public services (33.5%); Multi-stakeholder governance (33.4%); Clear accountability for AI outcomes (32.2%); International cooperation and harmonization (30.3%); Human-centered AI serving humanity (29.9%); Impact assessment and audit (29.6%); Respect for human rights (27.7%); Lifecycle testing and monitoring (25.4%); Capable regulators and enforcement (24.8%); Equitable access, no one left behind (24.5%); Cybersecurity of AI and machines (23.7%); Explainable AI decisions (21.3%).

Physical-AI top 20, in order: Safe and robust AI (37.2%); Promote innovation and competitiveness (36.0%); Responsible and ethical AI (34.9%); Lifecycle testing and monitoring (33.3%); Technical standards (31.5%); Balance innovation and protection (30.1%); Promote robotics, drone and AV industries (26.8%); Clear accountability for AI outcomes (26.1%); International cooperation and harmonization (26.0%); Cybersecurity of AI and machines (25.9%); Human-centered AI serving humanity (25.3%); Authorization, licensing and registration (25.3%); Adapt law to new technology (24.9%); Human oversight of AI systems (24.6%); Multi-stakeholder governance (23.9%); Protect privacy and personal data (22.6%); Impact assessment and audit (22.3%); Capable regulators and enforcement (21.5%); AI literacy and lifelong skills (21.1%); Transparency about AI systems (21.1%).

The physical-AI top 20 and the general-AI top 20 share 15 principles. In the physical-AI top 20 only: Technical standards; Promote robotics, drone and AV industries; Authorization, licensing and registration; Adapt law to new technology; Human oversight of AI systems. In the general-AI top 20 only: Non-discrimination and bias prevention; AI to improve public services; Respect for human rights; Equitable access, no one left behind; Explainable AI decisions.

Principles with no nearest Jobin et al. principle that physical-AI sources express most often: Promote innovation and competitiveness (36.0%); Technical standards (31.5%); Balance innovation and protection (30.1%); Promote robotics, drone and AV industries (26.8%); Adapt law to new technology (24.9%); Dedicated law for autonomous machines (20.6%); Testing permits and sandboxes (17.8%); Innovation-friendly, proportionate regulation (16.3%); Risk-tiered regulation (14.7%); National security (12.3%).

Share of physical-AI normative sources expressing at least one principle specific to physical AI: 76.8%; at least one principle with no nearest Jobin et al. principle: 77.2%. Among general-AI normative sources: 16.5% and 79.4%.

## C. Pooled ranking against a ranking in which every voice weighs the same

Set: main corpus plus supplement, normative sources (5,529). Pooled share: share of all these sources. Voice-balanced share: the unweighted mean over 15 voices of the share within each voice (government 2499, regulator 483, intergovernmental 727, standards body 29, industry 136, academia 1152, think tank 87, professional body 24, civil society 117, labor 81, faith 43, indigenous 19, multistakeholder 40, news media 48, other 44). Government and academia together are 66% of the pooled set and 13% of the voice-balanced one.

- Top 10: the two rankings share 9 principles. Enter when voices are balanced: Non-discrimination and bias prevention (pooled rank 11). Leave: Multi-stakeholder governance (balanced rank 12).
- Top 20: the two rankings share 18 principles. Enter when voices are balanced: Equitable access, no one left behind (pooled rank 22); Explainable AI decisions (pooled rank 23). Leave: Cybersecurity of AI and machines (balanced rank 21); AI to improve public services (balanced rank 35).
- Top 30: the two rankings share 24 principles. Enter when voices are balanced: Fair sharing of AI benefits (pooled rank 32); Minimize environmental footprint (pooled rank 34); Participatory co-design with affected people (pooled rank 61); Binding law over self-regulation (pooled rank 46); Respect for human dignity (pooled rank 51); Augment, not replace, workers (pooled rank 48). Leave: AI to improve public services (balanced rank 35); Risk-tiered regulation (balanced rank 36); Innovation-friendly, proportionate regulation (balanced rank 44); Prevent misuse and malicious use (balanced rank 43); National technological and data sovereignty (balanced rank 48); AI for sustainable development (balanced rank 40).
- Spearman correlation of the two rankings over 128 principles: 0.92.
- Largest gains in rank when voices are balanced: Free, prior and informed consent (126 to 72); Indigenous data sovereignty (124 to 70); Indigenous participation and treaty partnership (122 to 69); Participatory co-design with affected people (61 to 26); AI use faithful to religious teaching (123 to 91); Well-being before profit and efficiency (89 to 60); Protect jobs against automation (110 to 84); Worker consultation on workplace AI (88 to 63); Worker data rights and monitoring limits (109 to 85); Respect for human dignity (51 to 29).
- Largest losses: Prevent catastrophic AI risks (73 to 110); Military advantage from AI and robots (81 to 114); Dedicated law for autonomous machines (60 to 86); Mandatory insurance (87 to 113); Drones must not endanger people (98 to 123); Uniform national rules (93 to 118); Testing permits and sandboxes (33 to 54); Authorization, licensing and registration (38 to 58); National technological and data sovereignty (29 to 48); Innovation-friendly, proportionate regulation (25 to 44).
- Share of all expressions by family, pooled then voice-balanced: Human dignity, ethics and the human-machine relationship 10.0% / 10.8%; Safety of people and reliability of machines 9.3% / 8.2%; Human control and oversight 4.8% / 5.1%; Accountability, liability and redress 5.7% / 6.0%; Transparency and explainability 6.6% / 7.0%; Fairness, inclusion and non-discrimination 5.8% / 6.6%; Privacy, data and surveillance 6.4% / 6.0%; Work and economic justice 3.2% / 4.9%; Care, education and protected groups 1.4% / 1.6%; Peace, security and the use of force 3.3% / 2.8%; Democracy, participation and who decides 6.3% / 7.1%; Sovereignty, global justice and plural worldviews 4.2% / 5.3%; Environment and sustainable development 2.2% / 2.3%; Innovation, knowledge, skills and public goals 12.5% / 10.4%; Regulatory approach and legal frameworks 6.3% / 5.0%; Assurance and enforcement mechanisms 11.9% / 10.8%.

## Caveats

- Adjustment uses labels assigned by the reading model (voice, document form, physical AI) and cannot remove what they miss.
- The voice-balanced ranking gives the same weight to voices represented by 19 documents as to voices represented by thousands; it is a sensitivity analysis of the aggregation rule, not an estimate of what any population wants.
- Coverage counts expressions, so sources that express many principles weigh more.
