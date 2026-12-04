## 1. The run
- Sources annotated: 50 of 50; failures: 0.
- Model claude-sonnet-5-5, prompt hash d2fd382f596d, excerpt policy `tier1-pilot|v2-clean|head=100000|mid=6000|tail=4000|blind=True`.
- Cost: $3.31 in all; $0.066 per source on average (median $0.047, highest $0.225).
- Time per source: median 9 s of model time; text length median 10,297 characters (longest 138,274).

## 2. Are the quotes real?
- 271 non-empty quotes. 262 (97%) are found word for word in the text the model read (ignoring case, spacing, quote marks and '...' gaps).
- 6 more have the same words but differ in punctuation, hyphenation across a line break or list marks (the PDF-to-text conversion), so they are faithful too.
- 3 (1%) were edited by the model: words added, dropped or changed. 94 quote slots were left empty.
- The edited quotes:
  - P05 `tool:standard_referenced`: "la PA PUÒ fare riferimento alle norme tecniche UNI ISO 31000 e alla ISO/IEC 23894"
  - P11 `tool:international_cooperation`: "走出去"
  - P38 `is_governance_document`: "Commissioner Falk has determined that the Australian Federal Police (AFP) failed to comply with its privacy obligations in using the Clearview AI facial recogni"

## 3. Agreement with this repository's earlier labels (group A, 27 sources)
The earlier labels came from the same model family with the earlier codebook, on the text collected for the earlier corpus (often a different capture of the same page). Values were mapped to the Tier 1 lists. Agreement here measures stability across codebooks and captures, not correctness.

| Field | Agreement |
|---|---|
| page quality | 93% (n=27), kappa 0.85 |
| document form | 81% (n=27), kappa 0.78 |
| is governance document | 93% (n=27), kappa 0.85 |
| legal force | 93% (n=27), kappa 0.87 |
| status | 89% (n=27), kappa 0.81 |
| issuer type | 96% (n=27), kappa 0.95 |
| jurisdiction (first code) | 67% (n=27), kappa 0.65 |
| jurisdiction level | 81% (n=27), kappa 0.73 |
| year issued | 85% (n=27), kappa 0.83 |
| embodiment | 81% (n=27), kappa 0.71 |
| physical AI relevance (4 levels) | 59% (n=27), kappa 0.46 |
| physical AI relevance (relevant or central, yes/no) | 93% (n=27), kappa 0.85 |
| AI scope | 85% (n=27), kappa 0.73 |
| any physical AI system type (yes/no) | 96% (n=27), kappa 0.92 |
| main physical AI type | 85% (n=27), kappa 0.77 |
| principles 0/1/2, all 20 pooled | 79% (n=540), kappa 0.60 |
| principles present or absent, pooled | 84% (n=540), kappa 0.67 |
| governance tools (mean overlap of the two sets, governance documents) | 56% (n=10) |
| physical AI system types (mean overlap of the two sets) | 86% (n=27) |

Per principle (0/1/2 exact agreement; present-or-absent kappa):

| Principle | Exact | Present/absent kappa |
|---|---|---|
| transparency | 70% | 0.56 |
| justice_fairness | 81% | 0.77 |
| non_maleficence | 52% | 0.33 |
| responsibility_accountability | 63% | 0.49 |
| privacy | 93% | 0.85 |
| beneficence | 74% | 0.49 |
| freedom_autonomy | 81% | 0.65 |
| trust | 81% | 0.70 |
| sustainability | 89% | 0.81 |
| dignity | 78% | 0.67 |
| solidarity | 81% | 0.44 |
| human_oversight | 74% | 0.58 |
| robustness_security | 74% | 0.55 |
| inclusive_growth | 67% | 0.56 |
| physical_safety | 89% | 0.91 |
| human_robot_proximity | 85% | 0.91 |
| liability_for_physical_damage | 100% | 1.00 |
| autonomy_level_control | 70% | 0.40 |
| conformity_assessment_certification | 81% | 0.57 |
| dual_use_military | 96% | 0.84 |

## 4. Comparison with the CEI team's word-list and rubric labels (groups A and B, 45 sources)
The team's labels were made by rules (document type from keywords, binding from document type, Physical AI from the main-focus tag), so differences show where a reading model changes the picture.

- Physical AI (team yes/no vs Tier 1 relevant or central): 76% (n=45), kappa 0.51. Team Yes / Tier 1 not relevant: 10; team No / Tier 1 relevant: 1.
- Document type: the Tier 1 form falls in the team's category for 16 of 45 sources.
- Binding (team) against legal force (Tier 1):

| Team \ Tier 1 | binding | voluntary | draft_or_consultation | not_applicable |
|---|---|---|---|---|
| Binding | 1 | 0 | 0 | 3 |
| Not binding | 0 | 8 | 1 | 16 |
| Draft or consultation | 0 | 0 | 2 | 1 |
| Unclear | 1 | 1 | 1 | 10 |

- Page quality of the sources that passed the rubric: {'full_document': 29, 'partial_or_excerpt': 14, 'landing_page': 2}.
- Passed the rubric but read by Tier 1 as neither AI nor physical AI nor a governance document: 1: P06 DESNZ: Warm Homes: Local Grant - GOV.UK.

## 5. The rubric-rejected drone, vehicle and robot sources (group C, 5)

| Source | Form | Governance doc | Legal force | Physical AI types | AI scope | Relevance |
|---|---|---|---|---|---|---|
| P46 Service Inquiry report into the Loss of Watchkeeper (WK | report | False | not_applicable | drone | physical_ai_specific | central |
| P47 I applied for a Section 333 exemption, an exemption und | web_page | False | not_applicable | drone | physical_ai_specific | central |
| P48 CAAS Proposes Enhancements to Unmanned Aircraft Regulat | news | False | not_applicable | drone | physical_ai_specific | central |
| P49  ISO 13482:2014 - Robots and robotic devices — Safety r | standard | True | voluntary | service_robot, exoskeleton_or_prosthetic, care_robot | physical_ai_specific | central |
| P50 ISO - Robotics | web_page | False | not_applicable | industrial_arm, cobot, service_robot, care_robot | physical_ai_specific | central |

## 6. How each field was used across the 50

| Field | Values used (count) |
|---|---|
| page_quality | full_document 31, partial_or_excerpt 15, landing_page 4 |
| issuer_type | academic 16, government_executive 9, regulator 7, international_body 7, legislature 5, standards_body 4, ngo 1, news_media 1 |
| ai_body_or_sector_regulator | not_applicable 28, neither 13, sector_regulator 7, horizontal_ai_body 2 |
| jurisdiction_level | national 23, not_applicable 18, international 5, regional 3, subnational 1 |
| document_form | paper 15, report 8, web_page 8, guideline 6, news 5, standard 2, bill 2, statute 2, other 1, strategy 1 |
| is_governance_document | False 34, True 16 |
| legal_force | not_applicable 34, voluntary 10, draft_or_consultation 4, binding 2 |
| status | not_applicable 34, in_force 12, proposal_or_draft 3, consultation 1 |
| date_precision | day 23, year 13, month 10, unknown 4 |
| embodiment | none 24, physical 16, software_only 7, mixed 3 |
| physical_ai_relevance | irrelevant 25, central 16, passing 7, relevant 2 |
| ai_scope | general_ai_only 31, physical_ai_specific 16, not_ai 2, general_ai_with_physical_provisions 1 |
| physical_ai.main_type | none 32, service_robot 3, drone 3, care_robot 2, industrial_arm 2, humanoid 2, companion_robot 1, autonomous_weapon 1, surgical_robot 1, maritime_or_rail 1 |
| wider_ai_categories | ai_in_general 25, robotics_and_autonomous_systems 19, automated_decision_systems 12, foundation_models_and_generative_ai 11, biometrics_and_surveillance 5, defence_and_security_ai 2 |
| approach | not_applicable 36, sectoral 8, ai_wide 6 |
| governance_tools | training 9, audit_or_impact_assessment 8, human_oversight 6, disclosure_or_labelling 6, data_rules 6, new_oversight_body 6, risk_tiers 5, certification 4, testing_permit_or_sandbox 4, funding 4 |
| sectors | cross_sector 20, public_administration 15, healthcare 8, education 7, research 6, finance 5, transport 5, home 4, defence 4, manufacturing 4 |
| governance_topics | ethics_general 23, education_and_skills 19, industrial_policy_and_innovation 15, labour_and_employment 11, human_robot_interaction_social_effects 8, other 8, children_and_vulnerable_groups 6, intellectual_property 6, consumer_protection 6, research_ethics 5 |
| stated_aims | managing_risk 9, protecting_rights 8, public_service_improvement 7, competitiveness 5, promoting_industry 3, other 1, national_security 1 |
| faith_or_religious_perspective | False 49, True 1 |
| confidence (key fields) | high 137, medium 52, low 11 |
| principles coded 1 or 2 (sources) | transparency 23, justice_fairness 22, non_maleficence 13, responsibility_accountability 22, privacy 24, beneficence 18, freedom_autonomy 11, trust 23, sustainability 9, dignity 10, solidarity 3, human_oversight 9, robustness_security 21, inclusive_growth 14, physical_safety 10, human_robot_proximity 12, liability_for_physical_damage 3, autonomy_level_control 4, conformity_assessment_certification 5, dual_use_military 4 |
| principles coded 2 (sources) | transparency 13, justice_fairness 7, non_maleficence 2, responsibility_accountability 7, privacy 13, beneficence 1, freedom_autonomy 5, trust 2, sustainability 1, dignity 2, human_oversight 6, robustness_security 4, inclusive_growth 6, physical_safety 3, human_robot_proximity 5, liability_for_physical_damage 2, autonomy_level_control 2, dual_use_military 1 |

## 7. What the full run would cost
- From the pilot, cost per source is about $0.031 plus $0.014 per 10,000 characters of text (linear fit on the 50; excerpts are capped at about 110,000 characters).
- Applied to the 6,029 saved texts in the team's archives (median 8,851 bytes), that is about $0.062 per source: about **$314 for the 5,097 sources**, and about $353 with the 620 rejected drone, vehicle and robot sources.
- At 8 sources in parallel the pilot ran at about 2,791 sources an hour of model time, so the full run is roughly 2 hours.
