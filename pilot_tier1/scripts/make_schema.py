#!/usr/bin/env python3
"""Write pilot_tier1/schema_tier1.json from the value lists in the Tier 1 codebook."""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def enum(*v): return {"type": "string", "enum": list(v)}
def arr(items, maxi=None):
    d = {"type": "array", "items": items}
    if maxi: d["maxItems"] = maxi
    return d
def obj(props, req=None):
    return {"type": "object", "additionalProperties": False, "properties": props, "required": req or list(props)}
CONF = enum("high", "medium", "low")
Q = {"type": "string"}
SYSTEMS = ["industrial_arm","cobot","warehouse_robot","delivery_robot","service_robot","household_robot","companion_robot","care_robot","surgical_robot","exoskeleton_or_prosthetic","humanoid","road_vehicle","drone","maritime_or_rail","farm_robot","space_or_extreme","autonomous_weapon","police_robot","other"]
TOOLS = ["risk_tiers","ban","licensing_or_registration","certification","standard_referenced","liability_rule","insurance","human_oversight","disclosure_or_labelling","data_rules","testing_permit_or_sandbox","incident_reporting","audit_or_impact_assessment","new_oversight_body","funding","training","international_cooperation","self_regulation_code","operating_limits","procurement","penalties_or_sanctions"]
PRINCIPLES = ["transparency","justice_fairness","non_maleficence","responsibility_accountability","privacy","beneficence","freedom_autonomy","trust","sustainability","dignity","solidarity","human_oversight","robustness_security","inclusive_growth","physical_safety","human_robot_proximity","liability_for_physical_damage","autonomy_level_control","conformity_assessment_certification","dual_use_military"]
TOPICS = ["ethics_general","civil_liability","criminal_liability","robot_personhood_or_rights","labour_and_employment","human_robot_interaction_social_effects","military_use","intellectual_property","consumer_protection","industrial_policy_and_innovation","research_ethics","children_and_vulnerable_groups","education_and_skills","tax_and_economic_policy","other"]
schema = obj({
 "page_quality": enum("full_document","partial_or_excerpt","landing_page","error_or_blocked","scanned_image"),
 "title_original": {"type": "string"}, "title_en": {"type": "string"}, "language": {"type": "string"},
 "issuers": arr(obj({"name": {"type":"string"}, "role": enum("lead","co_issuer"), "country": {"type":"string"}}), 3),
 "issuer_type": enum("government_executive","legislature","regulator","court","subnational_government","international_body","standards_body","company","industry_association","academic","ngo","think_tank","news_media","professional_body","other","unknown"),
 "ai_body_or_sector_regulator": enum("horizontal_ai_body","sector_regulator","neither","not_applicable"),
 "jurisdictions": arr({"type":"string"}, 30), "countries_discussed": arr({"type":"string"}, 10),
 "jurisdiction_level": enum("international","regional","national","subnational","not_applicable"),
 "document_form": enum("statute","regulation","treaty","court_decision","bill","consultation","strategy","guideline","ethical_framework","standard","report","paper","news","web_page","other"),
 "is_governance_document": obj({"value": {"type":"boolean"}, "quote": Q, "confidence": CONF}),
 "legal_force": obj({"value": enum("binding","voluntary","draft_or_consultation","not_applicable"), "quote": Q, "confidence": CONF}),
 "status": obj({"value": enum("proposal_or_draft","consultation","adopted_not_in_force","in_force","superseded_or_repealed","withdrawn","not_stated","not_applicable"), "quote": Q, "confidence": CONF}),
 "date_issued": {"type":"string"}, "date_precision": enum("day","month","year","unknown"), "date_basis": enum("stated","inferred","unknown"),
 "physical_ai": obj({"system_types": arr(enum(*SYSTEMS)), "main_type": enum(*(SYSTEMS+["none"])), "quote": Q, "confidence": CONF}),
 "embodiment": enum("physical","software_only","mixed","none"),
 "physical_ai_relevance": enum("central","relevant","passing","irrelevant"),
 "ai_scope": enum("physical_ai_specific","general_ai_with_physical_provisions","general_ai_only","not_ai"),
 "wider_ai_categories": arr(enum("robotics_and_autonomous_systems","foundation_models_and_generative_ai","automated_decision_systems","biometrics_and_surveillance","defence_and_security_ai","ai_in_general")),
 "approach": enum("ai_wide","sectoral","both","not_applicable"),
 "governance_tools": arr(obj({"tool": enum(*TOOLS), "quote": Q, "confidence": CONF})),
 "sectors": arr(enum("healthcare","elder_care","manufacturing","transport","agriculture","defence","public_administration","education","finance","retail","construction","energy","home","research","cross_sector")),
 "principles": obj({p: {"type":"integer","enum":[0,1,2]} for p in PRINCIPLES}),
 "principle_quotes": arr(obj({"principle": enum(*PRINCIPLES), "quote": Q})),
 "governance_topics": arr(enum(*TOPICS)), "primary_topic": enum(*(TOPICS+["none"])),
 "stated_aims": arr(enum("promoting_industry","managing_risk","protecting_rights","national_security","competitiveness","public_service_improvement","other")),
 "instruments_cited": arr({"type":"string"}, 15),
 "faith_or_religious_perspective": {"type":"boolean"},
 "summary_en": {"type":"string"}, "key_provisions": arr({"type":"string"}, 5),
})
json.dump(schema, open(os.path.join(HERE, "schema_tier1.json"), "w"), indent=1)
print("fields:", len(schema["properties"]))
