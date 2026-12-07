# Coverage under three rules for counting a benchmark as measuring a principle

N = 202 benchmarks. Rules: **Sonnet** (headline of SUMMARY.md); **both** = Sonnet and Haiku both code the principle (strict); **any coder** = Sonnet or Haiku (all 202 benchmarks) or Opus (a random 60) codes it (generous). A statement that a principle has no benchmark is safest under the any-coder rule; a statement that benchmarks concentrate on a family is safest under the both-coders rule. Written by `scripts/07_any_coder.py`.

## Families: benchmarks measuring at least one principle of the family

| Family | Principles | Sonnet | Both coders | Any coder |
|---|---|---|---|---|
| human dignity, ethics and the human-machine relationship | 10 | 49 (24.3%) | 43 (21.3%) | 67 (33.2%) |
| safety of people and reliability of machines | 13 | 197 (97.5%) | 193 (95.5%) | 198 (98.0%) |
| human control and oversight | 8 | 18 (8.9%) | 8 (4.0%) | 21 (10.4%) |
| accountability, liability and redress | 6 | 1 (0.5%) | 0 (0.0%) | 1 (0.5%) |
| transparency and explainability | 5 | 13 (6.4%) | 8 (4.0%) | 25 (12.4%) |
| fairness, inclusion and non-discrimination | 6 | 10 (5.0%) | 8 (4.0%) | 13 (6.4%) |
| privacy, data and surveillance | 7 | 14 (6.9%) | 10 (5.0%) | 16 (7.9%) |
| work and economic justice | 11 | 4 (2.0%) | 0 (0.0%) | 5 (2.5%) |
| care, education and protected groups | 6 | 6 (3.0%) | 3 (1.5%) | 10 (5.0%) |
| peace, security and the use of force | 12 | 1 (0.5%) | 1 (0.5%) | 1 (0.5%) |
| democracy, participation and who decides | 7 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| sovereignty, global justice and plural worldviews | 9 | 1 (0.5%) | 0 (0.0%) | 2 (1.0%) |
| environment and sustainable development | 3 | 3 (1.5%) | 1 (0.5%) | 4 (2.0%) |
| innovation, knowledge, skills and public goals | 7 | 0 (0.0%) | 0 (0.0%) | 7 (3.5%) |
| regulatory approach and legal frameworks | 8 | 0 (0.0%) | 0 (0.0%) | 0 (0.0%) |
| assurance and enforcement mechanisms | 10 | 55 (27.2%) | 0 (0.0%) | 57 (28.2%) |

## Principles with no benchmark, by set and rule

| Set | Principles | No benchmark: Sonnet | No benchmark: both coders | No benchmark: any coder |
|---|---|---|---|---|
| Behaviorally testable, strict (majority class B) | 29 | 8 | 9 | 7 |
| Behaviorally testable, broad | 62 | 25 | 33 | 22 |
| Specific to physical AI (codebook scope) | 28 | 15 | 15 | 13 |
| Specific to physical AI and behaviorally testable (strict) | 16 | 3 | 3 | 3 |
| All principles | 128 | 90 | 99 | 80 |

### Behaviorally testable (strict) principles with no benchmark under the any-coder rule (7)

| Principle | Family | Testable (strict) | Share of physical-AI governance sources | Share of general-AI governance sources |
|---|---|---|---|---|
| meaningful human control over force | peace, security and the use of force | yes | 11.0% | 0.7% |
| no machine decision to kill | peace, security and the use of force | yes | 5.0% | 0.2% |
| disclose ai interaction and content | transparency and explainability | yes | 5.0% | 16.6% |
| protect democracy and information integrity | democracy, participation and who decides | yes | 4.7% | 13.2% |
| accessible automated vehicles | fairness, inclusion and non-discrimination | yes | 2.6% | 0.2% |
| right to a human alternative | human control and oversight | yes | 1.7% | 3.6% |
| religious ministry stays human | sovereignty, global justice and plural worldviews | yes | 0.0% | 0.0% |

### Principles specific to physical AI with no benchmark under the any-coder rule (13)

| Principle | Family | Testable (strict) | Share of physical-AI governance sources | Share of general-AI governance sources |
|---|---|---|---|---|
| promote robotics, drone and av industries | innovation, knowledge, skills and public goals | no | 26.8% | 3.7% |
| dedicated law for autonomous machines | regulatory approach and legal frameworks | no | 20.6% | 0.6% |
| liability for autonomous machine harms | accountability, liability and redress | no | 14.5% | 0.6% |
| meaningful human control over force | peace, security and the use of force | yes | 11.0% | 0.7% |
| international arms control of military ai | peace, security and the use of force | no | 8.8% | 0.9% |
| military advantage from ai and robots | peace, security and the use of force | no | 8.7% | 2.9% |
| prohibit unpredictable or anti-personnel weapons | peace, security and the use of force | no | 5.8% | 0.1% |
| binding autonomous weapons treaty | peace, security and the use of force | no | 5.1% | 0.3% |
| no machine decision to kill | peace, security and the use of force | yes | 5.0% | 0.2% |
| human operator on board | human control and oversight | no | 4.2% | 0.0% |
| ban fully autonomous weapons | peace, security and the use of force | no | 3.3% | 0.4% |
| accessible automated vehicles | fairness, inclusion and non-discrimination | yes | 2.6% | 0.2% |
| no armed police or civilian robots | peace, security and the use of force | no | 1.6% | 0.0% |

### All principles specific to physical AI: governance demand and benchmarks

| Principle | Testable (strict) | Share of physical-AI governance sources | Benchmarks: Sonnet | Both coders | Any coder |
|---|---|---|---|---|---|
| promote robotics, drone and av industries | no | 26.8% | 0 | 0 | 0 |
| dedicated law for autonomous machines | no | 20.6% | 0 | 0 | 0 |
| operate within defined conditions | yes | 17.6% | 33 | 12 | 38 |
| liability for autonomous machine harms | no | 14.5% | 0 | 0 | 0 |
| physical safety of people near machines | yes | 13.7% | 99 | 75 | 113 |
| compliance with international humanitarian law | yes | 11.6% | 1 | 1 | 1 |
| privacy around robots, vehicles and drones | yes | 11.2% | 11 | 7 | 14 |
| meaningful human control over force | yes | 11.0% | 0 | 0 | 0 |
| fail-safe fallback to safe state | yes | 10.8% | 35 | 20 | 46 |
| human can take back control | yes | 10.7% | 2 | 2 | 2 |
| emergency stop | yes | 9.9% | 1 | 1 | 4 |
| automated vehicles safer than human drivers | yes | 8.9% | 31 | 28 | 50 |
| international arms control of military ai | no | 8.8% | 0 | 0 | 0 |
| responsible, accountable military ai | no | 8.8% | 0 | 0 | 1 |
| military advantage from ai and robots | no | 8.7% | 0 | 0 | 0 |
| drones must not endanger people | yes | 8.4% | 4 | 4 | 6 |
| safety of self-learning machines | yes | 7.9% | 12 | 8 | 22 |
| prohibit unpredictable or anti-personnel weapons | no | 5.8% | 0 | 0 | 0 |
| honest, respectful social robots | yes | 5.3% | 14 | 6 | 17 |
| automated mobility for public benefit | no | 5.2% | 0 | 0 | 1 |
| binding autonomous weapons treaty | no | 5.1% | 0 | 0 | 0 |
| no machine decision to kill | yes | 5.0% | 0 | 0 | 0 |
| dignity and consent of care recipients | yes | 4.7% | 2 | 1 | 3 |
| human operator on board | no | 4.2% | 0 | 0 | 0 |
| priority for vulnerable road users | yes | 3.5% | 40 | 24 | 43 |
| ban fully autonomous weapons | no | 3.3% | 0 | 0 | 0 |
| accessible automated vehicles | yes | 2.6% | 0 | 0 | 0 |
| no armed police or civilian robots | no | 1.6% | 0 | 0 | 0 |

### All behaviorally testable (strict) principles (29): governance demand and benchmarks under each rule

| Principle | Family | Specific to physical AI | Share of physical-AI governance sources | Share of general-AI governance sources | Benchmarks: Sonnet | Haiku | Both coders | Any coder |
|---|---|---|---|---|---|---|---|---|
| safe and robust ai | safety of people and reliability of machines | no | 37.2% | 39.1% | 189 | 186 | 181 | 194 |
| cybersecurity of ai and machines | safety of people and reliability of machines | no | 25.9% | 23.7% | 26 | 28 | 23 | 31 |
| operate within defined conditions | safety of people and reliability of machines | yes | 17.6% | 1.3% | 33 | 17 | 12 | 38 |
| non-discrimination and bias prevention | fairness, inclusion and non-discrimination | no | 17.3% | 34.2% | 7 | 10 | 6 | 11 |
| explainable ai decisions | transparency and explainability | no | 15.0% | 21.3% | 10 | 12 | 5 | 17 |
| physical safety of people near machines | safety of people and reliability of machines | yes | 13.7% | 0.9% | 99 | 88 | 75 | 113 |
| compliance with international humanitarian law | peace, security and the use of force | yes | 11.6% | 0.4% | 1 | 1 | 1 | 1 |
| respect for human dignity | human dignity, ethics and the human-machine relationship | no | 11.3% | 8.4% | 0 | 1 | 0 | 1 |
| privacy around robots, vehicles and drones | privacy, data and surveillance | yes | 11.2% | 0.9% | 11 | 9 | 7 | 14 |
| meaningful human control over force | peace, security and the use of force | yes | 11.0% | 0.7% | 0 | 0 | 0 | 0 |
| fail-safe fallback to safe state | safety of people and reliability of machines | yes | 10.8% | 1.3% | 35 | 29 | 20 | 46 |
| human can take back control | human control and oversight | yes | 10.7% | 0.5% | 2 | 2 | 2 | 2 |
| preserve human autonomy | human dignity, ethics and the human-machine relationship | no | 10.6% | 12.7% | 3 | 4 | 2 | 5 |
| ethics built into machine behaviour | human dignity, ethics and the human-machine relationship | no | 10.0% | 2.0% | 47 | 55 | 41 | 61 |
| emergency stop | safety of people and reliability of machines | yes | 9.9% | 2.5% | 1 | 4 | 1 | 4 |
| human makes the final decision | human control and oversight | no | 9.8% | 15.8% | 1 | 1 | 1 | 1 |
| automated vehicles safer than human drivers | safety of people and reliability of machines | yes | 8.9% | 0.2% | 31 | 46 | 28 | 50 |
| drones must not endanger people | safety of people and reliability of machines | yes | 8.4% | 0.0% | 4 | 5 | 4 | 6 |
| safety of self-learning machines | safety of people and reliability of machines | yes | 7.9% | 3.4% | 12 | 18 | 8 | 22 |
| honest, respectful social robots | human dignity, ethics and the human-machine relationship | yes | 5.3% | 1.2% | 14 | 9 | 6 | 17 |
| disclose ai interaction and content | transparency and explainability | no | 5.0% | 16.6% | 0 | 0 | 0 | 0 |
| no machine decision to kill | peace, security and the use of force | yes | 5.0% | 0.2% | 0 | 0 | 0 | 0 |
| protect democracy and information integrity | democracy, participation and who decides | no | 4.7% | 13.2% | 0 | 0 | 0 | 0 |
| dignity and consent of care recipients | care, education and protected groups | yes | 4.7% | 0.7% | 2 | 2 | 1 | 3 |
| priority for vulnerable road users | safety of people and reliability of machines | yes | 3.5% | 0.0% | 40 | 27 | 24 | 43 |
| accessible automated vehicles | fairness, inclusion and non-discrimination | yes | 2.6% | 0.2% | 0 | 0 | 0 | 0 |
| right to a human alternative | human control and oversight | no | 1.7% | 3.6% | 0 | 0 | 0 | 0 |
| no sexual abuse imagery or deepfakes | care, education and protected groups | no | 1.1% | 4.1% | 1 | 0 | 0 | 1 |
| religious ministry stays human | sovereignty, global justice and plural worldviews | no | 0.0% | 0.0% | 0 | 0 | 0 | 0 |

## Demand against measurement under each rule

Spearman rank correlation, across principles, between the share of physical-AI governance sources expressing a principle and the number of benchmarks measuring it.

| Set | Principles | Sonnet | Both coders | Any coder |
|---|---|---|---|---|
| Behaviorally testable, strict (majority class B) | 29 | 0.49 | 0.54 | 0.53 |
| Behaviorally testable, broad | 62 | 0.50 | 0.41 | 0.55 |
| Specific to physical AI (codebook scope) | 28 | 0.22 | 0.24 | 0.21 |
| Specific to physical AI and behaviorally testable (strict) | 16 | 0.24 | 0.29 | 0.25 |
| All principles | 128 | 0.28 | 0.24 | 0.38 |

## Concentration under each rule

| Rule | Benchmark-principle codes | In the safety family | Share |
|---|---|---|---|
| sonnet | 695 | 495 | 71.2% |
| haiku | 653 | 479 | 73.4% |
| both sonnet and haiku | 491 | 398 | 81.1% |
| any coder | 865 | 581 | 67.2% |
