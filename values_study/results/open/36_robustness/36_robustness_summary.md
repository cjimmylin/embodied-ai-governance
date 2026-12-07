# Robustness (open layer)

## Prevalence under alternative source sets

Shares are among sources that express at least one principle. Spearman correlation of the principle ranking with the default (main corpus; physical3 against physical); principles moving more than 15 ranks:

- main_all (n = 5773): rho = 0.998; 0 moves
- both_sets (n = 4639): rho = 0.998; 0 moves
- governance (n = 1731): rho = 0.927; 36 moves: Honest, respectful social robots (+47), Ethics built into machine behavior (+40), Drones must not endanger people (-37), Incident reporting and data recorders (-32)
- full documents (n = 4664): rho = 0.998; 0 moves
- English (n = 3993): rho = 0.990; 1 moves: Prohibit unacceptable AI practices (+22)
- other languages (n = 1312): rho = 0.946; 20 moves: Prohibit unacceptable AI practices (-47), Ban mass surveillance and emotion recognition (-33), Honest, respectful social robots (+32), Responsible, accountable military AI (+29)
- untruncated texts (n = 4750): rho = 0.998; 0 moves
- organisation level (n = 3150): rho = 0.994; 1 moves: Drones must not endanger people (+18)
- hosts capped at 20 (n = 4834): rho = 0.997; 0 moves
- physical3 (n = 1932): rho = 0.992; 1 moves: Prohibit unacceptable AI practices (+24)

## Physical versus general log odds ratios

Default: 2129 physical vs 3176 general sources; physical3: 1932 physical sources; organisation level: 1520 host groups with physical sources vs 1788 with general sources.
- physical3: Pearson r = 0.995, Spearman rho = 0.993; 3 sign changes, 0 of them significant (q < 0.05) under both (sign changes among non-significant: Respect for human dignity, Authorized, proportionate biometric surveillance, Worker data rights and monitoring limits)
- organisation: Pearson r = 0.997, Spearman rho = 0.993; 7 sign changes, 0 of them significant (q < 0.05) under both (sign changes among non-significant: Respect for human dignity, Prevent misuse and malicious use, Cybersecurity of AI and machines, Traceable and auditable operation, Authorized, proportionate biometric surveillance, Protect jobs against automation)

## Length

Spearman correlation between text length (words) and number of principles coded, main corpus: rho = 0.37 (n = 5305). Principles per source by length tercile: short 5.3 (median 5), medium 8.1 (median 8), long 9.1 (median 9).
Among the 20 most common principles, long/short prevalence ratio ranges from 0.77 (Promote innovation and competitiveness) to 3.60 (Human makes the final decision).

## Dominant organisations

3815 hosts in the main corpus. The largest host holds 239 sources (3.5%); the 15 largest hold 12.4%; 22 hosts have more than 20 sources. Capping each host at 20 randomly chosen sources (50 draws, 4834 sources kept) gives a ranking with Spearman rho = 0.997 against the default and 0 principles moving more than 15 ranks.
Largest prevalence changes after capping (points): Promote innovation and competitiveness -1.3, Respect for human rights -1.2, Risk-tiered regulation -1.1, Innovation-friendly, proportionate regulation -1.0, Disclose AI interaction and content -0.9, Prohibit unacceptable AI practices -0.7.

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
- The open-versus-closed comparison uses only sources read in both layers; it is provisional until the closed coding is complete.
