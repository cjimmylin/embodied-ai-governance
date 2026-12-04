## 1. The run
- Sources annotated: 50 of 50; failures: 0.
- Model claude-opus-5-5, prompt hash 5693bd229f99, excerpt policy `tier1-pilot|v2-clean|head=100000|mid=6000|tail=4000|blind=True`.
- Cost: $6.70 in all; $0.134 per source on average (median $0.080, highest $0.485).
- Time per source: median 15 s of model time; text length median 10,297 characters (longest 138,274).

## 2. Are the quotes real?
- 265 non-empty quotes. 258 (97%) are found word for word in the text the model read (ignoring case, spacing, quote marks and '...' gaps).
- 4 more have the same words but differ in punctuation, hyphenation across a line break or list marks (the PDF-to-text conversion), so they are faithful too.
- 3 (1%) were edited by the model: words added, dropped or changed. 91 quote slots were left empty.
- The edited quotes:
  - P05 `tool:ban`: "Sistemi di IA vietati: sono i sistemi dal rischio inaccettabile e, pertanto, vietati."
  - P05 `tool:standard_referenced`: "la PA PUÒ fare riferimento alle norme tecniche UNI ISO 31000 e alla ISO/IEC 23894."
  - P33 `is_governance_document`: "Paradigm Initiative is engaging key stakeholders in this area on the need for a rights-respecting AI policy for Nigeria."

## 3. Agreement with this repository's earlier labels (group A, 27 sources)
The earlier labels came from the same model family with the earlier codebook, on the text collected for the earlier corpus (often a different capture of the same page). Values were mapped to the Tier 1 lists. Agreement here measures stability across codebooks and captures, not correctness.

| Field | Agreement |
|---|---|
| page quality | 85% (n=27), kappa 0.72 |
| document form | 81% (n=27), kappa 0.78 |
| is governance document | 100% (n=27), kappa 1.00 |
| legal force | 100% (n=27), kappa 1.00 |
| status | 93% (n=27), kappa 0.86 |
| issuer type | 100% (n=27), kappa 1.00 |
| jurisdiction (first code) | 67% (n=27), kappa 0.64 |
| jurisdiction level | 81% (n=27), kappa 0.73 |
| year issued | 85% (n=27), kappa 0.82 |
| embodiment | 81% (n=27), kappa 0.72 |
| physical AI relevance (4 levels) | 63% (n=27), kappa 0.51 |
| physical AI relevance (relevant or central, yes/no) | 96% (n=27), kappa 0.92 |
| AI scope | 93% (n=27), kappa 0.87 |
| any physical AI system type (yes/no) | 93% (n=27), kappa 0.85 |
| main physical AI type | 78% (n=27), kappa 0.65 |
| principles 0/1/2, all 20 pooled | 82% (n=540), kappa 0.67 |
| principles present or absent, pooled | 86% (n=540), kappa 0.71 |
| governance tools (mean overlap of the two sets, governance documents) | 56% (n=10) |
| physical AI system types (mean overlap of the two sets) | 82% (n=27) |

Per principle (0/1/2 exact agreement; present-or-absent kappa):

| Principle | Exact | Present/absent kappa |
|---|---|---|
| transparency | 74% | 0.56 |
| justice_fairness | 85% | 0.77 |
| non_maleficence | 70% | 0.53 |
| responsibility_accountability | 81% | 0.75 |
| privacy | 93% | 0.85 |
| beneficence | 74% | 0.55 |
| freedom_autonomy | 89% | 0.84 |
| trust | 78% | 0.62 |
| sustainability | 89% | 0.81 |
| dignity | 78% | 0.67 |
| solidarity | 78% | 0.24 |
| human_oversight | 89% | 0.84 |
| robustness_security | 78% | 0.68 |
| inclusive_growth | 59% | 0.56 |
| physical_safety | 89% | 0.82 |
| human_robot_proximity | 85% | 0.53 |
| liability_for_physical_damage | 100% | 1.00 |
| autonomy_level_control | 67% | 0.31 |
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
| Unclear | 1 | 0 | 1 | 11 |

- Page quality of the sources that passed the rubric: {'partial_or_excerpt': 18, 'full_document': 24, 'landing_page': 3}.
- Passed the rubric but read by Tier 1 as neither AI nor physical AI nor a governance document: 1: P06 DESNZ: Warm Homes: Local Grant - GOV.UK.

## 5. The rubric-rejected drone, vehicle and robot sources (group C, 5)

| Source | Form | Governance doc | Legal force | Physical AI types | AI scope | Relevance |
|---|---|---|---|---|---|---|
| P46 Service Inquiry report into the Loss of Watchkeeper (WK | report | False | not_applicable | drone | physical_ai_specific | central |
| P47 I applied for a Section 333 exemption, an exemption und | web_page | False | not_applicable | drone | not_ai | central |
| P48 CAAS Proposes Enhancements to Unmanned Aircraft Regulat | news | False | not_applicable | drone | physical_ai_specific | central |
| P49  ISO 13482:2014 - Robots and robotic devices — Safety r | standard | True | voluntary | care_robot, service_robot, exoskeleton_or_prosthetic, other | physical_ai_specific | central |
| P50 ISO - Robotics | web_page | False | not_applicable | - | physical_ai_specific | central |

## 6. How each field was used across the 50

| Field | Values used (count) |
|---|---|
| page_quality | full_document 26, partial_or_excerpt 19, landing_page 5 |
| issuer_type | academic 16, government_executive 9, regulator 7, international_body 7, legislature 6, standards_body 4, ngo 1 |
| ai_body_or_sector_regulator | neither 22, not_applicable 21, sector_regulator 5, horizontal_ai_body 2 |
| jurisdiction_level | national 24, not_applicable 18, international 4, regional 3, subnational 1 |
| document_form | paper 15, report 10, guideline 5, web_page 5, news 5, standard 2, bill 2, strategy 2, statute 2, ethical_framework 1 |
| is_governance_document | False 36, True 14 |
| legal_force | not_applicable 36, voluntary 8, draft_or_consultation 4, binding 2 |
| status | not_applicable 36, in_force 8, proposal_or_draft 4, consultation 1, not_stated 1 |
| date_precision | day 23, year 15, month 8, unknown 4 |
| embodiment | none 24, physical 16, software_only 5, mixed 5 |
| physical_ai_relevance | irrelevant 23, central 14, passing 8, relevant 5 |
| ai_scope | general_ai_only 29, physical_ai_specific 15, general_ai_with_physical_provisions 3, not_ai 3 |
| physical_ai.main_type | none 33, other 4, drone 3, care_robot 2, humanoid 2, companion_robot 1, autonomous_weapon 1, surgical_robot 1, industrial_arm 1, road_vehicle 1 |
| wider_ai_categories | ai_in_general 26, robotics_and_autonomous_systems 20, automated_decision_systems 15, foundation_models_and_generative_ai 12, biometrics_and_surveillance 7, defence_and_security_ai 2 |
| approach | not_applicable 37, sectoral 10, ai_wide 3 |
| governance_tools | audit_or_impact_assessment 7, training 7, data_rules 7, human_oversight 6, disclosure_or_labelling 5, certification 5, licensing_or_registration 4, risk_tiers 4, ban 4, testing_permit_or_sandbox 4 |
| sectors | cross_sector 15, public_administration 14, healthcare 8, education 7, transport 5, finance 4, elder_care 3, home 3, defence 3, energy 3 |
| governance_topics | education_and_skills 21, ethics_general 19, other 17, labour_and_employment 12, children_and_vulnerable_groups 10, human_robot_interaction_social_effects 8, industrial_policy_and_innovation 8, consumer_protection 5, military_use 4, intellectual_property 4 |
| stated_aims | managing_risk 9, public_service_improvement 7, protecting_rights 7, competitiveness 4, promoting_industry 2, national_security 2, other 1 |
| faith_or_religious_perspective | False 49, True 1 |
| confidence (key fields) | high 146, medium 50, low 4 |
| principles coded 1 or 2 (sources) | transparency 25, justice_fairness 23, non_maleficence 20, responsibility_accountability 29, privacy 28, beneficence 22, freedom_autonomy 15, trust 20, sustainability 10, dignity 10, solidarity 1, human_oversight 16, robustness_security 25, inclusive_growth 15, physical_safety 11, human_robot_proximity 4, liability_for_physical_damage 3, autonomy_level_control 4, conformity_assessment_certification 6, dual_use_military 4 |
| principles coded 2 (sources) | transparency 13, justice_fairness 8, non_maleficence 3, responsibility_accountability 7, privacy 12, beneficence 1, freedom_autonomy 4, trust 2, sustainability 2, dignity 2, human_oversight 7, robustness_security 6, inclusive_growth 4, physical_safety 4, human_robot_proximity 1, liability_for_physical_damage 2, autonomy_level_control 2, conformity_assessment_certification 1, dual_use_military 1 |

## 7. What the full run would cost
- From the pilot, cost per source is about $0.059 plus $0.031 per 10,000 characters of text (linear fit on the 50; excerpts are capped at about 110,000 characters).
- Applied to the 6,029 saved texts in the team's archives (median 8,851 bytes), that is about $0.124 per source: about **$634 for the 5,097 sources**, and about $711 with the 620 rejected drone, vehicle and robot sources.
- At 8 sources in parallel the pilot ran at about 1,758 sources an hour of model time, so the full run is roughly 3 hours.
