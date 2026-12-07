# Worldviews: a typology of governance documents (closed layer)

Fitted on 4568 normative main-corpus sources that express at least 3 principles (of 5279 normative sources). All statements describe this corpus only.

## Model choice

Compared NMF and k-means on a truncated SVD for k = 4..12 (20 subsample refits each for stability). Rule: keep models with stability (mean adjusted Rand index) at least 0.75 and no type below 2% of sources; within each method take the largest k whose cosine silhouette is within 0.01 of that method's best; then the method with the higher stability.
Chosen: **kmeans, k=7** (stability 0.90, silhouette 0.098). Alternatives: nmf k=4: stability 0.87, silhouette 0.075; nmf k=5: stability 0.94, silhouette 0.092; nmf k=6: stability 0.87, silhouette 0.087; nmf k=7: stability 0.81, silhouette 0.091; nmf k=8: stability 0.64, silhouette 0.087; nmf k=9: stability 0.64, silhouette 0.084; nmf k=10: stability 0.61, silhouette 0.087; nmf k=11: stability 0.69, silhouette 0.084; nmf k=12: stability 0.62, silhouette 0.082; kmeans k=4: stability 0.97, silhouette 0.104; kmeans k=5: stability 0.92, silhouette 0.095; kmeans k=6: stability 0.86, silhouette 0.094; kmeans k=7: stability 0.90, silhouette 0.098; kmeans k=8: stability 0.86, silhouette 0.080; kmeans k=9: stability 0.82, silhouette 0.085; kmeans k=10: stability 0.74, silhouette 0.085; kmeans k=11: stability 0.68, silhouette 0.090; kmeans k=12: stability 0.62, silhouette 0.093.
Silhouettes are low for all models: the types are regions of a continuum, not separated clusters.

## Types

- **T1: AI for sustainable development / Data governed for public benefit / Fair sharing of AI benefits** (n=1295, 28%). Highest lift: Global South voice and equity (12% vs 5%), AI for sustainable development (36% vs 16%), Data governed for public benefit (33% vs 15%), Fair sharing of AI benefits (32% vs 15%), Equitable access, no one left behind (45% vs 22%). Lowest: Fail-safe fallback to safe state (0% vs 6%), Safety of self-learning machines (0% vs 6%), Operate within defined conditions (0% vs 9%).
- **T2: Prohibit unacceptable AI practices / Special protection for children / Disclose AI interaction and content** (n=854, 19%). Highest lift: No sexual abuse imagery or deepfakes (16% vs 3%), Ban mass surveillance and emotion recognition (15% vs 3%), Prohibit unacceptable AI practices (30% vs 7%), Authorized, proportionate biometric surveillance (18% vs 4%), Special protection for children (31% vs 8%). Lowest: Dedicated law for autonomous machines (2% vs 9%), Liability for autonomous machine harms (1% vs 7%), Military advantage from AI and robots (1% vs 5%).
- **T3: Calibrated trust, no overreliance / Human makes the final decision / Honest information on automation limits** (n=794, 17%). Highest lift: Calibrated trust, no overreliance (39% vs 13%), Human makes the final decision (41% vs 15%), Right to a human alternative (8% vs 3%), Honest information on automation limits (30% vs 13%), Safety of self-learning machines (13% vs 6%). Lowest: Dedicated law for autonomous machines (0% vs 9%), Promote robotics, drone and AV industries (0% vs 14%), Mandatory insurance (1% vs 5%).
- **T4: Drones must not endanger people / Automated vehicles safer than human drivers / Human can take back control** (n=505, 11%). Highest lift: Human operator on board (15% vs 2%), Priority for vulnerable road users (12% vs 2%), Drones must not endanger people (28% vs 4%), Automated vehicles safer than human drivers (26% vs 4%), Accessible automated vehicles (8% vs 1%). Lowest: Creators' rights and human authorship (0% vs 5%), Protect democracy and information integrity (0% vs 11%), Compliance with international humanitarian law (0% vs 5%).
- **T5: No legal personhood for AI / Ethics built into machine behavior / Liability for autonomous machine harms** (n=501, 11%). Highest lift: Moral consideration for robots (8% vs 1%), No legal personhood for AI (22% vs 3%), Honest, respectful social robots (19% vs 3%), Dignity and consent of care recipients (15% vs 3%), Ethics built into machine behavior (30% vs 6%). Lowest: Public procurement conditions (0% vs 7%), National security (1% vs 13%), National technological and data sovereignty (2% vs 17%).
- **T6: Military advantage from AI and robots / Promote robotics, drone and AV industries / National security** (n=390, 9%). Highest lift: Military advantage from AI and robots (33% vs 5%), Promote robotics, drone and AV industries (66% vs 14%), National security (44% vs 13%), Occupational safety under automation (14% vs 5%), National technological and data sovereignty (41% vs 17%). Lowest: Preserve human autonomy (0% vs 14%), Right to contest and human review (0% vs 9%), Responsibility stays with humans (0% vs 14%).
- **T7: Prohibit unpredictable or anti-personnel weapons / Binding autonomous weapons treaty / Compliance with international humanitarian law** (n=229, 5%). Highest lift: Prohibit unpredictable or anti-personnel weapons (51% vs 3%), Binding autonomous weapons treaty (43% vs 2%), Compliance with international humanitarian law (91% vs 5%), No machine decision to kill (41% vs 2%), Responsible, accountable military AI (71% vs 4%). Lowest: Consent and data subject rights (0% vs 14%), Data minimization and privacy by design (0% vs 15%), Privacy around robots, vehicles and drones (0% vs 6%).

## Composition

- voice: chi-square 2091 (df 60), q < 1e-300, Cramer's V 0.28 (4558 sources, 11 groups).
- wb_region: chi-square 964 (df 48), q 1.2e-170, Cramer's V 0.19 (4481 sources, 9 groups).
- income: chi-square 468 (df 24), q 7.6e-84, Cramer's V 0.16 (4481 sources, 5 groups).
- period: chi-square 390 (df 24), q 8.3e-68, Cramer's V 0.17 (3538 sources, 5 groups).
- physical_or_general: chi-square 2342 (df 6), q < 1e-300, Cramer's V 0.72 (4568 sources, 2 groups).
- document_form: chi-square 4200 (df 78), q < 1e-300, Cramer's V 0.39 (4543 sources, 14 groups).
- legal_force: chi-square 1457 (df 18), q 1.3e-298, Cramer's V 0.33 (4568 sources, 4 groups).
- stance: chi-square 2816 (df 30), q < 1e-300, Cramer's V 0.35 (4568 sources, 6 groups).

## Co-occurrence

Strongest positive pairs: Meaningful human control over force + Compliance with international humanitarian law (phi 0.79, lift 17.2); Compliance with international humanitarian law + Responsible, accountable military AI (phi 0.76, lift 18.5); Meaningful human control over force + Responsible, accountable military AI (phi 0.72, lift 17.6); Compliance with international humanitarian law + International arms control of military AI (phi 0.68, lift 16.2); Prohibit unpredictable or anti-personnel weapons + Compliance with international humanitarian law (phi 0.66, lift 20.5).
Strongest negative pairs: Responsible and ethical AI vs Drones must not endanger people (phi -0.14); Prohibit unpredictable or anti-personnel weapons vs Promote innovation and competitiveness (phi -0.11); Non-discrimination and bias prevention vs Dedicated law for autonomous machines (phi -0.11).
Clustering principles by co-occurrence and cutting the tree into 16 groups agrees with the codebook families with ARI 0.06 (shuffled families: mean 0.00, 95th percentile 0.02). Mean phi within families 0.203, between 0.086.

## Thin voices (main corpus plus supplementary documents; every normative source assigned to its nearest type)

- professional body (n=24): T3 58%, T1 12% (main corpus: T3 16%, T1 29%).
- civil society (n=117): T2 49%, T7 21% (main corpus: T2 17%, T7 5%).
- labor (n=81): T2 43%, T1 23% (main corpus: T2 17%, T1 29%).
- faith (n=43): T5 47%, T7 21% (main corpus: T5 12%, T7 5%).
- indigenous (n=19): T2 42%, T3 21% (main corpus: T2 17%, T3 16%).
- multistakeholder (n=40): T1 40%, T3 18% (main corpus: T1 29%, T3 16%).

## Caveats

- Type names are working names built automatically from each type's highest-lift principles; they need review.
- Sources with fewer than 3 principles were not used to fit the types; they are assigned to their nearest type only in the thin-voice table.
- Counts below 5 in cross-tabulations are suppressed. Groups with fewer than 15 sources are dropped from the chi-square tests.
- Phi is computed over all normative sources; with many tests, the q values are Benjamini-Hochberg adjusted across pairs.
