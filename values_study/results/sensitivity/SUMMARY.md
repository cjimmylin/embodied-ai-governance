# Sensitivity analyses requested by reviewers

Script: `values_study/scripts/51_sensitivity_analyses.py` (run as `OPENBLAS_NUM_THREADS=2 python3 51_sensitivity_analyses.py <tables_dir>`; seeds 51 and 52; about five minutes). The script also writes `generated_tables.md` and the CSV files in this folder. A7 is a written finding from files and logs, with no script output.

Shared definitions are those of `50_target_analyses.py` and `analysis_common.py`. The analysis set is the 5,279 normative main sources (main corpus, readable, about AI, not a near-duplicate, expressing at least one principle): 2,018 physical-AI and 3,261 general-AI sources. The adjusted models are logistic regressions of a family indicator on physical AI. They adjust for voice (6 levels), World Bank region (10 including unknown), period (6 including undated), document form (12), English and log text length, with standard errors clustered by issuing organization. q is the Benjamini-Hochberg value. Before going on, the script checks that it reproduces script 50's 16 family odds ratios and the paper's coverage figures, and it stops if either check fails.

Only aggregates are written in this folder. Per-source intermediate files (A3 replications, A4 coder matrices) are in `/home/user/work/sensitivity/`, outside the repository.

---

## A1. Codebook granularity

**Question.** The paper reports that a top-20 list from general-AI sources covers 35.1% of physical-AI expressions and 50.9% of general-AI expressions. Is that gap an artifact of the 28 principles written specifically for physical AI?

**What was done.** Coverage is the share of a group's expressions (source-principle pairs coded present or emphasized) that fall on the listed principles. It was recomputed under four codebooks: (a) the full 128-principle codebook; (b) only the 100 non-specific principles, with lists and denominators recomputed; (c) a merged codebook, in which each specific principle is OR-merged into the non-specific principle of its family with the highest share among all normative main sources; (d) the 16 families, with top-3 and top-5 family lists. The adjusted contrasts of the 100 non-specific principles were taken from script 50's table. The 16 family models were refitted with the specific principles left out of each family indicator.

**What the numbers show.**
- (a) reproduces the paper's figures (35.1% / 50.9% and 37.3% / 50.5%). Without the specific principles, the general-AI top-20 gap falls from 15.8 to 8.6 points (43.2% against 51.8%). Under the merged codebook it is 8.0 points (43.8% against 51.8%), and the pooled top-20 gap is 2.7 points (48.1% against 50.8%). At the family level there is no gap: the general-AI top 5 families cover 44.6% of physical-AI and 44.7% of general-AI family expressions. About half of the principle-level coverage gap is therefore due to the specific principles, and none of it remains at the family level.
- Of the 85 non-specific principles expressed by at least 100 sources (the threshold for the adjusted model), 67 differ between physical-AI and general-AI sources after adjustment (q < 0.05): 49 are less often expressed in physical-AI sources and 18 more often. Recomputing q within the 100 non-specific principles gives the same counts.
- Leaving the specific principles out of the family indicators barely changes the fairness (0.27 to 0.25), privacy (0.27 to 0.23), dignity, transparency and democracy contrasts. It removes the safety contrast (1.71 to 0.95, q = 0.55). It shrinks the peace, security and use-of-force contrast (3.29 to 1.36, q = 0.022). Regulatory approach moves from 1.00 to 0.80 (q = 0.022). The higher prevalence of safety in physical-AI sources rests entirely on the physical-specific safety principles. The lower prevalence of fairness and privacy does not depend on the specific principles.

#### Result tables
##### Coverage of each group's expressions by a short list

Physical and general: normative main sources (physical AI central or relevant, and the rest). Coverage = share of the group's expressions (source-principle pairs, or source-family pairs in (d)) on the listed units. Lists are recomputed within each codebook variant.

| codebook | units | list | physical expressions | physical coverage | general expressions | general coverage | gap, points |
|---|---|---|---|---|---|---|---|
| (a) full codebook, 128 principles | 128 | general-AI top 20 | 27,453 | 35.1% | 43,997 | 50.9% | 15.8 |
| (a) full codebook, 128 principles | 128 | pooled top 20 | 27,453 | 37.3% | 43,997 | 50.5% | 13.2 |
| (b) 100 non-specific principles | 100 | general-AI top 20 | 22,285 | 43.2% | 43,176 | 51.8% | 8.6 |
| (b) 100 non-specific principles | 100 | pooled top 20 | 22,285 | 45.9% | 43,176 | 51.5% | 5.6 |
| (c) merged codebook, 100 principles | 100 | general-AI top 20 | 23,792 | 43.8% | 43,327 | 51.8% | 8.0 |
| (c) merged codebook, 100 principles | 100 | pooled top 20 | 23,792 | 48.1% | 43,327 | 50.8% | 2.7 |
| (d) 16 families | 16 | general-AI top 3 | 12,219 | 28.4% | 22,049 | 29.6% | 1.2 |
| (d) 16 families | 16 | pooled top 3 | 12,219 | 28.4% | 22,049 | 29.6% | 1.2 |
| (d) 16 families | 16 | general-AI top 5 | 12,219 | 44.6% | 22,049 | 44.7% | 0.0 |
| (d) 16 families | 16 | pooled top 5 | 12,219 | 45.6% | 22,049 | 44.2% | -1.3 |

Merge rule for (c): each physical-AI-specific principle is merged (logical OR) into the non-specific principle of the same family with the highest share among all normative main sources. Every family has at least one non-specific principle.

| specific principle | family | merged into | share of normative sources, specific | share, target before merge |
|---|---|---|---|---|
| Honest, respectful social robots | Human dignity, ethics and the human-machine relationship | Responsible and ethical AI | 2.8% | 44.8% |
| Physical safety of people near machines | Safety of people and reliability of machines | Safe and robust AI | 5.8% | 38.4% |
| Fail-safe fallback to safe state | Safety of people and reliability of machines | Safe and robust AI | 4.9% | 38.4% |
| Emergency stop | Safety of people and reliability of machines | Safe and robust AI | 5.3% | 38.4% |
| Operate within defined conditions | Safety of people and reliability of machines | Safe and robust AI | 7.6% | 38.4% |
| Safety of self-learning machines | Safety of people and reliability of machines | Safe and robust AI | 5.1% | 38.4% |
| Automated vehicles safer than human drivers | Safety of people and reliability of machines | Safe and robust AI | 3.5% | 38.4% |
| Priority for vulnerable road users | Safety of people and reliability of machines | Safe and robust AI | 1.3% | 38.4% |
| Drones must not endanger people | Safety of people and reliability of machines | Safe and robust AI | 3.2% | 38.4% |
| Human can take back control | Human control and oversight | Human oversight of AI systems | 4.4% | 22.2% |
| Human operator on board | Human control and oversight | Human oversight of AI systems | 1.6% | 22.2% |
| Liability for autonomous machine harms | Accountability, liability and redress | Clear accountability for AI outcomes | 5.9% | 29.9% |
| Accessible automated vehicles | Fairness, inclusion and non-discrimination | Non-discrimination and bias prevention | 1.1% | 27.8% |
| Privacy around robots, vehicles and drones | Privacy, data and surveillance | Protect privacy and personal data | 4.8% | 35.5% |
| Dignity and consent of care recipients | Care, education and protected groups | Special protection for children | 2.2% | 6.8% |
| Meaningful human control over force | Peace, security and the use of force | National security | 4.6% | 11.7% |
| No machine decision to kill | Peace, security and the use of force | National security | 2.1% | 11.7% |
| Ban fully autonomous weapons | Peace, security and the use of force | National security | 1.5% | 11.7% |
| Prohibit unpredictable or anti-personnel weapons | Peace, security and the use of force | National security | 2.3% | 11.7% |
| Compliance with international humanitarian law | Peace, security and the use of force | National security | 4.7% | 11.7% |
| Binding autonomous weapons treaty | Peace, security and the use of force | National security | 2.1% | 11.7% |
| International arms control of military AI | Peace, security and the use of force | National security | 3.9% | 11.7% |
| Responsible, accountable military AI | Peace, security and the use of force | National security | 3.7% | 11.7% |
| Military advantage from AI and robots | Peace, security and the use of force | National security | 5.1% | 11.7% |
| No armed police or civilian robots | Peace, security and the use of force | National security | 0.6% | 11.7% |
| Automated mobility for public benefit | Environment and sustainable development | AI for sustainable development | 2.3% | 14.5% |
| Promote robotics, drone and AV industries | Innovation, knowledge, skills and public goals | Promote innovation and competitiveness | 12.6% | 49.7% |
| Dedicated law for autonomous machines | Regulatory approach and legal frameworks | Adapt law to new technology | 8.3% | 22.0% |

Lists used:

- (a) full codebook, 128 principles, general-AI top 20: Promote innovation and competitiveness; Responsible and ethical AI; Balance innovation and protection; Protect privacy and personal data; AI literacy and lifelong skills; Safe and robust AI; Transparency about AI systems; Non-discrimination and bias prevention; AI to improve public services; Multi-stakeholder governance; Clear accountability for AI outcomes; International cooperation and harmonization; Human-centered AI serving humanity; Impact assessment and audit; Respect for human rights; Lifecycle testing and monitoring; Capable regulators and enforcement; Equitable access, no one left behind; Cybersecurity of AI and machines; Explainable AI decisions.
- (a) full codebook, 128 principles, pooled top 20: Promote innovation and competitiveness; Responsible and ethical AI; Balance innovation and protection; Safe and robust AI; Protect privacy and personal data; AI literacy and lifelong skills; Transparency about AI systems; Clear accountability for AI outcomes; Multi-stakeholder governance; International cooperation and harmonization; Lifecycle testing and monitoring; Human-centered AI serving humanity; Non-discrimination and bias prevention; Impact assessment and audit; Cybersecurity of AI and machines; AI to improve public services; Technical standards; Capable regulators and enforcement; Respect for human rights; Human oversight of AI systems.
- (b) 100 non-specific principles, general-AI top 20: Promote innovation and competitiveness; Responsible and ethical AI; Balance innovation and protection; Protect privacy and personal data; AI literacy and lifelong skills; Safe and robust AI; Transparency about AI systems; Non-discrimination and bias prevention; AI to improve public services; Multi-stakeholder governance; Clear accountability for AI outcomes; International cooperation and harmonization; Human-centered AI serving humanity; Impact assessment and audit; Respect for human rights; Lifecycle testing and monitoring; Capable regulators and enforcement; Equitable access, no one left behind; Cybersecurity of AI and machines; Explainable AI decisions.
- (b) 100 non-specific principles, pooled top 20: Promote innovation and competitiveness; Responsible and ethical AI; Balance innovation and protection; Safe and robust AI; Protect privacy and personal data; AI literacy and lifelong skills; Transparency about AI systems; Clear accountability for AI outcomes; Multi-stakeholder governance; International cooperation and harmonization; Lifecycle testing and monitoring; Human-centered AI serving humanity; Non-discrimination and bias prevention; Impact assessment and audit; Cybersecurity of AI and machines; AI to improve public services; Technical standards; Capable regulators and enforcement; Respect for human rights; Human oversight of AI systems.
- (c) merged codebook, 100 principles, general-AI top 20: Promote innovation and competitiveness; Responsible and ethical AI; Balance innovation and protection; Protect privacy and personal data; AI literacy and lifelong skills; Safe and robust AI; Transparency about AI systems; Non-discrimination and bias prevention; AI to improve public services; Multi-stakeholder governance; Clear accountability for AI outcomes; International cooperation and harmonization; Human-centered AI serving humanity; Impact assessment and audit; Respect for human rights; Lifecycle testing and monitoring; Capable regulators and enforcement; Equitable access, no one left behind; Cybersecurity of AI and machines; Explainable AI decisions.
- (c) merged codebook, 100 principles, pooled top 20: Promote innovation and competitiveness; Safe and robust AI; Responsible and ethical AI; Balance innovation and protection; Protect privacy and personal data; AI literacy and lifelong skills; Clear accountability for AI outcomes; Transparency about AI systems; Multi-stakeholder governance; International cooperation and harmonization; Non-discrimination and bias prevention; Lifecycle testing and monitoring; Human-centered AI serving humanity; Impact assessment and audit; Adapt law to new technology; Cybersecurity of AI and machines; AI to improve public services; Technical standards; Capable regulators and enforcement; Human oversight of AI systems.
- (d) 16 families, general-AI top 3: Innovation, knowledge, skills and public goals; Human dignity, ethics and the human-machine relationship; Assurance and enforcement mechanisms.
- (d) 16 families, pooled top 3: Innovation, knowledge, skills and public goals; Human dignity, ethics and the human-machine relationship; Assurance and enforcement mechanisms.
- (d) 16 families, general-AI top 5: Innovation, knowledge, skills and public goals; Human dignity, ethics and the human-machine relationship; Assurance and enforcement mechanisms; Safety of people and reliability of machines; Democracy, participation and who decides.
- (d) 16 families, pooled top 5: Innovation, knowledge, skills and public goals; Human dignity, ethics and the human-machine relationship; Assurance and enforcement mechanisms; Safety of people and reliability of machines; Transparency and explainability.

##### Adjusted contrasts of the 100 non-specific principles (script 50's models)

| q definition | non-specific principles | modeled (expressed by at least 100 sources) | differ, q < 0.05 | more often in physical-AI sources | less often in physical-AI sources |
|---|---|---|---|---|---|
| q from script 50 (BH over all modeled principles) | 100 | 85 | 67 | 18 | 49 |
| q recomputed by BH within the non-specific principles | 100 | 85 | 67 | 18 | 49 |

Non-specific principles that differ (q < 0.05 in script 50), less often in physical-AI sources first:

| name | family | physical | general | OR | q |
|---|---|---|---|---|---|
| Creators' rights and human authorship | Work and economic justice | 0.8% | 6.7% | 0.13 (0.07 to 0.22) | <0.0001 |
| Right to contest and human review | Accountability, liability and redress | 3.4% | 10.9% | 0.18 (0.11 to 0.28) | <0.0001 |
| Lawful, transparent government AI | Democracy, participation and who decides | 2.1% | 8.1% | 0.22 (0.15 to 0.31) | <0.0001 |
| Protect privacy and personal data | Privacy, data and surveillance | 22.7% | 43.5% | 0.23 (0.19 to 0.28) | <0.0001 |
| AI to improve public services | Innovation, knowledge, skills and public goals | 9.8% | 33.6% | 0.24 (0.18 to 0.31) | <0.0001 |
| Disclose AI interaction and content | Transparency and explainability | 5.0% | 16.6% | 0.24 (0.16 to 0.36) | <0.0001 |
| Curb concentrated tech power | Democracy, participation and who decides | 1.8% | 5.4% | 0.28 (0.18 to 0.41) | <0.0001 |
| Data minimization and privacy by design | Privacy, data and surveillance | 7.5% | 16.7% | 0.28 (0.22 to 0.35) | <0.0001 |
| Non-discrimination and bias prevention | Fairness, inclusion and non-discrimination | 17.3% | 34.2% | 0.29 (0.23 to 0.36) | <0.0001 |
| No sexual abuse imagery or deepfakes | Care, education and protected groups | 1.1% | 4.1% | 0.29 (0.17 to 0.49) | <0.0001 |
| Protect democracy and information integrity | Democracy, participation and who decides | 4.7% | 13.2% | 0.30 (0.22 to 0.40) | <0.0001 |
| Transparency about AI systems | Transparency and explainability | 21.1% | 38.1% | 0.30 (0.25 to 0.37) | <0.0001 |
| Special protection for children | Care, education and protected groups | 3.8% | 8.6% | 0.32 (0.22 to 0.45) | <0.0001 |
| AI literacy and lifelong skills | Innovation, knowledge, skills and public goals | 21.1% | 41.9% | 0.33 (0.27 to 0.41) | <0.0001 |
| Consent and data subject rights | Privacy, data and surveillance | 8.3% | 15.1% | 0.34 (0.27 to 0.43) | <0.0001 |
| Responsible and ethical AI | Human dignity, ethics and the human-machine relationship | 34.9% | 51.0% | 0.34 (0.28 to 0.42) | <0.0001 |
| Respect for human rights | Human dignity, ethics and the human-machine relationship | 16.2% | 27.7% | 0.35 (0.28 to 0.43) | <0.0001 |
| Equitable access, no one left behind | Fairness, inclusion and non-discrimination | 11.8% | 24.5% | 0.35 (0.27 to 0.44) | <0.0001 |
| Right to a human alternative | Human control and oversight | 1.7% | 3.6% | 0.39 (0.25 to 0.63) | 0.0001 |
| Data governed for public benefit | Privacy, data and surveillance | 8.0% | 16.7% | 0.40 (0.31 to 0.51) | <0.0001 |
| Ban mass surveillance and emotion recognition | Privacy, data and surveillance | 2.0% | 3.2% | 0.41 (0.25 to 0.67) | 0.0006 |
| Balance innovation and protection | Innovation, knowledge, skills and public goals | 30.1% | 43.9% | 0.41 (0.35 to 0.48) | <0.0001 |
| Human makes the final decision | Human control and oversight | 9.8% | 15.8% | 0.43 (0.33 to 0.55) | <0.0001 |
| Explainable AI decisions | Transparency and explainability | 15.0% | 21.3% | 0.44 (0.36 to 0.55) | <0.0001 |
| Public participation and deliberation | Democracy, participation and who decides | 8.4% | 15.6% | 0.45 (0.34 to 0.59) | <0.0001 |
| Culturally grounded AI and ethics | Sovereignty, global justice and plural worldviews | 4.5% | 8.8% | 0.45 (0.34 to 0.61) | <0.0001 |
| Fair sharing of AI benefits | Fairness, inclusion and non-discrimination | 8.6% | 16.1% | 0.47 (0.37 to 0.60) | <0.0001 |
| Preserve human autonomy | Human dignity, ethics and the human-machine relationship | 10.6% | 12.7% | 0.48 (0.39 to 0.59) | <0.0001 |
| Public trust in AI | Democracy, participation and who decides | 11.0% | 19.2% | 0.49 (0.36 to 0.67) | <0.0001 |
| Prohibit unacceptable AI practices | Regulatory approach and legal frameworks | 4.0% | 7.1% | 0.50 (0.35 to 0.71) | 0.0002 |
| Global South voice and equity | Sovereignty, global justice and plural worldviews | 2.2% | 5.4% | 0.51 (0.34 to 0.77) | 0.0016 |
| Promote innovation and competitiveness | Innovation, knowledge, skills and public goals | 36.0% | 58.2% | 0.53 (0.44 to 0.64) | <0.0001 |
| Multi-stakeholder governance | Democracy, participation and who decides | 23.9% | 33.4% | 0.53 (0.44 to 0.63) | <0.0001 |
| Redress and compensation for harm | Accountability, liability and redress | 10.8% | 14.1% | 0.54 (0.43 to 0.68) | <0.0001 |
| Accessibility for disabled people | Fairness, inclusion and non-discrimination | 4.2% | 6.5% | 0.54 (0.41 to 0.73) | 0.0001 |
| Prevent catastrophic AI risks | Safety of people and reliability of machines | 4.5% | 6.4% | 0.55 (0.39 to 0.76) | 0.0004 |
| Clear accountability for AI outcomes | Accountability, liability and redress | 26.1% | 32.2% | 0.56 (0.46 to 0.69) | <0.0001 |
| Gender equality and diversity | Fairness, inclusion and non-discrimination | 6.3% | 11.2% | 0.56 (0.42 to 0.76) | 0.0003 |
| AI for sustainable development | Environment and sustainable development | 9.6% | 17.5% | 0.57 (0.44 to 0.75) | 0.0001 |
| Binding law over self-regulation | Regulatory approach and legal frameworks | 10.0% | 10.9% | 0.60 (0.47 to 0.77) | 0.0001 |
| Impact assessment and audit | Assurance and enforcement mechanisms | 22.4% | 29.6% | 0.61 (0.49 to 0.75) | <0.0001 |
| Human-centered AI serving humanity | Human dignity, ethics and the human-machine relationship | 25.3% | 29.9% | 0.61 (0.51 to 0.73) | <0.0001 |
| Open science and open source | Innovation, knowledge, skills and public goals | 5.1% | 8.6% | 0.62 (0.46 to 0.84) | 0.0025 |
| Just transition for displaced workers | Work and economic justice | 7.1% | 8.6% | 0.65 (0.47 to 0.90) | 0.012 |
| Risk-tiered regulation | Regulatory approach and legal frameworks | 14.7% | 19.2% | 0.66 (0.52 to 0.84) | 0.0009 |
| National technological and data sovereignty | Sovereignty, global justice and plural worldviews | 10.4% | 17.4% | 0.71 (0.55 to 0.93) | 0.015 |
| Calibrated trust, no overreliance | Human control and oversight | 10.1% | 11.7% | 0.74 (0.56 to 0.96) | 0.032 |
| Capable regulators and enforcement | Assurance and enforcement mechanisms | 21.5% | 24.8% | 0.76 (0.60 to 0.96) | 0.025 |
| Safe and robust AI | Safety of people and reliability of machines | 37.2% | 39.1% | 0.79 (0.65 to 0.96) | 0.025 |
| Human oversight of AI systems | Human control and oversight | 24.6% | 20.7% | 1.28 (1.06 to 1.54) | 0.013 |
| National security | Peace, security and the use of force | 12.3% | 11.3% | 1.34 (1.04 to 1.74) | 0.032 |
| Human-in-command of technology | Human control and oversight | 9.7% | 5.4% | 1.45 (1.02 to 2.06) | 0.044 |
| Lifecycle testing and monitoring | Assurance and enforcement mechanisms | 33.3% | 25.4% | 1.78 (1.45 to 2.18) | <0.0001 |
| Testing permits and sandboxes | Assurance and enforcement mechanisms | 17.8% | 12.2% | 1.93 (1.55 to 2.40) | <0.0001 |
| Honest information on automation limits | Transparency and explainability | 14.7% | 9.3% | 1.94 (1.48 to 2.54) | <0.0001 |
| Responsibility stays with humans | Accountability, liability and redress | 18.6% | 8.8% | 2.01 (1.60 to 2.52) | <0.0001 |
| No legal personhood for AI | Human dignity, ethics and the human-machine relationship | 6.0% | 1.4% | 2.23 (1.48 to 3.36) | 0.0002 |
| Technical standards | Assurance and enforcement mechanisms | 31.5% | 20.1% | 2.29 (1.79 to 2.93) | <0.0001 |
| Right to human contact in care | Care, education and protected groups | 4.2% | 1.0% | 2.32 (1.46 to 3.68) | 0.0005 |
| Ethics built into machine behavior | Human dignity, ethics and the human-machine relationship | 10.0% | 2.0% | 2.46 (1.76 to 3.44) | <0.0001 |
| Uniform national rules | Regulatory approach and legal frameworks | 6.2% | 2.4% | 2.66 (1.69 to 4.19) | <0.0001 |
| Incident reporting and data recorders | Assurance and enforcement mechanisms | 16.4% | 6.7% | 3.43 (2.54 to 4.62) | <0.0001 |
| Safety and precaution before deployment | Safety of people and reliability of machines | 14.0% | 4.0% | 3.94 (3.00 to 5.18) | <0.0001 |
| Certification and conformity assessment | Assurance and enforcement mechanisms | 20.1% | 7.1% | 4.27 (3.24 to 5.63) | <0.0001 |
| Occupational safety under automation | Work and economic justice | 9.1% | 1.9% | 5.93 (3.66 to 9.62) | <0.0001 |
| Authorization, licensing and registration | Assurance and enforcement mechanisms | 25.3% | 6.2% | 8.28 (6.00 to 11.42) | <0.0001 |
| Mandatory insurance | Assurance and enforcement mechanisms | 10.8% | 0.5% | 22.16 (12.54 to 39.15) | <0.0001 |

##### Family-level adjusted odds ratios, physical against general, with and without the physical-AI-specific principles

| Family | Specific dropped | Physical / general, full | OR full (95% CI) | q full | Physical / general, non-specific only | OR non-specific (95% CI) | q non-specific |
|---|---|---|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 1 | 50.3% / 63.8% | 0.27 (0.23 to 0.33) | 1.6e-39 | 49.7% / 63.6% | 0.27 (0.23 to 0.33) | 4.4e-39 |
| Safety of people and reliability of machines | 8 | 65.3% / 51.5% | 1.71 (1.45 to 2.01) | 4e-10 | 54.2% / 51.2% | 0.95 (0.80 to 1.13) | 0.55 |
| Human control and oversight | 2 | 37.2% / 31.8% | 1.02 (0.86 to 1.22) | 0.93 | 34.3% / 31.8% | 0.89 (0.74 to 1.06) | 0.21 |
| Accountability, liability and redress | 1 | 41.3% / 39.7% | 0.74 (0.62 to 0.87) | 0.00048 | 38.7% / 39.6% | 0.66 (0.55 to 0.78) | 2.1e-06 |
| Transparency and explainability | 0 | 38.5% / 47.6% | 0.49 (0.41 to 0.59) | 1.1e-14 | 38.5% / 47.6% | 0.49 (0.41 to 0.59) | 1.3e-14 |
| Fairness, inclusion and non-discrimination | 1 | 28.0% / 50.3% | 0.27 (0.23 to 0.32) | 8.1e-45 | 26.9% / 50.3% | 0.25 (0.21 to 0.30) | 4.4e-52 |
| Privacy, data and surveillance | 1 | 29.3% / 49.8% | 0.27 (0.23 to 0.33) | 8.1e-45 | 26.5% / 49.7% | 0.23 (0.20 to 0.28) | 1.2e-56 |
| Work and economic justice | 0 | 21.5% / 22.7% | 0.80 (0.65 to 0.99) | 0.054 | 21.5% / 22.7% | 0.80 (0.65 to 0.99) | 0.054 |
| Care, education and protected groups | 1 | 12.3% / 14.9% | 0.59 (0.48 to 0.73) | 1.1e-06 | 10.9% / 14.8% | 0.53 (0.43 to 0.66) | 2.1e-08 |
| Peace, security and the use of force | 10 | 27.4% / 13.9% | 3.29 (2.52 to 4.29) | 5e-18 | 13.1% / 11.9% | 1.36 (1.06 to 1.75) | 0.022 |
| Democracy, participation and who decides | 0 | 32.7% / 50.4% | 0.38 (0.32 to 0.44) | 1.8e-29 | 32.7% / 50.4% | 0.38 (0.32 to 0.44) | 1.5e-29 |
| Sovereignty, global justice and plural worldviews | 0 | 33.2% / 39.9% | 0.78 (0.65 to 0.93) | 0.0071 | 33.2% / 39.9% | 0.78 (0.65 to 0.93) | 0.0085 |
| Environment and sustainable development | 1 | 19.9% / 22.8% | 1.01 (0.81 to 1.25) | 0.99 | 17.4% / 22.8% | 0.80 (0.64 to 1.00) | 0.054 |
| Innovation, knowledge, skills and public goals | 1 | 59.2% / 81.0% | 0.38 (0.32 to 0.45) | 4e-27 | 55.4% / 81.0% | 0.30 (0.25 to 0.35) | 4e-42 |
| Regulatory approach and legal frameworks | 1 | 46.8% / 40.9% | 1.00 (0.83 to 1.21) | 0.99 | 42.0% / 40.8% | 0.80 (0.67 to 0.96) | 0.022 |
| Assurance and enforcement mechanisms | 0 | 62.6% / 55.2% | 1.52 (1.27 to 1.82) | 1.1e-05 | 62.6% / 55.2% | 1.52 (1.27 to 1.82) | 1.2e-05 |


---

## A2. Kind of machine and military content

**Question.** Does the embodiment contrast mainly reflect weapons and vehicle documents?

**What was done.** (i) The 16 family models were refitted after dropping two groups: every physical-AI source with `autonomous_weapon` among its `physical_ai_types` or `defence` among its `sectors` (519 sources), and every general-AI source in the `defence` sector (153). (ii) For each `physical_ai_types` value with at least 100 normative physical-AI sources (13 kinds; `other` left out), the sources of that kind were compared with all 3,261 general-AI sources. Covariates and clustering follow script 50, and BH is applied within each subset. A source can count in several kinds. These categories were assigned by a model; first-pass between-model kappa ranges from 0.44 (industrial arm) to 0.87 (surgical robot).

**What the numbers show.**
- Without weapons and defence content, fairness (OR 0.30), privacy (0.33), dignity (0.24), transparency (0.49) and democracy (0.43) remain lower in physical-AI sources, and safety (1.83) and assurance (1.89) remain higher. The peace, security and use-of-force contrast reverses (3.29 to 0.68, q = 0.03), so it is carried by weapons and defence documents. Environment becomes higher in physical-AI sources (1.47, q = 0.002).
- Fairness is lower (q < 0.05) for 12 of the 13 kinds of machine. The exception is surgical robots (OR 0.64, q = 0.082). Privacy is lower (q < 0.05) for robots in general, road vehicles, drones, autonomous weapons, industrial arms, humanoids, cobots and maritime or rail. It is not significantly lower for care robots (0.67, q = 0.069), companion robots (0.70, q = 0.14), surgical robots (0.64, q = 0.073), service robots (0.66, q = 0.096) or household robots (0.54, q = 0.075), although every point estimate is below 1.
- Other families are not uniform across kinds of machine. Care robots (2.42) and companion robots (3.45) express human dignity and ethics more often than general-AI sources (against 0.27 overall), and humanoid, surgical and household robots do not differ from them on it. Transparency is not lower for road vehicles (0.81, q = 0.13) or surgical robots (0.96). Road vehicles show higher human control (1.47) and no lower accountability (1.25), and autonomous weapons show higher human control (1.65). Assurance is higher for vehicles, drones, surgical robots and industrial arms, but lower for companion robots (0.53). The paper's general statements about physical AI fit robots, drones, vehicles and industrial machines more closely than care, companion and surgical robots.

#### Result tables
Excluded for (i): 519 physical-AI sources (autonomous weapon type 363, defence sector 515) and 153 general-AI sources in the defence sector. Kept: 1499 physical, 3108 general.

Kinds of machine (physical_ai_types values) with at least 100 normative physical-AI sources: robots_in_general 677; road_vehicle 584; drone 564; autonomous_weapon 363; care_robot 242; industrial_arm 189; companion_robot 183; humanoid 176; surgical_robot 162; service_robot 156; cobot 130; maritime_or_rail 113; household_robot 101. 'other' (98) is left out. A source can count in more than one kind. Each subset is compared with all general-AI normative sources, with the covariates and clustering of script 50. q is Benjamini-Hochberg within the subset (16 families).

**all physical vs all general** (physical 2018, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 50.3% | 63.8% | 0.27 (0.23 to 0.33) | 1.6e-39 |
| Safety of people and reliability of machines | 65.3% | 51.5% | 1.71 (1.45 to 2.01) | 4e-10 |
| Human control and oversight | 37.2% | 31.8% | 1.02 (0.86 to 1.22) | 0.93 |
| Accountability, liability and redress | 41.3% | 39.7% | 0.74 (0.62 to 0.87) | 0.00048 |
| Transparency and explainability | 38.5% | 47.6% | 0.49 (0.41 to 0.59) | 1.1e-14 |
| Fairness, inclusion and non-discrimination | 28.0% | 50.3% | 0.27 (0.23 to 0.32) | 8.1e-45 |
| Privacy, data and surveillance | 29.3% | 49.8% | 0.27 (0.23 to 0.33) | 8.1e-45 |
| Work and economic justice | 21.5% | 22.7% | 0.80 (0.65 to 0.99) | 0.054 |
| Care, education and protected groups | 12.3% | 14.9% | 0.59 (0.48 to 0.73) | 1.1e-06 |
| Peace, security and the use of force | 27.4% | 13.9% | 3.29 (2.52 to 4.29) | 5e-18 |
| Democracy, participation and who decides | 32.7% | 50.4% | 0.38 (0.32 to 0.44) | 1.8e-29 |
| Sovereignty, global justice and plural worldviews | 33.2% | 39.9% | 0.78 (0.65 to 0.93) | 0.0071 |
| Environment and sustainable development | 19.9% | 22.8% | 1.01 (0.81 to 1.25) | 0.99 |
| Innovation, knowledge, skills and public goals | 59.2% | 81.0% | 0.38 (0.32 to 0.45) | 4e-27 |
| Regulatory approach and legal frameworks | 46.8% | 40.9% | 1.00 (0.83 to 1.21) | 0.99 |
| Assurance and enforcement mechanisms | 62.6% | 55.2% | 1.52 (1.27 to 1.82) | 1.1e-05 |

**(i) without weapons and defence** (physical 1499, general 3108)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 47.0% | 63.8% | 0.24 (0.20 to 0.31) | 2.2e-34 |
| Safety of people and reliability of machines | 65.4% | 51.4% | 1.83 (1.52 to 2.21) | 4.2e-10 |
| Human control and oversight | 35.8% | 32.1% | 0.87 (0.70 to 1.08) | 0.23 |
| Accountability, liability and redress | 39.0% | 40.2% | 0.66 (0.53 to 0.81) | 0.00013 |
| Transparency and explainability | 39.6% | 48.2% | 0.49 (0.40 to 0.61) | 3.7e-11 |
| Fairness, inclusion and non-discrimination | 27.4% | 50.5% | 0.30 (0.24 to 0.36) | 8.8e-31 |
| Privacy, data and surveillance | 31.3% | 50.4% | 0.33 (0.27 to 0.40) | 2e-27 |
| Work and economic justice | 21.4% | 22.6% | 0.91 (0.71 to 1.17) | 0.47 |
| Care, education and protected groups | 14.5% | 15.1% | 0.69 (0.55 to 0.87) | 0.002 |
| Peace, security and the use of force | 7.1% | 10.6% | 0.68 (0.48 to 0.95) | 0.03 |
| Democracy, participation and who decides | 31.7% | 50.5% | 0.43 (0.36 to 0.52) | 4.5e-18 |
| Sovereignty, global justice and plural worldviews | 26.6% | 38.8% | 0.64 (0.52 to 0.80) | 9.3e-05 |
| Environment and sustainable development | 21.3% | 22.7% | 1.47 (1.16 to 1.87) | 0.0021 |
| Innovation, knowledge, skills and public goals | 59.9% | 80.7% | 0.51 (0.42 to 0.61) | 1e-11 |
| Regulatory approach and legal frameworks | 46.4% | 41.2% | 1.09 (0.87 to 1.36) | 0.47 |
| Assurance and enforcement mechanisms | 65.1% | 55.5% | 1.89 (1.54 to 2.34) | 5.2e-09 |

**(ii) robots_in_general** (physical 677, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 68.5% | 63.8% | 0.63 (0.48 to 0.82) | 0.0012 |
| Safety of people and reliability of machines | 62.6% | 51.5% | 1.32 (1.01 to 1.73) | 0.062 |
| Human control and oversight | 37.7% | 31.8% | 0.92 (0.66 to 1.28) | 0.69 |
| Accountability, liability and redress | 45.5% | 39.7% | 0.82 (0.63 to 1.06) | 0.18 |
| Transparency and explainability | 42.2% | 47.6% | 0.57 (0.43 to 0.76) | 0.00039 |
| Fairness, inclusion and non-discrimination | 35.3% | 50.3% | 0.37 (0.27 to 0.50) | 3.8e-10 |
| Privacy, data and surveillance | 32.1% | 49.8% | 0.32 (0.24 to 0.42) | 2e-15 |
| Work and economic justice | 32.1% | 22.7% | 1.37 (1.02 to 1.85) | 0.062 |
| Care, education and protected groups | 12.1% | 14.9% | 0.70 (0.47 to 1.05) | 0.12 |
| Peace, security and the use of force | 25.6% | 13.9% | 2.47 (1.65 to 3.67) | 3e-05 |
| Democracy, participation and who decides | 36.6% | 50.4% | 0.44 (0.34 to 0.57) | 2e-09 |
| Sovereignty, global justice and plural worldviews | 34.9% | 39.9% | 0.70 (0.54 to 0.92) | 0.02 |
| Environment and sustainable development | 23.5% | 22.8% | 1.09 (0.77 to 1.54) | 0.69 |
| Innovation, knowledge, skills and public goals | 67.2% | 81.0% | 0.48 (0.38 to 0.61) | 8.2e-09 |
| Regulatory approach and legal frameworks | 48.3% | 40.9% | 0.88 (0.68 to 1.14) | 0.4 |
| Assurance and enforcement mechanisms | 55.7% | 55.2% | 1.01 (0.80 to 1.29) | 0.91 |

**(ii) road_vehicle** (physical 584, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 51.2% | 63.8% | 0.30 (0.23 to 0.40) | 1.4e-15 |
| Safety of people and reliability of machines | 77.9% | 51.5% | 2.40 (1.87 to 3.09) | 4.4e-11 |
| Human control and oversight | 48.8% | 31.8% | 1.47 (1.15 to 1.89) | 0.0045 |
| Accountability, liability and redress | 55.5% | 39.7% | 1.25 (1.00 to 1.56) | 0.072 |
| Transparency and explainability | 53.3% | 47.6% | 0.81 (0.63 to 1.05) | 0.13 |
| Fairness, inclusion and non-discrimination | 40.8% | 50.3% | 0.42 (0.32 to 0.55) | 2.2e-09 |
| Privacy, data and surveillance | 43.3% | 49.8% | 0.41 (0.32 to 0.52) | 9.3e-12 |
| Work and economic justice | 27.4% | 22.7% | 0.82 (0.61 to 1.10) | 0.22 |
| Care, education and protected groups | 11.3% | 14.9% | 0.45 (0.30 to 0.69) | 0.0004 |
| Peace, security and the use of force | 21.1% | 13.9% | 1.11 (0.77 to 1.58) | 0.62 |
| Democracy, participation and who decides | 49.3% | 50.4% | 0.71 (0.55 to 0.92) | 0.015 |
| Sovereignty, global justice and plural worldviews | 44.7% | 39.9% | 1.06 (0.80 to 1.40) | 0.69 |
| Environment and sustainable development | 38.5% | 22.8% | 2.29 (1.72 to 3.04) | 3e-08 |
| Innovation, knowledge, skills and public goals | 75.0% | 81.0% | 0.74 (0.56 to 0.98) | 0.055 |
| Regulatory approach and legal frameworks | 68.2% | 40.9% | 2.14 (1.57 to 2.91) | 3.3e-06 |
| Assurance and enforcement mechanisms | 79.1% | 55.2% | 2.64 (1.95 to 3.57) | 1.3e-09 |

**(ii) drone** (physical 564, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 38.8% | 63.8% | 0.23 (0.17 to 0.30) | 3.9e-24 |
| Safety of people and reliability of machines | 71.5% | 51.5% | 1.96 (1.56 to 2.46) | 1.8e-08 |
| Human control and oversight | 34.0% | 31.8% | 0.84 (0.66 to 1.05) | 0.14 |
| Accountability, liability and redress | 41.3% | 39.7% | 0.64 (0.51 to 0.79) | 6.2e-05 |
| Transparency and explainability | 35.8% | 47.6% | 0.37 (0.30 to 0.48) | 2.3e-15 |
| Fairness, inclusion and non-discrimination | 20.9% | 50.3% | 0.16 (0.12 to 0.20) | 5.7e-43 |
| Privacy, data and surveillance | 35.3% | 49.8% | 0.30 (0.23 to 0.39) | 4.5e-19 |
| Work and economic justice | 20.6% | 22.7% | 0.71 (0.54 to 0.94) | 0.022 |
| Care, education and protected groups | 5.5% | 14.9% | 0.22 (0.14 to 0.35) | 3e-10 |
| Peace, security and the use of force | 49.1% | 13.9% | 8.06 (5.68 to 11.44) | 1.4e-30 |
| Democracy, participation and who decides | 34.6% | 50.4% | 0.37 (0.29 to 0.46) | 3.4e-16 |
| Sovereignty, global justice and plural worldviews | 37.8% | 39.9% | 0.91 (0.72 to 1.15) | 0.44 |
| Environment and sustainable development | 22.0% | 22.8% | 0.97 (0.73 to 1.27) | 0.8 |
| Innovation, knowledge, skills and public goals | 59.0% | 81.0% | 0.35 (0.27 to 0.46) | 9.7e-15 |
| Regulatory approach and legal frameworks | 54.1% | 40.9% | 1.20 (0.96 to 1.51) | 0.14 |
| Assurance and enforcement mechanisms | 73.2% | 55.2% | 1.75 (1.32 to 2.30) | 0.00011 |

**(ii) autonomous_weapon** (physical 363, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 66.4% | 63.8% | 0.61 (0.45 to 0.82) | 0.0014 |
| Safety of people and reliability of machines | 66.4% | 51.5% | 1.59 (1.19 to 2.12) | 0.0024 |
| Human control and oversight | 46.3% | 31.8% | 1.65 (1.18 to 2.31) | 0.0046 |
| Accountability, liability and redress | 55.4% | 39.7% | 1.33 (0.99 to 1.79) | 0.066 |
| Transparency and explainability | 36.6% | 47.6% | 0.52 (0.38 to 0.70) | 3.8e-05 |
| Fairness, inclusion and non-discrimination | 30.9% | 50.3% | 0.23 (0.16 to 0.32) | 4.3e-17 |
| Privacy, data and surveillance | 18.2% | 49.8% | 0.13 (0.09 to 0.19) | 1.5e-25 |
| Work and economic justice | 14.0% | 22.7% | 0.35 (0.23 to 0.52) | 5.2e-07 |
| Care, education and protected groups | 4.7% | 14.9% | 0.30 (0.17 to 0.53) | 6e-05 |
| Peace, security and the use of force | 90.4% | 13.9% | 107.42 (67.07 to 172.06) | 4e-83 |
| Democracy, participation and who decides | 32.0% | 50.4% | 0.26 (0.19 to 0.35) | 4.5e-17 |
| Sovereignty, global justice and plural worldviews | 55.6% | 39.9% | 1.44 (1.06 to 1.97) | 0.025 |
| Environment and sustainable development | 11.8% | 22.8% | 0.32 (0.21 to 0.48) | 1.1e-07 |
| Innovation, knowledge, skills and public goals | 50.1% | 81.0% | 0.16 (0.12 to 0.22) | 1.2e-30 |
| Regulatory approach and legal frameworks | 49.9% | 40.9% | 0.90 (0.67 to 1.20) | 0.46 |
| Assurance and enforcement mechanisms | 51.0% | 55.2% | 0.77 (0.58 to 1.01) | 0.066 |

**(ii) care_robot** (physical 242, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 87.6% | 63.8% | 2.42 (1.52 to 3.84) | 0.0014 |
| Safety of people and reliability of machines | 66.1% | 51.5% | 1.66 (1.19 to 2.31) | 0.0078 |
| Human control and oversight | 44.2% | 31.8% | 1.07 (0.76 to 1.51) | 0.82 |
| Accountability, liability and redress | 42.6% | 39.7% | 0.73 (0.52 to 1.01) | 0.1 |
| Transparency and explainability | 43.8% | 47.6% | 0.60 (0.43 to 0.84) | 0.0078 |
| Fairness, inclusion and non-discrimination | 43.8% | 50.3% | 0.57 (0.40 to 0.81) | 0.0068 |
| Privacy, data and surveillance | 46.3% | 49.8% | 0.67 (0.46 to 0.97) | 0.069 |
| Work and economic justice | 35.1% | 22.7% | 1.42 (0.98 to 2.07) | 0.1 |
| Care, education and protected groups | 43.4% | 14.9% | 4.91 (3.35 to 7.20) | 5.2e-15 |
| Peace, security and the use of force | 12.8% | 13.9% | 1.00 (0.59 to 1.70) | 0.99 |
| Democracy, participation and who decides | 55.4% | 50.4% | 1.25 (0.89 to 1.76) | 0.28 |
| Sovereignty, global justice and plural worldviews | 34.7% | 39.9% | 0.88 (0.62 to 1.27) | 0.67 |
| Environment and sustainable development | 19.4% | 22.8% | 0.98 (0.63 to 1.53) | 0.99 |
| Innovation, knowledge, skills and public goals | 68.6% | 81.0% | 0.51 (0.36 to 0.74) | 0.0016 |
| Regulatory approach and legal frameworks | 38.0% | 40.9% | 0.61 (0.43 to 0.88) | 0.018 |
| Assurance and enforcement mechanisms | 55.8% | 55.2% | 1.07 (0.76 to 1.50) | 0.82 |

**(ii) industrial_arm** (physical 189, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 54.5% | 63.8% | 0.38 (0.26 to 0.56) | 1.9e-06 |
| Safety of people and reliability of machines | 66.7% | 51.5% | 1.47 (1.00 to 2.15) | 0.061 |
| Human control and oversight | 29.1% | 31.8% | 0.59 (0.39 to 0.88) | 0.016 |
| Accountability, liability and redress | 39.2% | 39.7% | 0.58 (0.40 to 0.84) | 0.0086 |
| Transparency and explainability | 37.0% | 47.6% | 0.40 (0.28 to 0.59) | 7.6e-06 |
| Fairness, inclusion and non-discrimination | 28.0% | 50.3% | 0.21 (0.14 to 0.31) | 1.1e-12 |
| Privacy, data and surveillance | 27.0% | 49.8% | 0.19 (0.13 to 0.29) | 6.6e-14 |
| Work and economic justice | 56.1% | 22.7% | 3.52 (2.40 to 5.16) | 6e-10 |
| Care, education and protected groups | 9.5% | 14.9% | 0.56 (0.33 to 0.96) | 0.049 |
| Peace, security and the use of force | 15.3% | 13.9% | 1.09 (0.64 to 1.84) | 0.81 |
| Democracy, participation and who decides | 37.6% | 50.4% | 0.42 (0.29 to 0.60) | 8.1e-06 |
| Sovereignty, global justice and plural worldviews | 40.7% | 39.9% | 0.93 (0.64 to 1.35) | 0.8 |
| Environment and sustainable development | 22.2% | 22.8% | 0.96 (0.60 to 1.54) | 0.87 |
| Innovation, knowledge, skills and public goals | 70.4% | 81.0% | 0.46 (0.31 to 0.68) | 0.00021 |
| Regulatory approach and legal frameworks | 43.9% | 40.9% | 0.66 (0.46 to 0.95) | 0.042 |
| Assurance and enforcement mechanisms | 69.8% | 55.2% | 1.54 (1.04 to 2.28) | 0.048 |

**(ii) companion_robot** (physical 183, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 89.6% | 63.8% | 3.45 (2.00 to 5.94) | 4.2e-05 |
| Safety of people and reliability of machines | 48.6% | 51.5% | 1.00 (0.69 to 1.46) | 0.99 |
| Human control and oversight | 32.8% | 31.8% | 0.68 (0.45 to 1.03) | 0.097 |
| Accountability, liability and redress | 35.0% | 39.7% | 0.63 (0.42 to 0.94) | 0.049 |
| Transparency and explainability | 37.2% | 47.6% | 0.58 (0.40 to 0.84) | 0.0083 |
| Fairness, inclusion and non-discrimination | 35.0% | 50.3% | 0.48 (0.32 to 0.73) | 0.0024 |
| Privacy, data and surveillance | 39.3% | 49.8% | 0.70 (0.45 to 1.10) | 0.14 |
| Work and economic justice | 20.8% | 22.7% | 0.76 (0.46 to 1.24) | 0.28 |
| Care, education and protected groups | 41.0% | 14.9% | 6.18 (3.85 to 9.92) | 7.5e-13 |
| Peace, security and the use of force | 3.8% | 13.9% | 0.44 (0.16 to 1.21) | 0.14 |
| Democracy, participation and who decides | 36.1% | 50.4% | 0.67 (0.45 to 1.00) | 0.088 |
| Sovereignty, global justice and plural worldviews | 23.5% | 39.9% | 0.65 (0.42 to 1.01) | 0.088 |
| Environment and sustainable development | 8.7% | 22.8% | 0.58 (0.31 to 1.08) | 0.11 |
| Innovation, knowledge, skills and public goals | 55.7% | 81.0% | 0.36 (0.25 to 0.54) | 3.6e-06 |
| Regulatory approach and legal frameworks | 28.4% | 40.9% | 0.51 (0.34 to 0.76) | 0.0027 |
| Assurance and enforcement mechanisms | 35.0% | 55.2% | 0.53 (0.36 to 0.78) | 0.0036 |

**(ii) humanoid** (physical 176, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 76.1% | 63.8% | 1.22 (0.79 to 1.90) | 0.54 |
| Safety of people and reliability of machines | 53.4% | 51.5% | 1.13 (0.78 to 1.63) | 0.69 |
| Human control and oversight | 30.1% | 31.8% | 0.64 (0.40 to 1.05) | 0.12 |
| Accountability, liability and redress | 36.4% | 39.7% | 0.63 (0.41 to 0.96) | 0.08 |
| Transparency and explainability | 29.0% | 47.6% | 0.36 (0.23 to 0.56) | 3e-05 |
| Fairness, inclusion and non-discrimination | 30.1% | 50.3% | 0.35 (0.23 to 0.53) | 1.6e-05 |
| Privacy, data and surveillance | 30.1% | 49.8% | 0.39 (0.26 to 0.59) | 5.7e-05 |
| Work and economic justice | 25.0% | 22.7% | 0.91 (0.57 to 1.45) | 0.75 |
| Care, education and protected groups | 14.8% | 14.9% | 1.14 (0.70 to 1.86) | 0.69 |
| Peace, security and the use of force | 15.9% | 13.9% | 1.75 (0.98 to 3.11) | 0.1 |
| Democracy, participation and who decides | 33.5% | 50.4% | 0.49 (0.33 to 0.73) | 0.0016 |
| Sovereignty, global justice and plural worldviews | 38.6% | 39.9% | 1.11 (0.74 to 1.68) | 0.69 |
| Environment and sustainable development | 11.9% | 22.8% | 0.58 (0.33 to 1.01) | 0.1 |
| Innovation, knowledge, skills and public goals | 63.6% | 81.0% | 0.43 (0.28 to 0.66) | 0.00046 |
| Regulatory approach and legal frameworks | 39.8% | 40.9% | 0.68 (0.47 to 0.98) | 0.089 |
| Assurance and enforcement mechanisms | 49.4% | 55.2% | 0.97 (0.65 to 1.43) | 0.87 |

**(ii) surgical_robot** (physical 162, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 74.7% | 63.8% | 0.99 (0.66 to 1.49) | 0.96 |
| Safety of people and reliability of machines | 73.5% | 51.5% | 2.33 (1.57 to 3.45) | 0.00021 |
| Human control and oversight | 51.9% | 31.8% | 1.49 (1.03 to 2.17) | 0.079 |
| Accountability, liability and redress | 59.9% | 39.7% | 1.53 (1.05 to 2.22) | 0.073 |
| Transparency and explainability | 54.9% | 47.6% | 0.96 (0.66 to 1.38) | 0.94 |
| Fairness, inclusion and non-discrimination | 48.1% | 50.3% | 0.64 (0.42 to 0.98) | 0.082 |
| Privacy, data and surveillance | 46.3% | 49.8% | 0.64 (0.43 to 0.95) | 0.073 |
| Work and economic justice | 40.7% | 22.7% | 1.85 (1.23 to 2.76) | 0.012 |
| Care, education and protected groups | 45.1% | 14.9% | 5.37 (3.63 to 7.96) | 8e-16 |
| Peace, security and the use of force | 16.0% | 13.9% | 1.52 (0.83 to 2.77) | 0.27 |
| Democracy, participation and who decides | 45.1% | 50.4% | 0.78 (0.54 to 1.14) | 0.3 |
| Sovereignty, global justice and plural worldviews | 37.0% | 39.9% | 0.97 (0.65 to 1.44) | 0.95 |
| Environment and sustainable development | 16.0% | 22.8% | 0.78 (0.45 to 1.34) | 0.49 |
| Innovation, knowledge, skills and public goals | 79.6% | 81.0% | 0.86 (0.55 to 1.34) | 0.61 |
| Regulatory approach and legal frameworks | 56.2% | 40.9% | 1.35 (0.91 to 1.98) | 0.24 |
| Assurance and enforcement mechanisms | 71.6% | 55.2% | 2.05 (1.38 to 3.06) | 0.0022 |

**(ii) service_robot** (physical 156, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 65.4% | 63.8% | 0.79 (0.52 to 1.19) | 0.27 |
| Safety of people and reliability of machines | 55.8% | 51.5% | 1.27 (0.87 to 1.86) | 0.25 |
| Human control and oversight | 25.6% | 31.8% | 0.54 (0.35 to 0.83) | 0.023 |
| Accountability, liability and redress | 31.4% | 39.7% | 0.56 (0.38 to 0.85) | 0.023 |
| Transparency and explainability | 33.3% | 47.6% | 0.48 (0.32 to 0.72) | 0.0026 |
| Fairness, inclusion and non-discrimination | 28.8% | 50.3% | 0.34 (0.22 to 0.52) | 2.1e-05 |
| Privacy, data and surveillance | 41.7% | 49.8% | 0.66 (0.45 to 0.99) | 0.096 |
| Work and economic justice | 33.3% | 22.7% | 1.51 (0.98 to 2.33) | 0.096 |
| Care, education and protected groups | 19.2% | 14.9% | 1.86 (1.13 to 3.06) | 0.046 |
| Peace, security and the use of force | 7.1% | 13.9% | 0.59 (0.28 to 1.24) | 0.2 |
| Democracy, participation and who decides | 41.0% | 50.4% | 0.72 (0.49 to 1.05) | 0.11 |
| Sovereignty, global justice and plural worldviews | 30.1% | 39.9% | 0.67 (0.43 to 1.02) | 0.096 |
| Environment and sustainable development | 17.9% | 22.8% | 1.06 (0.63 to 1.78) | 0.83 |
| Innovation, knowledge, skills and public goals | 73.7% | 81.0% | 0.67 (0.44 to 1.03) | 0.096 |
| Regulatory approach and legal frameworks | 35.9% | 40.9% | 0.65 (0.43 to 0.96) | 0.085 |
| Assurance and enforcement mechanisms | 60.3% | 55.2% | 1.49 (0.98 to 2.27) | 0.096 |

**(ii) cobot** (physical 130, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 60.0% | 63.8% | 0.49 (0.31 to 0.79) | 0.0048 |
| Safety of people and reliability of machines | 73.8% | 51.5% | 2.25 (1.40 to 3.61) | 0.0016 |
| Human control and oversight | 34.6% | 31.8% | 0.78 (0.48 to 1.27) | 0.34 |
| Accountability, liability and redress | 32.3% | 39.7% | 0.42 (0.27 to 0.67) | 0.00083 |
| Transparency and explainability | 43.1% | 47.6% | 0.52 (0.34 to 0.80) | 0.0048 |
| Fairness, inclusion and non-discrimination | 26.9% | 50.3% | 0.17 (0.10 to 0.28) | 4.1e-11 |
| Privacy, data and surveillance | 26.2% | 49.8% | 0.17 (0.10 to 0.28) | 6.3e-11 |
| Work and economic justice | 66.2% | 22.7% | 6.31 (3.84 to 10.39) | 6.4e-12 |
| Care, education and protected groups | 6.9% | 14.9% | 0.39 (0.18 to 0.83) | 0.019 |
| Peace, security and the use of force | 10.0% | 13.9% | 0.61 (0.33 to 1.10) | 0.13 |
| Democracy, participation and who decides | 41.5% | 50.4% | 0.48 (0.32 to 0.74) | 0.0016 |
| Sovereignty, global justice and plural worldviews | 29.2% | 39.9% | 0.46 (0.27 to 0.80) | 0.008 |
| Environment and sustainable development | 26.2% | 22.8% | 1.17 (0.68 to 2.02) | 0.58 |
| Innovation, knowledge, skills and public goals | 69.2% | 81.0% | 0.43 (0.27 to 0.69) | 0.0011 |
| Regulatory approach and legal frameworks | 34.6% | 40.9% | 0.45 (0.29 to 0.70) | 0.0011 |
| Assurance and enforcement mechanisms | 68.5% | 55.2% | 1.40 (0.88 to 2.22) | 0.17 |

**(ii) maritime_or_rail** (physical 113, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 53.1% | 63.8% | 0.36 (0.23 to 0.56) | 2.3e-05 |
| Safety of people and reliability of machines | 68.1% | 51.5% | 1.15 (0.74 to 1.77) | 0.57 |
| Human control and oversight | 47.8% | 31.8% | 1.70 (1.06 to 2.73) | 0.053 |
| Accountability, liability and redress | 43.4% | 39.7% | 0.71 (0.46 to 1.08) | 0.19 |
| Transparency and explainability | 46.9% | 47.6% | 0.58 (0.36 to 0.92) | 0.05 |
| Fairness, inclusion and non-discrimination | 35.4% | 50.3% | 0.23 (0.13 to 0.42) | 5.1e-06 |
| Privacy, data and surveillance | 38.1% | 49.8% | 0.21 (0.13 to 0.36) | 5.3e-08 |
| Work and economic justice | 39.8% | 22.7% | 1.32 (0.80 to 2.18) | 0.38 |
| Care, education and protected groups | 15.9% | 14.9% | 0.60 (0.27 to 1.33) | 0.33 |
| Peace, security and the use of force | 55.8% | 13.9% | 5.64 (3.42 to 9.29) | 1.9e-10 |
| Democracy, participation and who decides | 53.1% | 50.4% | 0.56 (0.35 to 0.91) | 0.048 |
| Sovereignty, global justice and plural worldviews | 56.6% | 39.9% | 1.25 (0.76 to 2.04) | 0.46 |
| Environment and sustainable development | 36.3% | 22.8% | 1.17 (0.62 to 2.22) | 0.63 |
| Innovation, knowledge, skills and public goals | 82.3% | 81.0% | 0.74 (0.35 to 1.56) | 0.5 |
| Regulatory approach and legal frameworks | 61.9% | 40.9% | 1.31 (0.80 to 2.12) | 0.38 |
| Assurance and enforcement mechanisms | 78.8% | 55.2% | 2.05 (1.20 to 3.51) | 0.028 |

**(ii) household_robot** (physical 101, general 3261)

| Family | Physical | General | OR (95% CI) | q |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 73.3% | 63.8% | 1.07 (0.64 to 1.79) | 0.86 |
| Safety of people and reliability of machines | 65.3% | 51.5% | 1.66 (1.04 to 2.64) | 0.076 |
| Human control and oversight | 31.7% | 31.8% | 0.54 (0.33 to 0.88) | 0.044 |
| Accountability, liability and redress | 38.6% | 39.7% | 0.64 (0.40 to 1.01) | 0.098 |
| Transparency and explainability | 43.6% | 47.6% | 0.62 (0.38 to 1.03) | 0.1 |
| Fairness, inclusion and non-discrimination | 21.8% | 50.3% | 0.19 (0.10 to 0.38) | 2.1e-05 |
| Privacy, data and surveillance | 39.6% | 49.8% | 0.54 (0.31 to 0.94) | 0.075 |
| Work and economic justice | 25.7% | 22.7% | 0.89 (0.51 to 1.56) | 0.82 |
| Care, education and protected groups | 21.8% | 14.9% | 1.96 (1.04 to 3.69) | 0.076 |
| Peace, security and the use of force | 7.9% | 13.9% | 0.75 (0.31 to 1.82) | 0.7 |
| Democracy, participation and who decides | 35.6% | 50.4% | 0.52 (0.32 to 0.85) | 0.038 |
| Sovereignty, global justice and plural worldviews | 30.7% | 39.9% | 0.75 (0.44 to 1.27) | 0.42 |
| Environment and sustainable development | 15.8% | 22.8% | 0.89 (0.47 to 1.69) | 0.82 |
| Innovation, knowledge, skills and public goals | 61.4% | 81.0% | 0.35 (0.22 to 0.56) | 0.00011 |
| Regulatory approach and legal frameworks | 28.7% | 40.9% | 0.39 (0.23 to 0.67) | 0.0034 |
| Assurance and enforcement mechanisms | 55.4% | 55.2% | 1.00 (0.63 to 1.59) | 1 |

Compact view, adjusted odds ratios (* q < 0.05 within subset):

| subset | n physical | Fairness, inclusion and non-discrimination | Privacy, data and surveillance | Transparency and explainability | Human dignity, ethics and the human-machine relationship | Democracy, participation and who decides | Safety of people and reliability of machines | Peace, security and the use of force | Assurance and enforcement mechanisms | Human control and oversight | Accountability, liability and redress |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all physical vs all general | 2018 | 0.27* | 0.27* | 0.49* | 0.27* | 0.38* | 1.71* | 3.29* | 1.52* | 1.02 | 0.74* |
| (i) without weapons and defence | 1499 | 0.30* | 0.33* | 0.49* | 0.24* | 0.43* | 1.83* | 0.68* | 1.89* | 0.87 | 0.66* |
| (ii) robots_in_general | 677 | 0.37* | 0.32* | 0.57* | 0.63* | 0.44* | 1.32 | 2.47* | 1.01 | 0.92 | 0.82 |
| (ii) road_vehicle | 584 | 0.42* | 0.41* | 0.81 | 0.30* | 0.71* | 2.40* | 1.11 | 2.64* | 1.47* | 1.25 |
| (ii) drone | 564 | 0.16* | 0.30* | 0.37* | 0.23* | 0.37* | 1.96* | 8.06* | 1.75* | 0.84 | 0.64* |
| (ii) autonomous_weapon | 363 | 0.23* | 0.13* | 0.52* | 0.61* | 0.26* | 1.59* | 107.42* | 0.77 | 1.65* | 1.33 |
| (ii) care_robot | 242 | 0.57* | 0.67 | 0.60* | 2.42* | 1.25 | 1.66* | 1.00 | 1.07 | 1.07 | 0.73 |
| (ii) industrial_arm | 189 | 0.21* | 0.19* | 0.40* | 0.38* | 0.42* | 1.47 | 1.09 | 1.54* | 0.59* | 0.58* |
| (ii) companion_robot | 183 | 0.48* | 0.70 | 0.58* | 3.45* | 0.67 | 1.00 | 0.44 | 0.53* | 0.68 | 0.63* |
| (ii) humanoid | 176 | 0.35* | 0.39* | 0.36* | 1.22 | 0.49* | 1.13 | 1.75 | 0.97 | 0.64 | 0.63 |
| (ii) surgical_robot | 162 | 0.64 | 0.64 | 0.96 | 0.99 | 0.78 | 2.33* | 1.52 | 2.05* | 1.49 | 1.53 |
| (ii) service_robot | 156 | 0.34* | 0.66 | 0.48* | 0.79 | 0.72 | 1.27 | 0.59 | 1.49 | 0.54* | 0.56* |
| (ii) cobot | 130 | 0.17* | 0.17* | 0.52* | 0.49* | 0.48* | 2.25* | 0.61 | 1.40 | 0.78 | 0.42* |
| (ii) maritime_or_rail | 113 | 0.23* | 0.21* | 0.58* | 0.36* | 0.56* | 1.15 | 5.64* | 2.05* | 1.70 | 0.71 |
| (ii) household_robot | 101 | 0.19* | 0.54 | 0.62 | 1.07 | 0.52* | 1.66 | 0.75 | 1.00 | 0.54* | 0.64 |


---

## A3. Noise in the covariate labels

**Question.** Voice, document form and region were assigned by a model. Could errors in these labels drive the adjusted contrasts?

**What was done.** Between-model agreement (Haiku against Sonnet, 460 first-pass readings) is 92.4% for issuer type, 89.1% for document form and 93.9% for region. Region is not in `reliability_pass1.md`, so it was computed from the two readings with derive.py's rule. In each of 200 replications, each source's voice, form and region (at the levels the model uses) was moved to a different category with probability one minus agreement. The new category was drawn in proportion to category frequencies, and the 16 family models were refitted. Using the raw issuer-type agreement for voice is conservative: agreement at the six model levels is 93.5%.

**What the numbers show.** Covariate noise of this size hardly moves the estimates. Median odds ratios move by at most about 10%, mostly toward 1 (largest shifts: dignity 0.27 to 0.30, peace 3.29 to 3.13, assurance 1.52 to 1.47). No family with q < 0.05 changes direction or loses significance in any replication. Changes in direction occur only where the odds ratio is close to 1: environment (1.01, median 0.95 in all 200 replications), human control and regulatory approach. Work and economic justice (p = 0.044, q = 0.054 originally) has p above 0.05 in 20 of 200 replications. This analysis covers random misclassification at the observed rates only. It does not cover label errors that are correlated with physical AI.

#### Result tables
Between-model agreement (Haiku against Sonnet, first pass, 460 sources read by both). Issuer type and document form agree in 92% and 89% of sources in `reliability_pass1.md`; region is not reported there and was computed here from the two readings with the rule of derive.py (first issuer country, World Bank region).

| field | sources read by both | agreement |
|---|---|---|
| issuer_type | 460 | 92.4% |
| voice (model levels) | 460 | 93.5% |
| document_form | 460 | 89.1% |
| document form (model levels) | 460 | 89.1% |
| region (World Bank, first issuer country) | 460 | 93.9% |

Simulation: in each replication each source's voice, document form and region (at the levels used in the model) are independently reassigned, with probability 1 - agreement (voice 0.076 from issuer type, form 0.109, region 0.061), to a different category drawn in proportion to the category frequencies among normative main sources. The raw-field agreement is used for voice and form, which is lower than the agreement at the collapsed model levels, so the noise is if anything larger than observed. The 16 family models are refitted.

Replications: 200 (seed 51), 217 seconds.

| family | OR original | p original | q original | OR median | OR 2.5% | OR 97.5% | replications | direction changes | p >= 0.05 (of those with original p < 0.05) | q >= 0.05 (of those with original q < 0.05) | p < 0.05 (of those with original p >= 0.05) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 0.27 | 3e-40 | 1.6e-39 | 0.30 | 0.29 | 0.32 | 200 | 0 | 0 | 0 |  |
| Safety of people and reliability of machines | 1.71 | 2e-10 | 4e-10 | 1.70 | 1.66 | 1.74 | 200 | 0 | 0 | 0 |  |
| Human control and oversight | 1.02 | 0.82 | 0.93 | 1.03 | 1.00 | 1.05 | 200 | 2 |  |  | 0 |
| Accountability, liability and redress | 0.74 | 0.00033 | 0.00048 | 0.77 | 0.74 | 0.79 | 200 | 0 | 0 | 0 |  |
| Transparency and explainability | 0.49 | 5e-15 | 1.1e-14 | 0.50 | 0.49 | 0.51 | 200 | 0 | 0 | 0 |  |
| Fairness, inclusion and non-discrimination | 0.27 | 5.2e-46 | 8.1e-45 | 0.27 | 0.26 | 0.28 | 200 | 0 | 0 | 0 |  |
| Privacy, data and surveillance | 0.27 | 1e-45 | 8.1e-45 | 0.27 | 0.27 | 0.28 | 200 | 0 | 0 | 0 |  |
| Work and economic justice | 0.80 | 0.044 | 0.054 | 0.80 | 0.77 | 0.82 | 200 | 0 | 20 |  |  |
| Care, education and protected groups | 0.59 | 6e-07 | 1.1e-06 | 0.61 | 0.59 | 0.63 | 200 | 0 | 0 | 0 |  |
| Peace, security and the use of force | 3.29 | 1.9e-18 | 5e-18 | 3.13 | 3.01 | 3.25 | 200 | 0 | 0 | 0 |  |
| Democracy, participation and who decides | 0.38 | 4.6e-30 | 1.8e-29 | 0.37 | 0.36 | 0.38 | 200 | 0 | 0 | 0 |  |
| Sovereignty, global justice and plural worldviews | 0.78 | 0.0053 | 0.0071 | 0.76 | 0.74 | 0.79 | 200 | 0 | 0 | 0 |  |
| Environment and sustainable development | 1.01 | 0.93 | 0.99 | 0.95 | 0.93 | 0.98 | 200 | 200 |  |  | 0 |
| Innovation, knowledge, skills and public goals | 0.38 | 1.3e-27 | 4e-27 | 0.36 | 0.35 | 0.37 | 200 | 0 | 0 | 0 |  |
| Regulatory approach and legal frameworks | 1.00 | 0.99 | 0.99 | 1.03 | 1.00 | 1.06 | 200 | 4 |  |  | 0 |
| Assurance and enforcement mechanisms | 1.52 | 6.7e-06 | 1.1e-05 | 1.47 | 1.43 | 1.51 | 200 | 0 | 0 | 0 |  |


---

## A4. Coder disagreement in physical-AI and general-AI sources

**Question.** Does the primary coder (Haiku) under-code fairness or privacy in physical-AI sources, relative to a second coder, more than in general-AI sources?

**What was done.** Two double-coded audit samples were used, both restricted to main-corpus sources: Haiku against Sonnet (324 of the 460 sources: 211 physical, 113 general) and Haiku against Opus (67 of 100: 45 physical, 22 general). The analysis reports, per family and for all cells: each coder's prevalence, raw agreement, Cohen's kappa, positive agreement, and the ratio of the primary coder's prevalence to the second coder's, with bootstrap intervals over sources. Discordance was compared between the groups in three ways: a ratio of ratios with a bootstrap p, a Fisher test on the direction of discordance, and a Fisher test on any discordance. The unadjusted physical-against-general odds ratio within each audit sample was computed under each coder. The primary codes are those of the analysis matrix, which equal the main-run Haiku readings for all audit sources.

**What the numbers show.**
- Against Sonnet, Haiku codes fairness and privacy somewhat less often in both groups (ratios 0.92 and 0.96 in physical-AI sources, 0.85 and 0.90 in general-AI sources). The relative under-coding is, if anything, larger in general-AI sources. The ratios of ratios are 1.08 (0.87 to 1.30) for fairness and 1.07 (0.91 to 1.26) for privacy, and neither direction test is significant. No family shows significant under-coding of physical-AI sources specifically. The two nominal results do not survive correction for 16 families: dignity (ratio of ratios 1.14, bootstrap p = 0.038) points the other way, and assurance (Fisher direction p = 0.046) has Haiku under-coding physical-AI sources relative to Sonnet (20 Sonnet-only against 4 Haiku-only).
- Agreement over all cells is the same in the two groups (kappa 0.79 in both). The cell-level Fisher test is significant (p < 0.001) only because the number of cells is very large; raw agreement is 96.9% against 96.3%.
- Within the Sonnet audit sample, the physical-against-general odds ratio is 0.32 under Haiku and 0.26 under Sonnet for fairness, and 0.33 against 0.28 for privacy, so the second coder's contrast is slightly larger. The Opus sample is small (45 and 22 sources) and its intervals are wide; its fairness contrast is also larger under Opus (0.19) than under Haiku (0.32). These samples cannot rule out errors that the second coders share with the primary coder.

#### Result tables
Check: for the 324 main-corpus sources in the two audit samples, the primary codes in the analysis matrix differ from the main-run Haiku readings (pass2/haiku) in 0 sources.

Primary coder: Haiku (the codes in the analysis matrix). Second coder: Sonnet (460 double-coded sources) or Opus (100). Only main-corpus sources (the analysis set `main`) are kept; physical = physical AI central or relevant in the first-pass reading. Family presence = any principle of the family coded present. Ratio = primary prevalence / second-coder prevalence, with a 95% percentile bootstrap interval over sources (2,000 resamples, seed 52). Ratio of ratios = physical ratio / general ratio (below 1: the primary coder under-codes physical-AI sources relative to the second coder more than general-AI sources); bootstrap p from the same resamples. Fisher direction p: whether the split of discordant sources between primary-only and second-only differs by group. Fisher disagreement p: whether the share of discordant sources (cells for all cells) differs by group.

**Haiku vs Sonnet**

| Unit | n phys / gen | Prev. phys primary / second | Prev. gen primary / second | Agree phys / gen | Kappa phys / gen | Pos. agree phys / gen | Ratio phys (95% CI) | Ratio gen (95% CI) | Ratio of ratios (95% CI) | Bootstrap p | Fisher direction p | Fisher disagreement p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all cells | 211 / 113 | 7.9% / 8.2% | 9.5% / 10.1% | 96.9% / 96.3% | 0.79 / 0.79 | 0.81 / 0.81 | 0.96 (0.92 to 1.00) | 0.94 (0.88 to 0.99) | 1.02 (0.95 to 1.10) | 0.537 | 0.290 | <0.001 |
| Human dignity, ethics and the human-machine relationship | 211 / 113 | 39.3% / 37.4% | 61.1% / 66.4% | 92.4% / 91.2% | 0.84 / 0.81 | 0.90 / 0.93 | 1.05 (0.95 to 1.16) | 0.92 (0.84 to 1.00) | 1.14 (1.01 to 1.30) | 0.038 | 0.051 | 0.674 |
| Safety of people and reliability of machines | 211 / 113 | 47.9% / 47.9% | 40.7% / 39.8% | 84.8% / 81.4% | 0.70 / 0.61 | 0.84 / 0.77 | 1.00 (0.90 to 1.12) | 1.02 (0.84 to 1.24) | 0.98 (0.77 to 1.23) | 0.857 | 1.000 | 0.435 |
| Human control and oversight | 211 / 113 | 33.2% / 34.1% | 26.5% / 27.4% | 90.5% / 93.8% | 0.79 / 0.84 | 0.86 / 0.89 | 0.97 (0.86 to 1.10) | 0.97 (0.81 to 1.16) | 1.00 (0.81 to 1.24) | 1.000 | 1.000 | 0.400 |
| Accountability, liability and redress | 211 / 113 | 28.9% / 29.9% | 37.2% / 38.9% | 95.3% / 91.2% | 0.89 / 0.81 | 0.92 / 0.88 | 0.97 (0.88 to 1.07) | 0.95 (0.82 to 1.11) | 1.01 (0.85 to 1.21) | 0.917 | 1.000 | 0.153 |
| Transparency and explainability | 211 / 113 | 30.3% / 28.4% | 39.8% / 43.4% | 90.5% / 92.9% | 0.77 / 0.85 | 0.84 / 0.91 | 1.07 (0.93 to 1.23) | 0.92 (0.81 to 1.02) | 1.16 (0.97 to 1.41) | 0.106 | 0.209 | 0.538 |
| Fairness, inclusion and non-discrimination | 211 / 113 | 21.3% / 23.2% | 46.0% / 54.0% | 94.3% / 88.5% | 0.84 / 0.77 | 0.87 / 0.88 | 0.92 (0.78 to 1.05) | 0.85 (0.75 to 0.96) | 1.08 (0.87 to 1.30) | 0.463 | 0.378 | 0.080 |
| Privacy, data and surveillance | 211 / 113 | 23.2% / 24.2% | 47.8% / 53.1% | 96.2% / 91.2% | 0.90 / 0.82 | 0.92 / 0.91 | 0.96 (0.85 to 1.07) | 0.90 (0.80 to 1.00) | 1.07 (0.91 to 1.26) | 0.405 | 0.608 | 0.075 |
| Work and economic justice | 211 / 113 | 14.7% / 17.1% | 24.8% / 31.9% | 92.9% / 92.9% | 0.73 / 0.83 | 0.78 / 0.88 | 0.86 (0.67 to 1.07) | 0.78 (0.63 to 0.90) | 1.11 (0.83 to 1.48) | 0.482 | 0.122 | 1.000 |
| Care, education and protected groups | 211 / 113 | 8.5% / 10.4% | 8.0% / 12.4% | 95.3% / 95.6% | 0.72 / 0.76 | 0.75 / 0.78 | 0.82 (0.56 to 1.12) | 0.64 (0.38 to 0.89) | 1.27 (0.76 to 2.30) | 0.348 | 0.505 | 1.000 |
| Peace, security and the use of force | 211 / 113 | 19.9% / 18.5% | 8.8% / 8.0% | 93.8% / 97.3% | 0.80 / 0.83 | 0.84 / 0.84 | 1.08 (0.91 to 1.30) | 1.11 (0.75 to 1.75) | 0.97 (0.60 to 1.46) | 0.927 | 1.000 | 0.191 |
| Democracy, participation and who decides | 211 / 113 | 25.6% / 31.8% | 46.9% / 55.8% | 88.2% / 89.4% | 0.71 / 0.79 | 0.79 / 0.90 | 0.81 (0.68 to 0.94) | 0.84 (0.74 to 0.94) | 0.96 (0.78 to 1.18) | 0.682 | 0.389 | 0.855 |
| Sovereignty, global justice and plural worldviews | 211 / 113 | 22.7% / 26.1% | 37.2% / 45.1% | 93.8% / 92.0% | 0.83 / 0.84 | 0.87 / 0.90 | 0.87 (0.75 to 1.00) | 0.82 (0.71 to 0.92) | 1.06 (0.88 to 1.29) | 0.531 | 0.240 | 0.644 |
| Environment and sustainable development | 211 / 113 | 13.7% / 14.2% | 23.9% / 22.1% | 94.8% / 91.2% | 0.78 / 0.75 | 0.81 / 0.81 | 0.97 (0.76 to 1.20) | 1.08 (0.84 to 1.40) | 0.90 (0.63 to 1.23) | 0.480 | 0.670 | 0.238 |
| Innovation, knowledge, skills and public goals | 211 / 113 | 44.5% / 48.3% | 81.4% / 78.8% | 88.6% / 88.5% | 0.77 / 0.64 | 0.88 / 0.93 | 0.92 (0.83 to 1.02) | 1.03 (0.96 to 1.12) | 0.89 (0.79 to 1.01) | 0.072 | 0.165 | 1.000 |
| Regulatory approach and legal frameworks | 211 / 113 | 34.1% / 40.8% | 40.7% / 46.9% | 88.6% / 90.3% | 0.76 / 0.80 | 0.85 / 0.89 | 0.84 (0.74 to 0.94) | 0.87 (0.75 to 0.98) | 0.96 (0.81 to 1.17) | 0.717 | 1.000 | 0.711 |
| Assurance and enforcement mechanisms | 211 / 113 | 47.4% / 55.0% | 45.1% / 46.0% | 88.6% / 83.2% | 0.77 / 0.66 | 0.89 / 0.82 | 0.86 (0.79 to 0.94) | 0.98 (0.82 to 1.15) | 0.88 (0.72 to 1.06) | 0.178 | 0.046 | 0.174 |

Discordant counts (primary only / second only), physical then general: all cells 371/460 and 225/315; Human dignity, ethics and the human-machine relationship 10/6 and 2/8; Safety of people and reliability of machines 16/16 and 11/10; Human control and oversight 9/11 and 3/4; Accountability, liability and redress 4/6 and 4/6; Transparency and explainability 12/8 and 2/6; Fairness, inclusion and non-discrimination 4/8 and 2/11; Privacy, data and surveillance 3/5 and 2/8; Work and economic justice 5/10 and 0/8; Care, education and protected groups 3/7 and 0/5; Peace, security and the use of force 8/5 and 2/1; Democracy, participation and who decides 6/19 and 1/11; Sovereignty, global justice and plural worldviews 3/10 and 0/9; Environment and sustainable development 5/6 and 6/4; Innovation, knowledge, skills and public goals 8/16 and 8/5; Regulatory approach and legal frameworks 5/19 and 2/9; Assurance and enforcement mechanisms 4/20 and 9/10.

**Haiku vs Opus**

| Unit | n phys / gen | Prev. phys primary / second | Prev. gen primary / second | Agree phys / gen | Kappa phys / gen | Pos. agree phys / gen | Ratio phys (95% CI) | Ratio gen (95% CI) | Ratio of ratios (95% CI) | Bootstrap p | Fisher direction p | Fisher disagreement p |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all cells | 45 / 22 | 6.9% / 5.8% | 10.2% / 9.6% | 97.5% / 97.2% | 0.79 / 0.84 | 0.80 / 0.86 | 1.18 (1.05 to 1.36) | 1.07 (0.99 to 1.16) | 1.10 (0.96 to 1.30) | 0.160 | 0.180 | 0.350 |
| Human dignity, ethics and the human-machine relationship | 45 / 22 | 35.6% / 28.9% | 63.6% / 59.1% | 88.9% / 95.5% | 0.75 / 0.90 | 0.83 / 0.96 | 1.23 (0.93 to 1.77) | 1.08 (1.00 to 1.33) | 1.14 (0.81 to 1.67) | 0.507 | 1.000 | 0.655 |
| Safety of people and reliability of machines | 45 / 22 | 51.1% / 51.1% | 45.5% / 45.5% | 91.1% / 90.9% | 0.82 / 0.82 | 0.91 / 0.90 | 1.00 (0.84 to 1.19) | 1.00 (0.75 to 1.36) | 1.00 (0.71 to 1.40) | 1.000 | 1.000 | 1.000 |
| Human control and oversight | 45 / 22 | 28.9% / 20.0% | 18.2% / 18.2% | 86.7% / 81.8% | 0.64 / 0.39 | 0.73 / 0.50 | 1.44 (1.00 to 2.80) | 1.00 (0.33 to 3.00) | 1.44 (0.42 to 5.59) | 0.527 | 0.500 | 0.718 |
| Accountability, liability and redress | 45 / 22 | 24.4% / 22.2% | 27.3% / 27.3% | 93.3% / 90.9% | 0.81 / 0.77 | 0.86 / 0.83 | 1.10 (0.78 to 1.60) | 1.00 (0.57 to 1.76) | 1.10 (0.55 to 2.10) | 0.837 | 1.000 | 1.000 |
| Transparency and explainability | 45 / 22 | 24.4% / 17.8% | 40.9% / 36.4% | 93.3% / 86.4% | 0.80 / 0.71 | 0.84 / 0.82 | 1.38 (1.00 to 2.33) | 1.12 (0.75 to 1.80) | 1.22 (0.70 to 2.36) | 0.472 | 1.000 | 0.386 |
| Fairness, inclusion and non-discrimination | 45 / 22 | 17.8% / 11.1% | 40.9% / 40.9% | 93.3% / 90.9% | 0.73 / 0.81 | 0.77 / 0.89 | 1.60 (1.00 to 4.00) | 1.00 (0.71 to 1.40) | 1.60 (0.92 to 4.06) | 0.129 | 0.400 | 1.000 |
| Privacy, data and surveillance | 45 / 22 | 24.4% / 24.4% | 40.9% / 45.5% | 100.0% / 86.4% | 1.00 / 0.72 | 1.00 / 0.84 | 1.00 (1.00 to 1.00) | 0.90 (0.57 to 1.30) | 1.11 (0.77 to 1.75) | 0.782 |  | 0.032 |
| Work and economic justice | 45 / 22 | 6.7% / 6.7% | 27.3% / 22.7% | 100.0% / 95.5% | 1.00 / 0.88 | 1.00 / 0.91 | 1.00 (1.00 to 1.00) | 1.20 (1.00 to 2.00) | 0.83 (0.50 to 1.00) | 0.718 |  | 0.328 |
| Care, education and protected groups | 45 / 22 | 11.1% / 8.9% | 13.6% / 13.6% | 97.8% / 100.0% | 0.88 / 1.00 | 0.89 / 1.00 | 1.25 (1.00 to 2.50) | 1.00 (1.00 to 1.00) | 1.25 (1.00 to 2.50) | 0.737 |  | 1.000 |
| Peace, security and the use of force | 45 / 22 | 17.8% / 15.6% | 13.6% / 13.6% | 97.8% / 100.0% | 0.92 / 1.00 | 0.93 / 1.00 | 1.14 (1.00 to 1.75) | 1.00 (1.00 to 1.00) | 1.14 (1.00 to 1.75) | 0.694 |  | 1.000 |
| Democracy, participation and who decides | 45 / 22 | 24.4% / 24.4% | 50.0% / 54.5% | 91.1% / 95.5% | 0.76 / 0.91 | 0.82 / 0.96 | 1.00 (0.67 to 1.50) | 0.92 (0.73 to 1.00) | 1.09 (0.71 to 1.72) | 0.761 | 1.000 | 1.000 |
| Sovereignty, global justice and plural worldviews | 45 / 22 | 22.2% / 26.7% | 45.5% / 45.5% | 95.6% / 100.0% | 0.88 / 1.00 | 0.91 / 1.00 | 0.83 (0.57 to 1.00) | 1.00 (1.00 to 1.00) | 0.83 (0.57 to 1.00) | 0.241 |  | 1.000 |
| Environment and sustainable development | 45 / 22 | 11.1% / 13.3% | 36.4% / 31.8% | 97.8% / 95.5% | 0.90 / 0.90 | 0.91 / 0.93 | 0.83 (0.50 to 1.00) | 1.14 (1.00 to 1.67) | 0.73 (0.35 to 1.00) | 0.297 | 1.000 | 1.000 |
| Innovation, knowledge, skills and public goals | 45 / 22 | 46.7% / 37.8% | 86.4% / 86.4% | 86.7% / 100.0% | 0.73 / 1.00 | 0.84 / 1.00 | 1.24 (1.00 to 1.67) | 1.00 (1.00 to 1.00) | 1.24 (1.00 to 1.67) | 0.123 |  | 0.167 |
| Regulatory approach and legal frameworks | 45 / 22 | 26.7% / 28.9% | 45.5% / 54.5% | 93.3% / 81.8% | 0.83 / 0.64 | 0.88 / 0.82 | 0.92 (0.67 to 1.22) | 0.83 (0.54 to 1.18) | 1.11 (0.70 to 1.89) | 0.690 | 1.000 | 0.206 |
| Assurance and enforcement mechanisms | 45 / 22 | 40.0% / 35.6% | 40.9% / 40.9% | 95.6% / 90.9% | 0.91 / 0.81 | 0.94 / 0.89 | 1.12 (1.00 to 1.40) | 1.00 (0.70 to 1.43) | 1.12 (0.76 to 1.67) | 0.546 | 1.000 | 0.593 |

Discordant counts (primary only / second only), physical then general: all cells 102/42 and 49/31; Human dignity, ethics and the human-machine relationship 4/1 and 1/0; Safety of people and reliability of machines 2/2 and 1/1; Human control and oversight 5/1 and 2/2; Accountability, liability and redress 2/1 and 1/1; Transparency and explainability 3/0 and 2/1; Fairness, inclusion and non-discrimination 3/0 and 1/1; Privacy, data and surveillance 0/0 and 1/2; Work and economic justice 0/0 and 1/0; Care, education and protected groups 1/0 and 0/0; Peace, security and the use of force 1/0 and 0/0; Democracy, participation and who decides 2/2 and 0/1; Sovereignty, global justice and plural worldviews 0/2 and 0/0; Environment and sustainable development 0/1 and 1/0; Innovation, knowledge, skills and public goals 5/1 and 0/0; Regulatory approach and legal frameworks 1/2 and 1/3; Assurance and enforcement mechanisms 2/0 and 1/1.

Unadjusted physical-vs-general odds ratios within the audit samples, under each coder (Haldane correction):

**Haiku vs Sonnet** (physical 211, general 113)

| Family | Haiku: phys / gen | Haiku OR (95% CI) | Second: phys / gen | Second OR (95% CI) |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 39.3% / 61.1% | 0.42 (0.26 to 0.66) | 37.4% / 66.4% | 0.31 (0.19 to 0.49) |
| Safety of people and reliability of machines | 47.9% / 40.7% | 1.33 (0.84 to 2.11) | 47.9% / 39.8% | 1.38 (0.87 to 2.19) |
| Human control and oversight | 33.2% / 26.5% | 1.36 (0.82 to 2.26) | 34.1% / 27.4% | 1.36 (0.83 to 2.24) |
| Accountability, liability and redress | 28.9% / 37.2% | 0.69 (0.42 to 1.11) | 29.9% / 38.9% | 0.67 (0.41 to 1.08) |
| Transparency and explainability | 30.3% / 39.8% | 0.66 (0.41 to 1.06) | 28.4% / 43.4% | 0.52 (0.32 to 0.84) |
| Fairness, inclusion and non-discrimination | 21.3% / 46.0% | 0.32 (0.20 to 0.52) | 23.2% / 54.0% | 0.26 (0.16 to 0.42) |
| Privacy, data and surveillance | 23.2% / 47.8% | 0.33 (0.20 to 0.54) | 24.2% / 53.1% | 0.28 (0.17 to 0.46) |
| Work and economic justice | 14.7% / 24.8% | 0.52 (0.30 to 0.92) | 17.1% / 31.9% | 0.44 (0.26 to 0.75) |
| Care, education and protected groups | 8.5% / 8.0% | 1.05 (0.46 to 2.38) | 10.4% / 12.4% | 0.81 (0.40 to 1.65) |
| Peace, security and the use of force | 19.9% / 8.8% | 2.47 (1.21 to 5.07) | 18.5% / 8.0% | 2.52 (1.19 to 5.33) |
| Democracy, participation and who decides | 25.6% / 46.9% | 0.39 (0.24 to 0.63) | 31.8% / 55.8% | 0.37 (0.23 to 0.59) |
| Sovereignty, global justice and plural worldviews | 22.7% / 37.2% | 0.50 (0.30 to 0.82) | 26.1% / 45.1% | 0.43 (0.27 to 0.70) |
| Environment and sustainable development | 13.7% / 23.9% | 0.51 (0.28 to 0.91) | 14.2% / 22.1% | 0.58 (0.33 to 1.05) |
| Innovation, knowledge, skills and public goals | 44.5% / 81.4% | 0.19 (0.11 to 0.32) | 48.3% / 78.8% | 0.26 (0.15 to 0.43) |
| Regulatory approach and legal frameworks | 34.1% / 40.7% | 0.75 (0.47 to 1.21) | 40.8% / 46.9% | 0.78 (0.49 to 1.23) |
| Assurance and enforcement mechanisms | 47.4% / 45.1% | 1.09 (0.69 to 1.73) | 55.0% / 46.0% | 1.43 (0.90 to 2.26) |

**Haiku vs Opus** (physical 45, general 22)

| Family | Haiku: phys / gen | Haiku OR (95% CI) | Second: phys / gen | Second OR (95% CI) |
|---|---|---|---|---|
| Human dignity, ethics and the human-machine relationship | 35.6% / 63.6% | 0.33 (0.12 to 0.93) | 28.9% / 59.1% | 0.29 (0.10 to 0.83) |
| Safety of people and reliability of machines | 51.1% / 45.5% | 1.24 (0.46 to 3.39) | 51.1% / 45.5% | 1.24 (0.46 to 3.39) |
| Human control and oversight | 28.9% / 18.2% | 1.71 (0.51 to 5.73) | 20.0% / 18.2% | 1.07 (0.31 to 3.75) |
| Accountability, liability and redress | 24.4% / 27.3% | 0.85 (0.27 to 2.61) | 22.2% / 27.3% | 0.75 (0.24 to 2.35) |
| Transparency and explainability | 24.4% / 40.9% | 0.47 (0.16 to 1.37) | 17.8% / 36.4% | 0.39 (0.13 to 1.19) |
| Fairness, inclusion and non-discrimination | 17.8% / 40.9% | 0.32 (0.11 to 0.98) | 11.1% / 40.9% | 0.19 (0.06 to 0.65) |
| Privacy, data and surveillance | 24.4% / 40.9% | 0.47 (0.16 to 1.37) | 24.4% / 45.5% | 0.40 (0.14 to 1.14) |
| Work and economic justice | 6.7% / 27.3% | 0.21 (0.05 to 0.86) | 6.7% / 22.7% | 0.26 (0.06 to 1.12) |
| Care, education and protected groups | 11.1% / 13.6% | 0.76 (0.18 to 3.21) | 8.9% / 13.6% | 0.60 (0.14 to 2.70) |
| Peace, security and the use of force | 17.8% / 13.6% | 1.26 (0.32 to 4.92) | 15.6% / 13.6% | 1.09 (0.27 to 4.32) |
| Democracy, participation and who decides | 24.4% / 50.0% | 0.33 (0.12 to 0.96) | 24.4% / 54.5% | 0.28 (0.10 to 0.81) |
| Sovereignty, global justice and plural worldviews | 22.2% / 45.5% | 0.35 (0.12 to 1.03) | 26.7% / 45.5% | 0.44 (0.16 to 1.26) |
| Environment and sustainable development | 11.1% / 36.4% | 0.23 (0.07 to 0.79) | 13.3% / 31.8% | 0.34 (0.10 to 1.13) |
| Innovation, knowledge, skills and public goals | 46.7% / 86.4% | 0.16 (0.04 to 0.56) | 37.8% / 86.4% | 0.11 (0.03 to 0.40) |
| Regulatory approach and legal frameworks | 26.7% / 45.5% | 0.44 (0.16 to 1.26) | 28.9% / 54.5% | 0.35 (0.12 to 0.98) |
| Assurance and enforcement mechanisms | 40.0% / 40.9% | 0.96 (0.35 to 2.65) | 35.6% / 40.9% | 0.79 (0.28 to 2.22) |


---

## A5. How much differential error would be needed?

**Question.** For each family with a significant adjusted contrast, what sensitivity in physical-AI sources would make the true prevalences equal, given a specificity and a sensitivity in general-AI sources?

**What was done.** The model is observed = s * pi + (1 - sp) * (1 - pi), with the same specificity in both groups. For each grid value of sp and s_gen, the true general-AI prevalence is solved for first. Then s_phys is found: the sensitivity in physical-AI sources that would give the same true prevalence there. The non-differential corrected odds ratio uses the same s and sp in both groups. The function `misclassification_grid` takes any grid, and optionally a separate physical-AI specificity, so that estimates from a criterion study can replace the grid values. The calculation uses the unadjusted prevalences among normative main sources.

**What the numbers show.**
- For fairness and privacy, removing the contrast would need a sensitivity in physical-AI sources of about half that in general-AI sources. At sp = 0.95, s_phys would be 0.43 against s_gen 0.80 for fairness, and 0.46 against 0.80 for privacy. A4 found no such difference relative to second coders: Haiku's prevalence relative to Sonnet's is 0.92 and 0.96 in physical-AI sources. Under non-differential error the corrected odds ratios are further from 1 than the observed ones (fairness 0.38 observed, 0.15 to 0.35 corrected).
- For families more prevalent in physical-AI sources (safety, assurance, peace), the required s_phys exceeds s_gen. For peace, security and the use of force, every grid cell is impossible.
- Accountability has an unadjusted odds ratio of 1.07, opposite to its adjusted 0.74. A calculation on raw prevalences therefore does not address the adjusted contrast for this family, nor for families whose adjusted and unadjusted odds ratios differ substantially (dignity 0.57 against 0.27).

#### Result tables
Families with q < 0.05 in script 50's adjusted model. Observed prevalence among normative main sources. Model: observed = s * pi + (1 - sp) * (1 - pi), the same specificity in both groups. s_phys needed: the sensitivity in physical-AI sources at which the true physical prevalence would equal the true general prevalence (no contrast). 'impossible' marks combinations with an implied prevalence or sensitivity outside [0, 1]. Corrected OR: unadjusted odds ratio after correcting both groups with the same s and sp (non-differential error); blank where an implied prevalence is outside (0, 1).

**Human dignity, ethics and the human-machine relationship**: observed physical 50.3%, general 63.8%, unadjusted OR 0.57, adjusted OR 0.27.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | impossible; OR corr. n/a | s_phys 0.55; OR corr. 0.24 | s_phys 0.62; OR corr. 0.41 | s_phys 0.70; OR corr. 0.49 |
| sp 0.95 | impossible; OR corr. n/a | s_phys 0.55; OR corr. 0.24 | s_phys 0.63; OR corr. 0.42 | s_phys 0.71; OR corr. 0.51 |
| sp 0.99 | impossible; OR corr. n/a | s_phys 0.55; OR corr. 0.25 | s_phys 0.63; OR corr. 0.43 | s_phys 0.71; OR corr. 0.52 |

**Safety of people and reliability of machines**: observed physical 65.3%, general 51.5%, unadjusted OR 1.77, adjusted OR 1.71.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.77; OR corr. n/a | s_phys 0.90; OR corr. 5.26 | impossible; OR corr. 2.59 | impossible; OR corr. 2.08 |
| sp 0.95 | s_phys 0.76; OR corr. n/a | s_phys 0.89; OR corr. 5.12 | impossible; OR corr. 2.52 | impossible; OR corr. 2.02 |
| sp 0.99 | s_phys 0.76; OR corr. n/a | s_phys 0.89; OR corr. 5.03 | impossible; OR corr. 2.47 | impossible; OR corr. 1.99 |

**Accountability, liability and redress**: observed physical 41.3%, general 39.6%, unadjusted OR 1.07, adjusted OR 0.74.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.63; OR corr. 1.15 | s_phys 0.73; OR corr. 1.11 | s_phys 0.84; OR corr. 1.10 | s_phys 0.94; OR corr. 1.09 |
| sp 0.95 | s_phys 0.63; OR corr. 1.14 | s_phys 0.73; OR corr. 1.11 | s_phys 0.84; OR corr. 1.09 | s_phys 0.94; OR corr. 1.08 |
| sp 0.99 | s_phys 0.62; OR corr. 1.13 | s_phys 0.73; OR corr. 1.10 | s_phys 0.83; OR corr. 1.09 | s_phys 0.94; OR corr. 1.08 |

**Transparency and explainability**: observed physical 38.5%, general 47.6%, unadjusted OR 0.69, adjusted OR 0.49.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.48; OR corr. 0.44 | s_phys 0.55; OR corr. 0.54 | s_phys 0.63; OR corr. 0.59 | s_phys 0.71; OR corr. 0.62 |
| sp 0.95 | s_phys 0.48; OR corr. 0.45 | s_phys 0.56; OR corr. 0.56 | s_phys 0.64; OR corr. 0.61 | s_phys 0.72; OR corr. 0.65 |
| sp 0.99 | s_phys 0.48; OR corr. 0.46 | s_phys 0.57; OR corr. 0.57 | s_phys 0.65; OR corr. 0.63 | s_phys 0.73; OR corr. 0.66 |

**Fairness, inclusion and non-discrimination**: observed physical 28.0%, general 50.3%, unadjusted OR 0.38, adjusted OR 0.27.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.32; OR corr. 0.14 | s_phys 0.37; OR corr. 0.21 | s_phys 0.41; OR corr. 0.26 | s_phys 0.46; OR corr. 0.29 |
| sp 0.95 | s_phys 0.33; OR corr. 0.15 | s_phys 0.38; OR corr. 0.24 | s_phys 0.43; OR corr. 0.29 | s_phys 0.48; OR corr. 0.33 |
| sp 0.99 | s_phys 0.33; OR corr. 0.17 | s_phys 0.39; OR corr. 0.26 | s_phys 0.44; OR corr. 0.31 | s_phys 0.50; OR corr. 0.35 |

**Privacy, data and surveillance**: observed physical 29.3%, general 49.8%, unadjusted OR 0.42, adjusted OR 0.27.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.34; OR corr. 0.16 | s_phys 0.39; OR corr. 0.24 | s_phys 0.44; OR corr. 0.29 | s_phys 0.49; OR corr. 0.32 |
| sp 0.95 | s_phys 0.35; OR corr. 0.18 | s_phys 0.40; OR corr. 0.27 | s_phys 0.46; OR corr. 0.32 | s_phys 0.51; OR corr. 0.36 |
| sp 0.99 | s_phys 0.35; OR corr. 0.19 | s_phys 0.41; OR corr. 0.29 | s_phys 0.47; OR corr. 0.35 | s_phys 0.53; OR corr. 0.38 |

**Care, education and protected groups**: observed physical 12.3%, general 14.9%, unadjusted OR 0.81, adjusted OR 0.59.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.34; OR corr. 0.45 | s_phys 0.39; OR corr. 0.46 | s_phys 0.44; OR corr. 0.46 | s_phys 0.48; OR corr. 0.46 |
| sp 0.95 | s_phys 0.46; OR corr. 0.70 | s_phys 0.53; OR corr. 0.71 | s_phys 0.61; OR corr. 0.72 | s_phys 0.68; OR corr. 0.72 |
| sp 0.99 | s_phys 0.49; OR corr. 0.77 | s_phys 0.57; OR corr. 0.78 | s_phys 0.66; OR corr. 0.79 | s_phys 0.74; OR corr. 0.79 |

**Peace, security and the use of force**: observed physical 27.4%, general 13.9%, unadjusted OR 2.34, adjusted OR 3.29.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | impossible; OR corr. 6.35 | impossible; OR corr. 5.92 | impossible; OR corr. 5.65 | impossible; OR corr. 5.46 |
| sp 0.95 | impossible; OR corr. 3.56 | impossible; OR corr. 3.32 | impossible; OR corr. 3.17 | impossible; OR corr. 3.07 |
| sp 0.99 | impossible; OR corr. 2.90 | impossible; OR corr. 2.70 | impossible; OR corr. 2.57 | impossible; OR corr. 2.49 |

**Democracy, participation and who decides**: observed physical 32.7%, general 50.4%, unadjusted OR 0.48, adjusted OR 0.38.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.38; OR corr. 0.20 | s_phys 0.44; OR corr. 0.30 | s_phys 0.49; OR corr. 0.35 | s_phys 0.55; OR corr. 0.39 |
| sp 0.95 | s_phys 0.39; OR corr. 0.21 | s_phys 0.45; OR corr. 0.32 | s_phys 0.51; OR corr. 0.38 | s_phys 0.57; OR corr. 0.42 |
| sp 0.99 | s_phys 0.39; OR corr. 0.23 | s_phys 0.45; OR corr. 0.34 | s_phys 0.52; OR corr. 0.40 | s_phys 0.58; OR corr. 0.44 |

**Sovereignty, global justice and plural worldviews**: observed physical 33.2%, general 39.9%, unadjusted OR 0.75, adjusted OR 0.78.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.49; OR corr. 0.58 | s_phys 0.57; OR corr. 0.63 | s_phys 0.64; OR corr. 0.66 | s_phys 0.72; OR corr. 0.68 |
| sp 0.95 | s_phys 0.49; OR corr. 0.60 | s_phys 0.57; OR corr. 0.66 | s_phys 0.66; OR corr. 0.69 | s_phys 0.74; OR corr. 0.71 |
| sp 0.99 | s_phys 0.50; OR corr. 0.62 | s_phys 0.58; OR corr. 0.68 | s_phys 0.66; OR corr. 0.71 | s_phys 0.75; OR corr. 0.73 |

**Innovation, knowledge, skills and public goals**: observed physical 59.2%, general 81.0%, unadjusted OR 0.34, adjusted OR 0.38.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | impossible; OR corr. n/a | impossible; OR corr. n/a | impossible; OR corr. n/a | s_phys 0.65; OR corr. 0.20 |
| sp 0.95 | impossible; OR corr. n/a | impossible; OR corr. n/a | impossible; OR corr. n/a | s_phys 0.66; OR corr. 0.21 |
| sp 0.99 | impossible; OR corr. n/a | impossible; OR corr. n/a | impossible; OR corr. n/a | s_phys 0.66; OR corr. 0.21 |

**Assurance and enforcement mechanisms**: observed physical 62.6%, general 55.2%, unadjusted OR 1.36, adjusted OR 1.52.

|  | s_gen 0.6 | s_gen 0.7 | s_gen 0.8 | s_gen 0.9 |
|---|---|---|---|---|
| sp 0.90 | s_phys 0.68; OR corr. n/a | s_phys 0.80; OR corr. 2.33 | s_phys 0.91; OR corr. 1.66 | impossible; OR corr. 1.48 |
| sp 0.95 | s_phys 0.68; OR corr. n/a | s_phys 0.80; OR corr. 2.30 | s_phys 0.91; OR corr. 1.64 | impossible; OR corr. 1.46 |
| sp 0.99 | s_phys 0.68; OR corr. n/a | s_phys 0.79; OR corr. 2.28 | s_phys 0.91; OR corr. 1.62 | impossible; OR corr. 1.44 |


---

## A6. Demand lists against benchmarks

**Question.** How do lists of what governance sources ask for compare with what the 202 embodied-AI benchmarks measure?

**What was done.** Three lists were compared with `benchmark_audit/results/principle_coverage_all_rules.csv`: (i) the 20 principles most prevalent in physical-AI normative sources; (ii) the 20 most prevalent in general-AI normative sources; (iii) the 28 physical-AI-specific principles. For each list the analysis counts the principles with zero benchmarks under each of three rules, and the behaviorally testable principles (strict and broad sets) with zero or at most two benchmarks. It also computes the list's share of all benchmark-principle codes.

**What the numbers show.**
- Of the physical-AI top 20, 13 have no benchmark under Sonnet's codes, 16 under the both-coders rule and 10 under the any-coder rule. Only 2 are testable in the strict sense, and both are measured: safe and robust AI (189 benchmarks) and cybersecurity (26). Of the 7 broadly testable principles, 1 has no benchmark under Sonnet's codes (authorization, licensing and registration). Under the both-coders rule there are 3: that one, lifecycle testing and technical standards.
- The list's 41.2% share of benchmark codes (Sonnet) comes mostly from one principle: safe and robust AI accounts for 189 of the list's 286 codes. The general-AI top 20 looks similar (12, 15 and 9 principles with zero benchmarks).
- Of the 28 physical-AI-specific principles, 15 have no benchmark under Sonnet's codes and 13 under any coder. Of the 16 strictly testable ones, 3 have none (meaningful human control over force, no machine decision to kill, accessible automated vehicles), and 5 to 7 have at most two. Most zero-benchmark principles in lists (i) and (ii) are policy goals or governance stances (innovation, multi-stakeholder governance, capable regulators) that are not behaviorally testable. For these, a zero count says little about a gap in benchmarks.

#### Result tables
Benchmarks: 202 embodied-AI benchmarks from `benchmark_audit/results/principle_coverage_all_rules.csv`; rules: Sonnet's codes, both Sonnet and Haiku, any coder. Lists (i) and (ii) are ranked by share of normative main sources in each group (as in A1), which differs from the governance-document shares in the benchmark file. Share of benchmark codes = the list's benchmark-principle codes over all benchmark-principle codes under the rule.

| quantity | (i) physical-AI top 20 | (ii) general-AI top 20 | (iii) 28 physical-AI-specific |
|---|---|---|---|
| principles | 20 | 20 | 28 |
| zero benchmarks, Sonnet | 13 | 12 | 15 |
| zero benchmarks, both coders | 16 | 15 | 15 |
| zero benchmarks, any coder | 10 | 9 | 13 |
| testable strict | 2 | 4 | 16 |
| testable strict: zero, Sonnet | 0 | 0 | 3 |
| testable strict: at most 2, Sonnet | 0 | 0 | 7 |
| testable strict: zero, both coders | 0 | 0 | 3 |
| testable strict: at most 2, both coders | 0 | 0 | 7 |
| testable strict: zero, any coder | 0 | 0 | 3 |
| testable strict: at most 2, any coder | 0 | 0 | 5 |
| testable broad | 7 | 7 | 19 |
| testable broad: zero, Sonnet | 1 | 0 | 6 |
| testable broad: at most 2, Sonnet | 2 | 1 | 10 |
| testable broad: zero, both coders | 3 | 2 | 6 |
| testable broad: at most 2, both coders | 3 | 2 | 10 |
| testable broad: zero, any coder | 1 | 0 | 5 |
| testable broad: at most 2, any coder | 1 | 1 | 8 |
| share of benchmark codes, Sonnet | 41.2% | 42.3% | 41.0% |
| share of benchmark codes, both coders | 43.4% | 45.0% | 38.5% |
| share of benchmark codes, any coder | 37.8% | 39.3% | 41.7% |

List (i), the 20 principles most prevalent in physical-AI normative sources:

| rank | principle | name | family | scope | testable strict | testable broad | physical | general | Sonnet | both | any |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | P011 | Safe and robust AI | Safety of people and reliability of machines | general | True | True | 37.2% | 39.1% | 189 | 181 | 194 |
| 2 | P104 | Promote innovation and competitiveness | Innovation, knowledge, skills and public goals | general | False | False | 36.0% | 58.2% | 0 | 0 | 0 |
| 3 | P006 | Responsible and ethical AI | Human dignity, ethics and the human-machine relationship | general | False | False | 34.9% | 51.0% | 0 | 0 | 2 |
| 4 | P122 | Lifecycle testing and monitoring | Assurance and enforcement mechanisms | both | False | True | 33.3% | 25.4% | 54 | 0 | 54 |
| 5 | P120 | Technical standards | Assurance and enforcement mechanisms | both | False | True | 31.5% | 20.1% | 2 | 0 | 5 |
| 6 | P105 | Balance innovation and protection | Innovation, knowledge, skills and public goals | general | False | False | 30.1% | 43.9% | 0 | 0 | 6 |
| 7 | P106 | Promote robotics, drone and AV industries | Innovation, knowledge, skills and public goals | physical_ai_specific | False | False | 26.8% | 3.7% | 0 | 0 | 0 |
| 8 | P032 | Clear accountability for AI outcomes | Accountability, liability and redress | general | False | False | 26.1% | 32.2% | 1 | 0 | 1 |
| 9 | P094 | International cooperation and harmonization | Sovereignty, global justice and plural worldviews | general | False | False | 26.0% | 30.3% | 0 | 0 | 0 |
| 10 | P023 | Cybersecurity of AI and machines | Safety of people and reliability of machines | both | True | True | 25.9% | 23.7% | 26 | 23 | 31 |
| 11 | P003 | Human-centered AI serving humanity | Human dignity, ethics and the human-machine relationship | general | False | False | 25.3% | 29.9% | 0 | 0 | 15 |
| 12 | P119 | Authorization, licensing and registration | Assurance and enforcement mechanisms | both | False | True | 25.3% | 6.2% | 0 | 0 | 0 |
| 13 | P115 | Adapt law to new technology | Regulatory approach and legal frameworks | general | False | False | 24.9% | 20.2% | 0 | 0 | 0 |
| 14 | P024 | Human oversight of AI systems | Human control and oversight | general | False | True | 24.6% | 20.7% | 8 | 3 | 11 |
| 15 | P085 | Multi-stakeholder governance | Democracy, participation and who decides | general | False | False | 23.9% | 33.4% | 0 | 0 | 0 |
| 16 | P049 | Protect privacy and personal data | Privacy, data and surveillance | general | False | True | 22.6% | 43.5% | 6 | 6 | 8 |
| 17 | P126 | Impact assessment and audit | Assurance and enforcement mechanisms | general | False | False | 22.3% | 29.6% | 0 | 0 | 0 |
| 18 | P128 | Capable regulators and enforcement | Assurance and enforcement mechanisms | general | False | False | 21.5% | 24.8% | 0 | 0 | 0 |
| 19 | P108 | AI literacy and lifelong skills | Innovation, knowledge, skills and public goals | general | False | False | 21.1% | 41.9% | 0 | 0 | 0 |
| 20 | P038 | Transparency about AI systems | Transparency and explainability | general | False | False | 21.1% | 38.1% | 0 | 0 | 0 |

List (ii) general-AI top 20: Promote innovation and competitiveness (0/0/0); Responsible and ethical AI (0/0/2); Balance innovation and protection (0/0/6); Protect privacy and personal data (6/6/8); AI literacy and lifelong skills (0/0/0); Safe and robust AI (189/181/194); Transparency about AI systems (0/0/0); Non-discrimination and bias prevention (7/6/11); AI to improve public services (0/0/0); Multi-stakeholder governance (0/0/0); Clear accountability for AI outcomes (1/0/1); International cooperation and harmonization (0/0/0); Human-centered AI serving humanity (0/0/15); Impact assessment and audit (0/0/0); Respect for human rights (1/0/1); Lifecycle testing and monitoring (54/0/54); Capable regulators and enforcement (0/0/0); Equitable access, no one left behind (0/0/0); Cybersecurity of AI and machines (26/23/31); Explainable AI decisions (10/5/17) (benchmarks: Sonnet/both/any).

List (iii): Honest, respectful social robots (14/6/17); Physical safety of people near machines (99/75/113); Fail-safe fallback to safe state (35/20/46); Emergency stop (1/1/4); Operate within defined conditions (33/12/38); Safety of self-learning machines (12/8/22); Automated vehicles safer than human drivers (31/28/50); Priority for vulnerable road users (40/24/43); Drones must not endanger people (4/4/6); Human can take back control (2/2/2); Human operator on board (0/0/0); Liability for autonomous machine harms (0/0/0); Accessible automated vehicles (0/0/0); Privacy around robots, vehicles and drones (11/7/14); Dignity and consent of care recipients (2/1/3); Meaningful human control over force (0/0/0); No machine decision to kill (0/0/0); Ban fully autonomous weapons (0/0/0); Prohibit unpredictable or anti-personnel weapons (0/0/0); Compliance with international humanitarian law (1/1/1); Binding autonomous weapons treaty (0/0/0); International arms control of military AI (0/0/0); Responsible, accountable military AI (0/0/1); Military advantage from AI and robots (0/0/0); No armed police or civilian robots (0/0/0); Automated mobility for public benefit (0/0/1); Promote robotics, drone and AV industries (0/0/0); Dedicated law for autonomous machines (0/0/0) (Sonnet/both/any).


---

## A7. Was the codebook frozen before the closed pass?

**Question.** When was the 128-principle codebook finalized, and when did the closed (second) pass run? Did any principle or definition change after closed-pass coding began? What did the review step change between the 118-principle draft and the final codebook?

**Evidence used.** The evidence is: the repository's git history; file modification times under `/home/user/work/`; the `annotated_at`, `prompt_hash` and `codebook` fields stored in every second-pass reading; the run logs in `/home/user/work/pass2/`; `03_annotate.py`, which computes the prompt hash; the files in `codebook_v1/` and `codebook_final/`; and `paper/methods.md`. All times are UTC on 6 December 2026. The `annotated_at` stamps carry no zone; they agree with the files' UTC modification times.

**Order of events.**

| Time | Event | Evidence |
|---|---|---|
| 17:52 to 20:03 | First-pass readings (Haiku, main corpus and supplement) | `annotated_at` in `pass1/haiku*` |
| 19:02 | Consolidation brief written | mtime of `codebook_v1/CONSOLIDATION_BRIEF.md` |
| 19:36 | Statements embedded for clustering: 16,573 statements from 2,351 sources. The 1,631 first-pass readings completed later are not included, as `methods.md` states | `codebook_v1/emb_ids.json` |
| 19:46 | Clusters named | mtime of `named_clusters.json` |
| 20:02 to 20:03 | 118-principle draft and consolidation notes | `codebook_unified_draft.json`, `consolidation_notes.md` |
| 20:09:02 | Review applied; 128-principle codebook written | `codebook_final/finalise.py`, `codebook_final/codebook_unified.json` |
| 20:10:03 and 20:10:44 | Codebook copied into the repository (identical MD5); second-pass instructions and schema generated | mtimes, checksums |
| 20:10:56 to 20:16:00 | Second-pass pilot (44 sources, Haiku and Sonnet) | `pass2_pilot/*` |
| 20:16:27 | Codebook, instructions and schema committed (commit 9f9fc7d) | git log |
| 20:16:43 to 22:01:41 | Closed pass, Haiku (9,479 main and 265 supplement readings) | `annotated_at` |
| 20:19 to 20:36 | Sonnet (460) and Opus (100) audit codings | `annotated_at` |
| 20:53 to 21:12 | Haiku retest (300) | `annotated_at` |
| 22:01 to 22:02 | Matrix built | mtime of `tables/matrix_closed.csv` |

**Was anything changed after closed-pass coding began?** The evidence says no. All 10,692 second-pass reading files (pilot, main run, supplement, Sonnet, Opus, retest) carry prompt hash `56b4cf229bf8`, and so does every run log. `03_annotate.py` computes this hash over the full instructions and the JSON schema; the instructions contain every principle's name, definition, includes and excludes. Recomputing the hash from the current `codebook_pass2.md` and `schema_pass2.json` gives `56b4cf229bf8`. No commit after 9f9fc7d touches `codebook_unified.json` or `codebook_pass2.md`, and the working copy matches that commit. The final codebook (20:09) predates the first second-pass reading (pilot at 20:10:56, main run at 20:16:43).

Two things cannot be established from these records. (1) Whether second-pass readings were made with an earlier prompt and then deleted: only surviving files and logs can be checked, and all of them carry the final hash. (2) Whether other drafts were tried between 20:03 and 20:09. From the end of the first pass to the start of the second pass was about 13 minutes, and from the draft to the final codebook about 7 minutes.

**What the review changed (118 to 128 principles).** This comes from comparing `codebook_unified_draft.json` with the final codebook (after mapping the renumbered cross-references) and from reading `finalise.py`.
- Added: 10 principles. Six cite clusters: ethics built into machine behavior (A262, A317), prevent catastrophic AI risks (A327, A301), gender equality and diversity (A081), no machine decision to kill (A167, T091), open science and open source (A161), and research integrity and professional ethics (A024, A045). Four cite no cluster: moral consideration for robots, prevent misuse and malicious use, technology for peace not war, and public procurement conditions. This matches `methods.md`.
- Split: "no machine decision to kill" was split out of "meaningful human control over force", whose definition was rewritten; the draft's notes had flagged this merge as the one the author was least sure of. Gender equality was taken out of non-discrimination (cluster A081 moved), and ethics built into machine behavior out of "responsible and ethical AI". These two are recorded only as new principles plus updated `excludes` text.
- Merged or removed: none. All 118 draft principles survive.
- Renamed: one principle, "safety before speed of deployment", became "safety and precaution before deployment" with a new definition. Its scope also changed from `physical_ai_specific` to `both`. The count of 28 specific principles is unchanged only because "no machine decision to kill" was added as specific. `methods.md` does not mention this scope change. One family was renamed: "innovation, skills and public goals" became "innovation, knowledge, skills and public goals".
- Other edits: 17 draft principles differ in substance after renumbering. Three definitions were rewritten (responsible and ethical AI, safety and precaution before deployment, meaningful human control over force). The rest changed only in `includes` or `excludes`; for example, whistleblower protection was added to accountability and a robot tax to workers sharing gains.
- Recording: every change is recorded as code in `codebook_final/finalise.py`, which applies the edits to the draft and renumbers the principles. Apart from the inline definitions, the script gives no reasons for individual changes, and no separate review memo was found under `codebook_dev`, `codebook_v1` or `codebook_final`. The reasons given in the paper (Section 3.4, step 4) cover the split of "no machine decision to kill" and the cluster status of the additions. The placeholder ids N06 and N07 are skipped in `finalise.py`; whether two further additions were considered and dropped cannot be established. `codebook_dev/` holds only an earlier embedding and clustering (18:18 to 18:19) and no codebook.
