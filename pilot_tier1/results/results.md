## 1. The run
- Sources annotated: 50 of 50; failures: 0.
- Model claude-sonnet-5-5, prompt hash 5693bd229f99, excerpt policy `tier1-pilot|v2-clean|head=100000|mid=6000|tail=4000|blind=True`.
- Cost: $3.18 in all; $0.064 per source on average (median $0.045, highest $0.197).
- Time per source: median 9 s of model time; text length median 10,297 characters (longest 138,274).

## 2. Are the quotes real?
- 262 non-empty quotes. 241 (92%) are found word for word in the text the model read (ignoring case, spacing, quote marks and '...' gaps).
- 9 more have the same words but differ in punctuation, hyphenation across a line break or list marks (the PDF-to-text conversion), so they are faithful too.
- 12 (5%) were edited by the model: words added, dropped or changed. 90 quote slots were left empty.
- The edited quotes:
  - P11 `is_governance_document`: "推动智慧港口和智慧航道建设发展，加快建设交通强国水运篇，提出以下意见。"
  - P11 `status`: "到2027年，我国港口和航道基础设施数字化、生产运营管理和对外服务智能化水平全面提升"
  - P11 `physical_ai`: "推进新一代自动导引车（AGV）、无人集卡等智能化水平运输设备规模化应用。"
  - P11 `tool:funding`: "推动建立多元化资金保障机制。"
  - P11 `tool:standard_referenced`: "制修订出台智慧港口和智慧航道建设相关技术指南和标准规范。"
  - P11 `tool:testing_permit_or_sandbox`: "继续支持开展港口集装箱水平运输和集疏运自动驾驶试点。"
  - P11 `tool:data_rules`: "推动建立公共数据、企业数据、个人数据的分类分级确权授权制度。"
  - P11 `tool:international_cooperation`: "开展智慧港口和智慧航道的国际交流，推动我国相关技术和标准“走出去”。"
  - P11 `tool:training`: "加强人才保障，推进智慧港口和智慧航道规划、咨询、设计、施工、运营以及网络安全等各类人才队伍建设。"
  - P11 `principle:robustness_security`: "强化港口和航道关键信息基础设施的网络安全防护能力建设。"
  - P33 `principle:dignity`: "particularly the right to privacy, non-discrimination, freedom of expression, and the protection of the dignity of Nigerians"
  - P49 `principle:physical_safety`: "requirements for the inherently safe design, protective measures, and information for use of personal care robots"

## 3. Agreement with this repository's earlier labels (group A, 27 sources)
The earlier labels came from the same model family with the earlier codebook, on the text collected for the earlier corpus (often a different capture of the same page). Values were mapped to the Tier 1 lists. Agreement here measures stability across codebooks and captures, not correctness.

| Field | Agreement |
|---|---|
| page quality | 93% (n=27), kappa 0.85 |
| document form | 85% (n=27), kappa 0.83 |
| is governance document | 96% (n=27), kappa 0.92 |
| legal force | 96% (n=27), kappa 0.93 |
| status | 93% (n=27), kappa 0.87 |
| issuer type | 100% (n=27), kappa 1.00 |
| jurisdiction (first code) | 70% (n=27), kappa 0.68 |
| jurisdiction level | 85% (n=27), kappa 0.79 |
| year issued | 89% (n=27), kappa 0.87 |
| embodiment | 74% (n=27), kappa 0.63 |
| physical AI relevance (4 levels) | 67% (n=27), kappa 0.56 |
| physical AI relevance (relevant or central, yes/no) | 96% (n=27), kappa 0.92 |
| AI scope | 85% (n=27), kappa 0.73 |
| any physical AI system type (yes/no) | 96% (n=27), kappa 0.92 |
| main physical AI type | 85% (n=27), kappa 0.77 |
| principles 0/1/2, all 20 pooled | 80% (n=540), kappa 0.62 |
| principles present or absent, pooled | 84% (n=540), kappa 0.67 |
| governance tools (mean overlap of the two sets, governance documents) | 58% (n=10) |
| physical AI system types (mean overlap of the two sets) | 85% (n=27) |

Per principle (0/1/2 exact agreement; present-or-absent kappa):

| Principle | Exact | Present/absent kappa |
|---|---|---|
| transparency | 67% | 0.56 |
| justice_fairness | 81% | 0.77 |
| non_maleficence | 59% | 0.37 |
| responsibility_accountability | 74% | 0.55 |
| privacy | 93% | 0.85 |
| beneficence | 74% | 0.49 |
| freedom_autonomy | 85% | 0.83 |
| trust | 78% | 0.70 |
| sustainability | 89% | 0.81 |
| dignity | 85% | 0.76 |
| solidarity | 78% | 0.24 |
| human_oversight | 81% | 0.58 |
| robustness_security | 81% | 0.63 |
| inclusive_growth | 59% | 0.49 |
| physical_safety | 81% | 0.74 |
| human_robot_proximity | 81% | 0.53 |
| liability_for_physical_damage | 100% | 1.00 |
| autonomy_level_control | 70% | 0.40 |
| conformity_assessment_certification | 89% | 0.70 |
| dual_use_military | 96% | 0.84 |

## 4. Comparison with the CEI team's word-list and rubric labels (groups A and B, 45 sources)
The team's labels were made by rules (document type from keywords, binding from document type, Physical AI from the main-focus tag), so differences show where a reading model changes the picture.

- Physical AI (team yes/no vs Tier 1 relevant or central): 78% (n=45), kappa 0.55. Team Yes / Tier 1 not relevant: 9; team No / Tier 1 relevant: 1.
- Document type: the Tier 1 form falls in the team's category for 17 of 45 sources.
- Binding (team) against legal force (Tier 1):

| Team \ Tier 1 | binding | voluntary | draft_or_consultation | not_applicable |
|---|---|---|---|---|
| Binding | 1 | 0 | 0 | 3 |
| Not binding | 0 | 7 | 1 | 17 |
| Draft or consultation | 0 | 0 | 2 | 1 |
| Unclear | 1 | 1 | 1 | 10 |

- Page quality of the sources that passed the rubric: {'full_document': 27, 'partial_or_excerpt': 16, 'landing_page': 2}.
- Passed the rubric but read by Tier 1 as neither AI nor physical AI nor a governance document: 1: P06 DESNZ: Warm Homes: Local Grant - GOV.UK.

## 5. The rubric-rejected drone, vehicle and robot sources (group C, 5)

| Source | Form | Governance doc | Legal force | Physical AI types | AI scope | Relevance |
|---|---|---|---|---|---|---|
| P46 Service Inquiry report into the Loss of Watchkeeper (WK | report | False | not_applicable | drone | physical_ai_specific | central |
| P47 I applied for a Section 333 exemption, an exemption und | web_page | False | not_applicable | drone | physical_ai_specific | central |
| P48 CAAS Proposes Enhancements to Unmanned Aircraft Regulat | news | False | not_applicable | drone | physical_ai_specific | central |
| P49  ISO 13482:2014 - Robots and robotic devices — Safety r | standard | True | voluntary | service_robot, care_robot, exoskeleton_or_prosthetic, household_robot | physical_ai_specific | central |
| P50 ISO - Robotics | web_page | False | not_applicable | industrial_arm, cobot, service_robot, care_robot | physical_ai_specific | central |

## 6. How each field was used across the 50

| Field | Values used (count) |
|---|---|
| page_quality | full_document 28, partial_or_excerpt 18, landing_page 4 |
| issuer_type | academic 16, government_executive 9, regulator 7, international_body 7, legislature 6, standards_body 4, ngo 1 |
| ai_body_or_sector_regulator | not_applicable 30, neither 10, sector_regulator 7, horizontal_ai_body 3 |
| jurisdiction_level | national 23, not_applicable 18, international 5, regional 3, subnational 1 |
| document_form | paper 15, report 8, web_page 8, guideline 6, news 5, standard 2, bill 2, statute 2, ethical_framework 1, strategy 1 |
| is_governance_document | False 35, True 15 |
| legal_force | not_applicable 35, voluntary 9, draft_or_consultation 4, binding 2 |
| status | not_applicable 35, in_force 11, proposal_or_draft 3, consultation 1 |
| date_precision | day 23, year 14, month 9, unknown 4 |
| embodiment | physical 16, none 16, software_only 14, mixed 4 |
| physical_ai_relevance | irrelevant 24, central 13, passing 7, relevant 6 |
| ai_scope | general_ai_only 30, physical_ai_specific 16, not_ai 3, general_ai_with_physical_provisions 1 |
| physical_ai.main_type | none 32, service_robot 5, drone 3, industrial_arm 2, humanoid 2, companion_robot 1, care_robot 1, autonomous_weapon 1, surgical_robot 1, warehouse_robot 1 |
| wider_ai_categories | ai_in_general 25, robotics_and_autonomous_systems 19, automated_decision_systems 12, foundation_models_and_generative_ai 11, biometrics_and_surveillance 6, defence_and_security_ai 2 |
| approach | not_applicable 37, sectoral 8, ai_wide 5 |
| governance_tools | training 9, audit_or_impact_assessment 7, human_oversight 6, data_rules 6, disclosure_or_labelling 5, standard_referenced 4, certification 4, risk_tiers 4, funding 4, new_oversight_body 4 |
| sectors | cross_sector 23, public_administration 15, education 8, healthcare 8, finance 5, transport 5, home 4, energy 4, manufacturing 4, research 3 |
| governance_topics | ethics_general 22, education_and_skills 21, industrial_policy_and_innovation 16, labour_and_employment 10, human_robot_interaction_social_effects 9, consumer_protection 9, research_ethics 6, children_and_vulnerable_groups 6, other 5, intellectual_property 5 |
| stated_aims | managing_risk 11, protecting_rights 8, public_service_improvement 7, competitiveness 5, promoting_industry 4, other 1, national_security 1 |
| faith_or_religious_perspective | False 49, True 1 |
| confidence (key fields) | high 133, medium 60, low 7 |
| principles coded 1 or 2 (sources) | transparency 25, justice_fairness 22, non_maleficence 14, responsibility_accountability 26, privacy 26, beneficence 17, freedom_autonomy 12, trust 23, sustainability 9, dignity 11, solidarity 1, human_oversight 12, robustness_security 20, inclusive_growth 12, physical_safety 12, human_robot_proximity 5, liability_for_physical_damage 3, autonomy_level_control 4, conformity_assessment_certification 6, dual_use_military 4 |
| principles coded 2 (sources) | transparency 12, justice_fairness 7, non_maleficence 1, responsibility_accountability 9, privacy 13, beneficence 1, freedom_autonomy 2, trust 2, sustainability 1, dignity 3, human_oversight 7, robustness_security 5, inclusive_growth 3, physical_safety 4, human_robot_proximity 1, liability_for_physical_damage 2, autonomy_level_control 2, conformity_assessment_certification 1, dual_use_military 1 |

## 7. What the full run would cost
- From the pilot, cost per source is about $0.030 plus $0.014 per 10,000 characters of text (linear fit on the 50; excerpts are capped at about 110,000 characters).
- Applied to the 6,029 saved texts in the team's archives (median 8,851 bytes), that is about $0.059 per source: about **$302 for the 5,097 sources**, and about $339 with the 620 rejected drone, vehicle and robot sources.
- At 8 sources in parallel the pilot ran at about 2,841 sources an hour of model time, so the full run is roughly 2 hours.
