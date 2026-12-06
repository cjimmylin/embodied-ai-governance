#!/usr/bin/env python3
"""Write values_study/schema_pass1.json from the value lists in codebook_pass1.md."""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def enum(*v): return {"type": "string", "enum": list(v)}
def arr(items, maxi=None):
    d = {"type": "array", "items": items}
    if maxi: d["maxItems"] = maxi
    return d
def obj(props): return {"type": "object", "additionalProperties": False, "properties": props, "required": list(props)}
S = {"type": "string"}

ISSUER_TYPES = ["national_government", "legislature", "regulator_or_agency", "court", "subnational_government", "intergovernmental_body",
                "standards_body", "company", "industry_association", "academic", "think_tank", "civil_society", "labor_union", "faith_body",
                "professional_body", "multistakeholder_initiative", "news_media", "individual_or_other", "unknown"]
DISCIPLINES = ["engineering_and_computer_science", "law", "philosophy_and_ethics", "social_science", "medicine_and_health",
               "economics_and_business", "policy_studies", "theology_and_religious_studies", "interdisciplinary", "unclear", "not_applicable"]
FORMS = ["law_or_regulation", "bill_or_draft_law", "treaty_or_international_instrument", "court_decision", "strategy_or_plan",
         "policy_or_white_paper", "guideline_or_code", "principles_or_ethics_framework", "declaration_or_statement", "technical_standard",
         "report", "academic_paper", "submission_or_testimony", "news_or_press_release", "commentary_or_blog", "web_page", "other"]
SYSTEMS = ["industrial_arm", "cobot", "warehouse_robot", "delivery_robot", "service_robot", "household_robot", "companion_robot", "care_robot",
           "surgical_robot", "exoskeleton_or_prosthetic", "humanoid", "road_vehicle", "drone", "maritime_or_rail", "farm_robot",
           "space_or_extreme", "autonomous_weapon", "police_or_security_robot", "robots_in_general", "other"]
SECTORS = ["healthcare", "elder_and_social_care", "manufacturing", "logistics_and_warehousing", "transport", "agriculture", "defence",
           "policing_and_security", "public_administration", "education", "finance", "retail_and_hospitality", "construction_and_mining",
           "energy", "home_and_consumer", "research", "cross_sector"]
FRAMINGS = ["tool_or_product", "coworker_or_collaborator", "companion_or_carer", "autonomous_agent", "weapon_or_threat", "infrastructure",
            "economic_engine", "not_applicable"]
MODES = ["binding_obligation", "commitment", "recommendation", "value_statement", "analysis", "critique", "reported"]
KINDS = ["ethical_value", "right_or_entitlement", "governance_principle", "technical_requirement", "procedural_requirement", "policy_goal"]
BEARERS = ["developers_or_manufacturers", "deployers_or_operators", "employers", "users", "governments_or_regulators",
           "international_community", "researchers", "everyone_or_society", "not_specified"]
FOUNDATIONS = ["human_rights", "safety_and_risk_management", "consumer_and_product_law", "economic_growth_and_innovation",
               "national_security_and_sovereignty", "democracy_and_rule_of_law", "international_humanitarian_law",
               "labor_rights_and_decent_work", "professional_or_research_ethics", "philosophical_ethics", "religious_or_spiritual_tradition",
               "indigenous_or_communitarian_worldview", "social_harmony_and_collective_good", "care_and_relational_ethics",
               "sustainability_and_environment", "none_stated"]
STANCES = ["promotional", "balanced", "precautionary", "prohibitive", "critical_of_governance", "descriptive"]
HARMS = ["physical_injury_or_death", "property_damage", "privacy_and_surveillance", "discrimination_and_bias", "job_loss_and_work_quality",
         "deception_and_manipulation", "loss_of_human_control", "psychological_and_emotional_harm", "security_and_misuse",
         "armed_conflict_and_use_of_force", "environmental_harm", "inequality_and_concentration_of_power",
         "erosion_of_dignity_or_human_relationships", "accountability_gaps", "catastrophic_or_existential_risk"]
GROUPS = ["general_public", "users_and_consumers", "workers", "patients_and_care_recipients", "children", "older_persons",
          "persons_with_disabilities", "women_and_gender_minorities", "bystanders_and_road_users", "civilians_in_conflict",
          "marginalised_communities", "indigenous_peoples", "low_and_middle_income_countries", "future_generations",
          "animals_and_environment", "businesses_and_innovators"]
TOOLS = ["risk_tiers", "ban_or_moratorium", "licensing_or_registration", "certification_or_conformity_assessment", "technical_standards",
         "liability_rule", "insurance", "human_oversight", "disclosure_or_labelling", "data_rules", "testing_permit_or_sandbox",
         "incident_reporting", "audit_or_impact_assessment", "oversight_body", "funding_and_incentives", "training_and_skills",
         "international_cooperation", "voluntary_code", "operating_limits", "public_procurement_rules", "penalties",
         "worker_or_public_participation", "treaty_or_international_law"]
PARTICIPANTS = ["governments", "industry", "technical_experts", "academia", "civil_society", "workers_and_unions",
                "affected_communities_and_public", "faith_communities", "indigenous_peoples", "international_bodies", "not_addressed"]

schema = obj({
    "page_quality": enum("full_document", "partial_or_excerpt", "abstract_only", "landing_or_listing", "error_or_blocked"),
    "language": S, "title_en": S, "summary_en": S,
    "about_ai": enum("yes", "partly", "no"),
    "issuers": arr(obj({"name": S, "country": S}), 3),
    "issuer_type": enum(*ISSUER_TYPES),
    "author_discipline": enum(*DISCIPLINES),
    "jurisdictions": arr(S, 30),
    "jurisdiction_level": enum("international", "regional", "national", "subnational", "not_applicable"),
    "document_form": enum(*FORMS),
    "is_governance_document": {"type": "boolean"},
    "legal_force": enum("binding", "voluntary", "draft_or_proposed", "not_applicable"),
    "date_issued": S,
    "physical_ai_relevance": enum("central", "relevant", "passing", "irrelevant"),
    "physical_ai_types": arr(enum(*SYSTEMS)),
    "ai_scope": enum("physical_ai_specific", "general_ai_with_physical_provisions", "general_ai_only", "not_ai"),
    "sectors": arr(enum(*SECTORS)),
    "robot_framing": arr(enum(*FRAMINGS), 2),
    "principles": arr(obj({
        "label": S, "statement": S, "quote": S,
        "salience": enum("core", "supporting", "mentioned"),
        "mode": enum(*MODES), "kind": enum(*KINDS),
        "physical_specific": {"type": "boolean"},
        "duty_bearer": enum(*BEARERS)}), 12),
    "normative_foundations": arr(enum(*FOUNDATIONS), 4),
    "stance": enum(*STANCES),
    "harms_addressed": arr(enum(*HARMS)),
    "protected_groups": arr(enum(*GROUPS)),
    "governance_tools": arr(enum(*TOOLS)),
    "participation": arr(enum(*PARTICIPANTS)),
    "tensions": arr(obj({"between": S, "how_resolved": S}), 3),
    "gaps_named": arr(S, 3),
    "instruments_cited": arr(S, 10),
})
if __name__ == "__main__":
    json.dump(schema, open(os.path.join(HERE, "schema_pass1.json"), "w"), indent=1)
    print("fields:", len(schema["properties"]))
