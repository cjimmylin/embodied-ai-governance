# Robustness (closed layer)

## Prevalence under alternative source sets

Shares are among sources that express at least one principle. Spearman correlation of the principle ranking with the default (main corpus; physical3 against physical); principles moving more than 15 ranks:

- main_all (n = 6384): rho = 0.997; 0 moves
- both_sets (n = 4601): rho = 0.999; 0 moves
- governance (n = 1740): rho = 0.975; 8 moves: Ethics built into machine behavior (+23), Drones must not endanger people (-17), Liability for autonomous machine harms (+17), Human can take back control (-16)
- full documents (n = 4620): rho = 0.997; 0 moves
- English (n = 3928): rho = 0.996; 1 moves: Prohibit unacceptable AI practices (+17)
- other languages (n = 1351): rho = 0.980; 6 moves: Ban mass surveillance and emotion recognition (-26), Calibrated trust, no overreliance (+20), Prohibit unacceptable AI practices (-18), Public trust in AI (+18)
- untruncated texts (n = 4729): rho = 0.997; 0 moves
- organisation level (n = 3108): rho = 0.994; 1 moves: Uniform national rules (+17)
- hosts capped at 20 (n = 4795): rho = 0.998; 0 moves
- physical3 (n = 1822): rho = 0.990; 1 moves: Respect for human dignity (+20)

## Physical versus general log odds ratios

Default: 2018 physical vs 3261 general sources; physical3: 1822 physical sources; organisation level: 1440 host groups with physical sources vs 1833 with general sources.
- physical3: Pearson r = 0.991, Spearman rho = 0.988; 5 sign changes, 0 of them significant (q < 0.05) under both (sign changes among non-significant: Prevent misuse and malicious use, Augment, not replace, workers, Worker consultation on workplace AI, Worker data rights and monitoring limits, Participatory co-design with affected people)
- organisation: Pearson r = 0.996, Spearman rho = 0.990; 9 sign changes, 0 of them significant (q < 0.05) under both (sign changes among non-significant: Prevent misuse and malicious use, Cybersecurity of AI and machines, Traceable and auditable operation, Augment, not replace, workers, Protect jobs against automation, Worker consultation on workplace AI)

## Length

Spearman correlation between text length (words) and number of principles coded, main corpus: rho = 0.54 (n = 5279). Principles per source by length tercile: short 6.4 (median 5), medium 13.0 (median 11), long 21.2 (median 19).
Among the 20 most common principles, long/short prevalence ratio ranges from 1.13 (Promote innovation and competitiveness) to 4.82 (Cybersecurity of AI and machines).

## Dominant organisations

3815 hosts in the main corpus. The largest host holds 239 sources (3.5%); the 15 largest hold 12.4%; 22 hosts have more than 20 sources. Capping each host at 20 randomly chosen sources (50 draws, 4795 sources kept) gives a ranking with Spearman rho = 0.998 against the default and 0 principles moving more than 15 ranks.
Largest prevalence changes after capping (points): Innovation-friendly, proportionate regulation -2.0, Promote innovation and competitiveness -2.0, Respect for human rights -1.9, Technical standards -1.8, Capable regulators and enforcement -1.8, Minimize environmental footprint -1.4.

## Open versus closed layer

Sources read in both layers (main corpus): n = 6765. Principles per source: open 5.9, closed 10.6.
Per-principle prevalence: Pearson r = 0.91, Spearman rho = 0.93.
Cohen's kappa on presence per principle: median 0.55 (quartiles 0.44 to 0.64); 46 principles above 0.6, 0 below 0.2.
Found much more often by the closed coding (points): Promote innovation and competitiveness +24, Balance innovation and protection +22, Multi-stakeholder governance +16, Responsible and ethical AI +15, AI to improve public services +14, International cooperation and harmonization +14, AI literacy and lifelong skills +13, Clear accountability for AI outcomes +12.
Found more often by the open extraction: Physical safety of people near machines -1, Honest, respectful social robots -1, Dignity and consent of care recipients -1, Responsible, accountable military AI -1, Drones must not endanger people -1.
Voice distinctiveness (weighted log-odds z, normative in both layers), Spearman between layers: government (n = 2363) 0.90, top-10 overlap 8; regulator (n = 470) 0.91, top-10 overlap 5; intergovernmental (n = 696) 0.84, top-10 overlap 5; standards body (n = 29) 0.60, top-10 overlap 6; industry (n = 132) 0.78, top-10 overlap 9; academia (n = 1118) 0.86, top-10 overlap 9; think tank (n = 83) 0.78, top-10 overlap 4; civil society (n = 40) 0.81, top-10 overlap 7; multistakeholder (n = 38) 0.51, top-10 overlap 3; news media (n = 45) 0.73, top-10 overlap 7; other (n = 41) 0.74, top-10 overlap 4.

## Caveats

- Alternative sets overlap heavily with the default, so high correlations are partly mechanical; rank moves are the informative part.
- Organisation level uses the web host as the organisation; some hosts publish for many organisations and some organisations use several hosts.
- The open-versus-closed comparison uses only sources read in both layers; it is provisional until the open coding is complete.
