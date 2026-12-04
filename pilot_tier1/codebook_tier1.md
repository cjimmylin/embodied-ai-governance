# Tier 1 codebook (pilot, 4 December 2026)

[Project hub](https://cjimmylin.github.io/embodied-ai-governance/docs/index.html)

This codebook is for one pass of a language model over every source in the AI-governance database. It follows the Tier 1 fields in the sheet "Annotation fields with recommendations" (4 Dec 2026), with the changes recommended there:

- quotes and confidence only on key fields;
- the legal force values simplified;
- the status list merged;
- "penalties or sanctions" added to the governance tools;
- governance topics trimmed so that nothing is coded both as a topic and as a principle or tool.

Fields in Tiers 0, 2 and 3 are not coded here.

## How to code

You read one document: a law, regulation, strategy, guideline, standard, report, research paper, news item or web page. You return one JSON object that follows the schema.

- Code what the text says, not what you know about the document from elsewhere. Background knowledge may be used only to recognise the issuer, the jurisdiction or the genre.
- If the text does not say, use the "not stated" or "unknown" value. Never guess a date.
- **Key fields** carry a `quote` and a `confidence`:
  - `is_governance_document`, `legal_force`, `status`, `physical_ai`, `governance_tools`, and principles coded 2.
  - The quote is copied word for word from the text, in the text's own language, at most 40 words. It is the passage that best supports the value.
  - Leave the quote empty only when the value is "not stated" or "not applicable".
  - Confidence is `high`, `medium` or `low`.
- If the page is a landing page, an error page or a blocked page, code `page_quality` and what you can see (title, issuer, form). Set the content fields to their empty or "not stated" values.

## Fields

### Identity

- **`page_quality`**
  - `full_document`
  - `partial_or_excerpt`: an abstract only, a truncated text, or a summary page.
  - `landing_page`: navigation, catalogue, search or portal page with little content.
  - `error_or_blocked`: a bot wall, 403, or "page not found".
  - `scanned_image`: a scan or image with little readable text.
- **`title_original`**: the title in its own language. **`title_en`**: an English title (the same as the original if it is already English).
- **`language`**: the main language of the text, as an ISO 639-1 code.

### Issuer and jurisdiction

- **`issuers`**: up to 3 organisations that issued or wrote the document, each with:
  - `name`
  - `role`: `lead` or `co_issuer`
  - `country`: ISO 3166-1 alpha-2, `EU` for EU bodies, or `INT` for international bodies.
  - For research papers, give the authors' main institution, or the publisher if no institution appears.
- **`issuer_type`**, for the lead issuer:
  - `government_executive`: ministries, cabinet, president's office, national AI office.
  - `legislature`: parliament, congress, committees.
  - `regulator`: an independent or sector regulator or agency.
  - `court`
  - `subnational_government`: state, province, city.
  - `international_body`: UN agencies, OECD, EU institutions, African Union, Council of Europe.
  - `standards_body`, `company`, `industry_association`, `academic`, `ngo`, `think_tank`, `news_media`, `professional_body`, `other`, `unknown`.
  - Outlets such as The Conversation are `news_media` even when an academic writes.
- **`ai_body_or_sector_regulator`**:
  - `horizontal_ai_body`: a body whose remit is AI across sectors, such as a national AI office or AI safety institute.
  - `sector_regulator`: aviation, transport, health or medical devices, financial and so on.
  - `neither`
  - `not_applicable`: the issuer is not a public body.
- **`jurisdictions`**: where the document applies, as ISO alpha-2 codes. Use `EU` for EU-wide instruments and `INT` for global or multilateral instruments.
  - For a research paper, give the jurisdiction whose law or policy it analyses. Leave the list empty if none.
  - Keep this apart from **`countries_discussed`**: countries the text discusses or compares without the document applying there (up to 10).
- **`jurisdiction_level`**: `international`, `regional` (EU, AU, ASEAN and so on), `national`, `subnational`, `not_applicable`.

### Form, force and time

- **`document_form`**: decide from the document's own form, not its topic. A news story about a law is `news`.
  - `statute` (an act or law passed by a legislature)
  - `regulation` (a decree, regulation, order, circular or rule made by the executive or a regulator)
  - `treaty`
  - `court_decision`
  - `bill` (a proposed law)
  - `consultation` (a consultation paper, white paper or call for comment)
  - `strategy` (a national strategy, action plan or roadmap)
  - `guideline` (guidance, code of practice, toolkit or procurement policy)
  - `ethical_framework` (principles, charter, declaration or recommendation)
  - `standard`
  - `report` (a report, review, inquiry or study by a public body, NGO or company)
  - `paper` (a research article, preprint, book chapter or thesis)
  - `news` (news, a press release or an announcement)
  - `web_page` (an informational page that does not reproduce an instrument)
  - `other`
- **`is_governance_document`** (key field): true only if the document itself governs or prescribes. That covers laws, regulations, standards, guidelines, strategies, principles, recommendations, court rules, procurement policies and bills. A paper, report or news story about such an instrument is false. A government page that reproduces the instrument's content is true.
- **`legal_force`** (key field):
  - `binding`: law, regulation, treaty or court decision that creates obligations.
  - `voluntary`: strategies, guidelines, principles, recommendations, and standards unless a law makes them mandatory.
  - `draft_or_consultation`: bills, proposals and consultations.
  - `not_applicable`: papers, reports, news and web pages that do not reproduce an instrument.
  - Decide from the text, not from the document form alone. For example, a "guideline" that the text says is mandatory is `binding`.
- **`status`** (key field):
  - `proposal_or_draft`, `consultation`, `adopted_not_in_force`, `in_force`, `superseded_or_repealed`, `withdrawn`
  - `not_stated`: a governance document whose status the text does not show.
  - `not_applicable`: not a governance document.
  - A published strategy, guideline or standard that is still current is `in_force`.
- **`date_issued`**: the date the document was issued or published, as `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. Use an empty string if unknown.
  - `date_precision`: `day`, `month`, `year`, `unknown`.
  - `date_basis`: `stated` (explicit in the text), `inferred` (from the latest dated event or citation), `unknown`.

### Physical AI

- **`physical_ai`** (key field), with:
  - **`system_types`**: physical AI systems the document substantively covers, from: `industrial_arm`, `cobot`, `warehouse_robot`, `delivery_robot`, `service_robot`, `household_robot`, `companion_robot`, `care_robot`, `surgical_robot`, `exoskeleton_or_prosthetic`, `humanoid`, `road_vehicle`, `drone`, `maritime_or_rail`, `farm_robot`, `space_or_extreme`, `autonomous_weapon`, `police_robot`, `other`.
    - Code from substantive treatment, not one incidental word. A general AI law that defines robots but has no robot provisions gets an empty list.
    - Autonomous or remotely piloted vehicles, aircraft and weapons count even when the text does not say "AI".
  - **`main_type`**: the most central one, or `none`.
  - **`quote`** and **`confidence`**.
- **`embodiment`**:
  - `physical`: physical robots or machines.
  - `software_only`: trading bots, RPA, robo-advisors and chatbots called "robots".
  - `mixed`
  - `none`
- **`physical_ai_relevance`**:
  - `central`: mainly about governing physical AI.
  - `relevant`: physical AI is a substantial theme.
  - `passing`: mentioned briefly.
  - `irrelevant`
- **`ai_scope`**:
  - `physical_ai_specific`: about robots, autonomous vehicles, drones and so on.
  - `general_ai_with_physical_provisions`: a general AI instrument with specific provisions on physical systems.
  - `general_ai_only`
  - `not_ai`: for example a drone law that never addresses autonomy or AI. Use this only if the document addresses neither AI nor autonomous operation.
- **`wider_ai_categories`**: the kinds of AI the document addresses, several allowed. Values: `robotics_and_autonomous_systems`, `foundation_models_and_generative_ai`, `automated_decision_systems`, `biometrics_and_surveillance`, `defence_and_security_ai`, `ai_in_general`. Use `ai_in_general` when no specific kind is singled out.
- **`approach`** (governance documents only):
  - `ai_wide`: an AI-wide law or framework.
  - `sectoral`: rules inside sector law, such as aviation, road traffic or medical devices.
  - `both`
  - `not_applicable`

### What it does

- **`governance_tools`** (key field, governance documents only): each tool the document uses or requires, with a quote. Leave the list empty if none.
  - Values: `risk_tiers`, `ban`, `licensing_or_registration`, `certification`, `standard_referenced`, `liability_rule`, `insurance`, `human_oversight`, `disclosure_or_labelling`, `data_rules`, `testing_permit_or_sandbox`, `incident_reporting`, `audit_or_impact_assessment`, `new_oversight_body`, `funding`, `training`, `international_cooperation`, `self_regulation_code`, `operating_limits`, `procurement`, `penalties_or_sanctions`.
  - Code a tool only if the document itself sets it up, requires it or commits to it. A paper recommending a tool does not count.
- **`sectors`**: sectors the document substantively addresses, several allowed: `healthcare`, `elder_care`, `manufacturing`, `transport`, `agriculture`, `defence`, `public_administration`, `education`, `finance`, `retail`, `construction`, `energy`, `home`, `research`, `cross_sector`.

### Values and aims

- **`principles`**: for each principle give 0 (absent), 1 (mentioned in passing) or 2 (a required element, a dedicated section, or a central argument).
  - Core principles, following Jobin et al. (2019) and the OECD AI Principles: `transparency`, `justice_fairness`, `non_maleficence`, `responsibility_accountability`, `privacy`, `beneficence`, `freedom_autonomy`, `trust`, `sustainability`, `dignity`, `solidarity`, `human_oversight`, `robustness_security`, `inclusive_growth`.
  - Physical AI extensions: `physical_safety`, `human_robot_proximity`, `liability_for_physical_damage`, `autonomy_level_control`, `conformity_assessment_certification`, `dual_use_military`.
- **`principle_quotes`**: one quote for each principle coded 2.
- **`governance_topics`**: what the document substantively addresses beyond the principles and tools above, several allowed: `ethics_general`, `civil_liability`, `criminal_liability`, `robot_personhood_or_rights`, `labour_and_employment`, `human_robot_interaction_social_effects`, `military_use`, `intellectual_property`, `consumer_protection`, `industrial_policy_and_innovation`, `research_ethics`, `children_and_vulnerable_groups`, `education_and_skills`, `tax_and_economic_policy`, `other`.
  - Privacy, transparency, fairness, human oversight, safety, dignity, trust, sustainability and security are coded as principles. Certification, standards and risk tiers are coded as tools.
  - **`primary_topic`**: the most central topic, or `none`.
- **`stated_aims`**: the aims the document states for itself, several allowed: `promoting_industry`, `managing_risk`, `protecting_rights`, `national_security`, `competitiveness`, `public_service_improvement`, `other`. Leave the list empty for papers and news.
- **`instruments_cited`**: canonical names of laws, standards and frameworks the document cites or relies on (up to 15), for example "EU AI Act", "ISO 10218", "OECD AI Principles", "GDPR".
- **`faith_or_religious_perspective`**: true if the document argues from a religious or faith perspective.

### Summary

- **`summary_en`**: at most 60 words, in English: what the document is and its main governance point.
- **`key_provisions`**: up to 5 short English statements of the main provisions (instruments) or claims (papers, reports).
