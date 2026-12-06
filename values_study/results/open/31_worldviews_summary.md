# Worldviews: a typology of governance documents (open layer)

Fitted on 4607 normative main-corpus sources that express at least 3 principles (of 5305 normative sources). All statements describe this corpus only.

## Model choice

Compared NMF and k-means on a truncated SVD for k = 4..12 (20 subsample refits each for stability). Rule: keep models with stability (mean adjusted Rand index) at least 0.75 and no type below 2% of sources; within each method take the largest k whose cosine silhouette is within 0.01 of that method's best; then the method with the higher stability.
Chosen: **nmf, k=7** (stability 0.83, silhouette 0.070). Alternatives: nmf k=4: stability 0.96, silhouette 0.075; nmf k=5: stability 0.94, silhouette 0.070; nmf k=6: stability 0.84, silhouette 0.075; nmf k=7: stability 0.83, silhouette 0.070; nmf k=8: stability 0.65, silhouette 0.070; nmf k=9: stability 0.70, silhouette 0.069; nmf k=10: stability 0.66, silhouette 0.068; nmf k=11: stability 0.52, silhouette 0.074; nmf k=12: stability 0.58, silhouette 0.061; kmeans k=4: stability 0.95, silhouette 0.079; kmeans k=5: stability 0.92, silhouette 0.084; kmeans k=6: stability 0.86, silhouette 0.084; kmeans k=7: stability 0.80, silhouette 0.084; kmeans k=8: stability 0.72, silhouette 0.079; kmeans k=9: stability 0.63, silhouette 0.085; kmeans k=10: stability 0.58, silhouette 0.091; kmeans k=11: stability 0.60, silhouette 0.088; kmeans k=12: stability 0.63, silhouette 0.092.
Silhouettes are low for all models: the types are regions of a continuum, not separated clusters.

## Types

- **T1: National technological and data sovereignty / Promote innovation and competitiveness / Equitable access, no one left behind** (n=1082, 23%). Highest lift: Global South voice and equity (10% vs 3%), Fair sharing of AI benefits (20% vs 7%), AI for sustainable development (13% vs 5%), National technological and data sovereignty (26% vs 9%), Culturally grounded AI and ethics (13% vs 5%). Lowest: Meaningful human control over force (0% vs 6%), Privacy around robots, vehicles and drones (0% vs 6%), Compliance with international humanitarian law (0% vs 5%).
- **T2: Innovation-friendly, proportionate regulation / Balance innovation and protection / Adapt law to new technology** (n=791, 17%). Highest lift: Prohibit unacceptable AI practices (15% vs 4%), Innovation-friendly, proportionate regulation (35% vs 10%), No sexual abuse imagery or deepfakes (7% vs 2%), Balance innovation and protection (41% vs 12%), Adapt law to new technology (30% vs 9%). Lowest: Meaningful human control over force (0% vs 6%), Responsible, accountable military AI (1% vs 5%), Compliance with international humanitarian law (1% vs 5%).
- **T3: Data minimization and privacy by design / Human makes the final decision / Consent and data subject rights** (n=735, 16%). Highest lift: Data minimization and privacy by design (40% vs 9%), Human makes the final decision (48% vs 12%), Consent and data subject rights (34% vs 9%), Right to contest and human review (24% vs 7%), Right to a human alternative (8% vs 2%). Lowest: Compliance with international humanitarian law (0% vs 5%), Responsible, accountable military AI (0% vs 5%), Promote robotics, drone and AV industries (0% vs 8%).
- **T4: Honest, respectful social robots / Ethics built into machine behavior / Physical safety of people near machines** (n=718, 16%). Highest lift: Honest, respectful social robots (28% vs 5%), Dignity and consent of care recipients (20% vs 4%), Right to human contact in care (12% vs 2%), Ethics built into machine behavior (22% vs 4%), Moral consideration for robots (8% vs 2%). Lowest: Responsible, accountable military AI (0% vs 5%), Compliance with international humanitarian law (0% vs 5%), Lawful, transparent government AI (1% vs 7%).
- **T5: Drones must not endanger people / Automated vehicles safer than human drivers / Human can take back control** (n=618, 13%). Highest lift: Accessible automated vehicles (6% vs 1%), Drones must not endanger people (30% vs 4%), Priority for vulnerable road users (10% vs 2%), Human operator on board (9% vs 1%), Automated mobility for public benefit (7% vs 1%). Lowest: Compliance with international humanitarian law (0% vs 5%), Responsible, accountable military AI (0% vs 5%), Respect for human dignity (0% vs 6%).
- **T6: Traceable and auditable operation / Explainable AI decisions / Lifecycle testing and monitoring** (n=352, 8%). Highest lift: Safety of self-learning machines (11% vs 3%), Traceable and auditable operation (26% vs 7%), Explainable AI decisions (55% vs 15%), Lifecycle testing and monitoring (49% vs 14%), Clear accountability for AI outcomes (50% vs 16%). Lowest: Meaningful human control over force (0% vs 6%), Compliance with international humanitarian law (0% vs 5%), Authorization, licensing and registration (0% vs 8%).
- **T7: Prohibit unpredictable or anti-personnel weapons / Binding autonomous weapons treaty / Compliance with international humanitarian law** (n=311, 7%). Highest lift: Prohibit unpredictable or anti-personnel weapons (39% vs 3%), Binding autonomous weapons treaty (28% vs 2%), Compliance with international humanitarian law (75% vs 5%), Responsible, accountable military AI (73% vs 5%), Meaningful human control over force (76% vs 6%). Lowest: Consent and data subject rights (0% vs 9%), AI to improve public services (0% vs 6%), Data minimization and privacy by design (1% vs 9%).

## Composition

- voice: chi-square 1778 (df 60), q < 1e-300, Cramer's V 0.25 (4596 sources, 11 groups).
- wb_region: chi-square 655 (df 48), q 1.9e-107, Cramer's V 0.16 (4516 sources, 9 groups).
- income: chi-square 311 (df 24), q 8.6e-52, Cramer's V 0.13 (4516 sources, 5 groups).
- period: chi-square 351 (df 24), q 1.1e-59, Cramer's V 0.16 (3545 sources, 5 groups).
- physical_or_general: chi-square 2404 (df 6), q < 1e-300, Cramer's V 0.72 (4607 sources, 2 groups).
- document_form: chi-square 2795 (df 78), q < 1e-300, Cramer's V 0.32 (4582 sources, 14 groups).
- legal_force: chi-square 915 (df 18), q 1.9e-182, Cramer's V 0.26 (4607 sources, 4 groups).
- stance: chi-square 1560 (df 30), q 1.4e-309, Cramer's V 0.26 (4607 sources, 6 groups).

## Co-occurrence

Strongest positive pairs: Meaningful human control over force + Compliance with international humanitarian law (phi 0.74, lift 15.2); Compliance with international humanitarian law + Responsible, accountable military AI (phi 0.68, lift 14.7); Meaningful human control over force + Responsible, accountable military AI (phi 0.68, lift 14.3); Prohibit unpredictable or anti-personnel weapons + Compliance with international humanitarian law (phi 0.63, lift 19.2); Meaningful human control over force + Prohibit unpredictable or anti-personnel weapons (phi 0.59, lift 17.7).
Strongest negative pairs: Responsible and ethical AI vs Authorization, licensing and registration (phi -0.13); Non-discrimination and bias prevention vs Promote robotics, drone and AV industries (phi -0.13); Non-discrimination and bias prevention vs Authorization, licensing and registration (phi -0.12).
Clustering principles by co-occurrence and cutting the tree into 16 groups agrees with the codebook families with ARI 0.22 (shuffled families: mean 0.00, 95th percentile 0.02). Mean phi within families 0.085, between 0.010.

## Thin voices (main corpus plus supplementary documents; every normative source assigned to its nearest type)

- professional body (n=24): T4 33%, T3 25% (main corpus: T4 16%, T3 15%).
- civil society (n=117): T7 23%, T3 20% (main corpus: T7 7%, T3 15%).
- labor (n=81): T1 35%, T3 22% (main corpus: T1 24%, T3 15%).
- faith (n=44): T1 34%, T4 23% (main corpus: T1 24%, T4 16%).
- indigenous (n=19): T1 42%, T2 37% (main corpus: T1 24%, T2 17%).
- multistakeholder (n=41): T1 32%, T4 24% (main corpus: T1 24%, T4 16%).

## Caveats

- Type names are working names built automatically from each type's highest-lift principles; they need review.
- Sources with fewer than 3 principles were not used to fit the types; they are assigned to their nearest type only in the thin-voice table.
- Counts below 5 in cross-tabulations are suppressed. Groups with fewer than 15 sources are dropped from the chi-square tests.
- Phi is computed over all normative sources; with many tests, the q values are Benjamini-Hochberg adjusted across pairs.
