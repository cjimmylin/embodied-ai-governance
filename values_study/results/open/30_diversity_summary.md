# Diversity of views (open layer)

Main corpus: 6765 sources, of which 5305 (78%) express at least one principle (normative). Voice analyses use the main corpus plus supplementary documents (5556 normative sources). Groups with fewer than 15 sources are marked 'n too small'. All statements describe this corpus only.

## Findings

- **Saturation.** In this corpus 128 of the 128 codebook principles are expressed; the Chao2 estimate of total richness is 128.0 and sample coverage 1.0000. 95% of the observed principles are reached after about 217 randomly ordered sources.
- Physical sources (n=2129): 127 principles observed, Chao2 127.0, 95% of observed reached after about 205 sources.
- General sources (n=3176): 125 principles observed, Chao2 126.0, 95% of observed reached after about 616 sources.
- **Breadth.** A normative source expresses on average 7.5 principles from 5.0 families (physical 7.5, general 7.5).
- Breadth by voice ranges from 6.1 principles per source (regulator, n=488) to 11.3 (multistakeholder, n=41).
- **Rarefied richness.** In 20 random normative sources, voices express from 52.8 principles (standards body) to 83.0 (think tank); Hill order 1 at 20 sources ranges 38.8 to 66.8.
- By region, rarefied richness at 20 sources ranges from 65.7 (International) to 76.0 (South Asia); Pielou evenness 0.89 to 0.94.
- **PERMANOVA, voice:** pseudo-F 5.6, R-squared 0.020, p 0.003 (2500 sources, 10 groups, 300 permutations); test of equal dispersions F 22.0, p 2.3e-36.
- **PERMANOVA, wb_region:** pseudo-F 4.4, R-squared 0.014, p 0.003 (2500 sources, 9 groups, 300 permutations); test of equal dispersions F 18.7, p 1.5e-27.
- **PERMANOVA, period:** pseudo-F 4.3, R-squared 0.007, p 0.003 (2500 sources, 5 groups, 300 permutations); test of equal dispersions F 0.9, p 0.43.
- **PERMANOVA, physical:** pseudo-F 51.6, R-squared 0.020, p 0.003 (2500 sources, 2 groups, 300 permutations); test of equal dispersions F 131.3, p 1.2e-29.
- **PERMANOVA, voice within physical sources:** pseudo-F 17.3, R-squared 0.041, p 0.003 (2049 sources, 6 groups, 300 permutations); test of equal dispersions F 101.1, p 1.9e-95.
- **Beta diversity.** Most similar voice profiles: government and intergovernmental (Bray-Curtis 0.18); most different: regulator and faith (0.65).
- **Leave one voice out.** without government (n=2403) 34 principles lose more than half their sources and Hill order 1 moves from 94.9 to 95.0; without academia (n=1264) 9 principles lose more than half their sources and Hill order 1 moves from 94.9 to 91.7; without faith (n=44) 2 principles lose more than half their sources and Hill order 1 moves from 94.9 to 94.5; without labor (n=81) 1 principles lose more than half their sources and Hill order 1 moves from 94.9 to 93.9.
- Thin voices: faith (n=44): 2 principles more than halved (Religious ministry stays human; AI use faithful to religious teaching); labor (n=81): 1 principles more than halved (Collective bargaining over technology); civil society (n=117): 0 principles more than halved; indigenous (n=19): 0 principles more than halved.
- **Concentration.** Principles (at least 40 sources) most concentrated in one kind of voice after adjusting for voice size: Worker data rights and monitoring limits (top: labor, 76% of size-adjusted prevalence); Worker consultation on workplace AI (top: labor, 68% of size-adjusted prevalence); Workers share automation gains (top: labor, 63% of size-adjusted prevalence); Human operator on board (top: labor, 64% of size-adjusted prevalence); Workers' rights under algorithmic management (top: labor, 64% of size-adjusted prevalence).

## Caveats

- Richness counts depend on the codebook: with a closed list of principles, richness saturates at the codebook size, so the informative quantities are rarefied richness, evenness (Hill 1 and 2) and the distances between profiles.
- Raw Herfindahl indices mostly reflect how many sources each voice has in the corpus; the size-adjusted index divides by group size (it is computed on voice prevalences, voices with at least 30 sources).
- PERMANOVA is sensitive to differences in dispersion as well as location; the dispersion test is reported alongside. Tests use a random sample of at most 2500 sources and groups with at least 30 sources.
- Leave-one-out losses scale with the size of the removed group; thin voices are few in this corpus by construction.
- Sources are not independent (several per organisation); the diversity estimates treat sources as sampling units.
