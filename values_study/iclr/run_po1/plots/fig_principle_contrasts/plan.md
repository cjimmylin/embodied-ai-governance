# fig_principle_contrasts: plan (planner + stylist)

Appendix figure. Source: `raw_materials/experimental_log.md`, Part G "Master table: the 128 principles"
(log lines 1528-1660). Shares are of normative main sources (physical AI 2,018; general AI 3,261), closed layer;
q = Benjamini-Hochberg adjusted p of Fisher's exact test, physical against general (log line 1530).

Values were parsed from the log by `parse_log.py` (helper, not used by plot.py) and hard-coded into `plot.py`.
Checked by eye against the log: P119 (l.1652), P107 (l.1640), P051 (l.1584), P002 (l.1535), P074 (l.1607), P083 (l.1616).

## Panel (a): dumbbell, 20 rows
Selection: scope `general` or `both` (100 principles); top 20 by |Difference (points)| from the log's column.
Cut-off: 20th |diff| = 9.2 (P051), 21st = 8.7 (P055), so no tie at the boundary.
Order: signed difference, most positive at top. x = share (%), y = principle.
Vermillion dot = Physical column, blue dot = General column, thin grey connector. q >= 0.05 would be drawn open:
none of the 20 has q >= 0.05 (largest q is 5.1e-13, P085), so every dot is filled.

| Id | Principle | Physical % | General % | Diff | q | log line |
|---|---|---|---|---|---|---|
| P119 | Authorization, licensing and registration | 25.3 | 6.2 | +19.1 | 4.7e-83 | 1652 |
| P121 | Certification and conformity assessment | 20.1 | 7.1 | +13.0 | 1.5e-42 | 1654 |
| P120 | Technical standards | 31.5 | 20.1 | +11.4 | 5.5e-20 | 1653 |
| P125 | Mandatory insurance | 10.8 | 0.5 | +10.4 | 5e-73 | 1658 |
| P020 | Safety and precaution before deployment | 14.0 | 4.0 | +10.0 | 1.7e-37 | 1553 |
| P033 | Responsibility stays with humans | 18.6 | 8.8 | +9.9 | 1.6e-24 | 1566 |
| P124 | Incident reporting and data recorders | 16.4 | 6.7 | +9.7 | 5.1e-28 | 1657 |
| P051 | Data minimization and privacy by design | 7.5 | 16.7 | -9.2 | 9.1e-23 | 1584 |
| P085 | Multi-stakeholder governance | 23.9 | 33.4 | -9.4 | 5.1e-13 | 1618 |
| P002 | Respect for human rights | 16.2 | 27.7 | -11.5 | 5.1e-22 | 1535 |
| P041 | Disclose AI interaction and content | 5.0 | 16.6 | -11.6 | 4.1e-39 | 1574 |
| P045 | Equitable access, no one left behind | 11.8 | 24.5 | -12.6 | 3.9e-30 | 1578 |
| P105 | Balance innovation and protection | 30.1 | 43.9 | -13.8 | 2.6e-23 | 1638 |
| P006 | Responsible and ethical AI | 34.9 | 51.0 | -16.1 | 8.9e-30 | 1539 |
| P043 | Non-discrimination and bias prevention | 17.3 | 34.2 | -16.9 | 1.5e-41 | 1576 |
| P038 | Transparency about AI systems | 21.1 | 38.1 | -17.0 | 1e-38 | 1571 |
| P049 | Protect privacy and personal data | 22.7 | 43.5 | -20.8 | 3.4e-54 | 1582 |
| P108 | AI literacy and lifelong skills | 21.1 | 41.9 | -20.8 | 2.5e-55 | 1641 |
| P104 | Promote innovation and competitiveness | 36.0 | 58.2 | -22.2 | 6.7e-55 | 1637 |
| P107 | AI to improve public services | 9.8 | 33.6 | -23.7 | 1.9e-91 | 1640 |

## Panel (b): horizontal bars, 28 rows
All 28 principles of scope `physical_ai_specific`; bar = Physical column; sorted descending (ties keep table order).
Bar value printed at bar end. Origin `thin_voice` (4 principles: P074, P030, P048, P083) marked with a green
dot after the value and a key "thin-voice origin".

| Id | Principle | Physical % | thin_voice | log line |
|---|---|---|---|---|
| P106 | Promote robotics, drone and AV industries | 26.8 | | 1639 |
| P116 | Dedicated law for autonomous machines | 20.6 | | 1649 |
| P017 | Operate within defined conditions | 17.6 | | 1550 |
| P035 | Liability for autonomous machine harms | 14.5 | | 1568 |
| P014 | Physical safety of people near machines | 13.7 | | 1547 |
| P077 | Compliance with international humanitarian law | 11.6 | | 1610 |
| P052 | Privacy around robots, vehicles and drones | 11.2 | | 1585 |
| P073 | Meaningful human control over force | 11.0 | | 1606 |
| P015 | Fail-safe fallback to safe state | 10.8 | | 1548 |
| P029 | Human can take back control | 10.7 | | 1562 |
| P016 | Emergency stop | 9.9 | | 1549 |
| P019 | Automated vehicles safer than human drivers | 8.9 | | 1552 |
| P079 | International arms control of military AI | 8.8 | | 1612 |
| P081 | Responsible, accountable military AI | 8.8 | | 1614 |
| P082 | Military advantage from AI and robots | 8.7 | | 1615 |
| P022 | Drones must not endanger people | 8.4 | | 1555 |
| P018 | Safety of self-learning machines | 7.9 | | 1551 |
| P076 | Prohibit unpredictable or anti-personnel weapons | 5.8 | | 1609 |
| P010 | Honest, respectful social robots | 5.3 | | 1543 |
| P103 | Automated mobility for public benefit | 5.2 | | 1636 |
| P078 | Binding autonomous weapons treaty | 5.1 | | 1611 |
| P074 | No machine decision to kill | 5.0 | yes | 1607 |
| P068 | Dignity and consent of care recipients | 4.7 | | 1601 |
| P030 | Human operator on board | 4.2 | yes | 1563 |
| P021 | Priority for vulnerable road users | 3.5 | | 1554 |
| P075 | Ban fully autonomous weapons | 3.3 | | 1608 |
| P048 | Accessible automated vehicles | 2.6 | yes | 1581 |
| P083 | No armed police or civilian robots | 1.6 | yes | 1616 |

## Style (house style, shared by all figures)
- 5.5 in wide (printed text width), about 7 in tall; panels stacked vertically, sharing one left label column so the
  full principle names stay legible (no truncation needed if they fit).
- DejaVu Sans; ticks and labels 8 pt, axis labels 8.5 pt, panel letters 9 pt bold. Nothing below 8 pt.
- Physical AI #D55E00, general AI #0072B2, thin-voice marker #009E73, connectors/grid #999999, text #4D4D4D/black.
- White background, light vertical grid only, no top/right spines, no title, direct labels ("physical AI",
  "general AI") above the top dumbbell instead of a legend.

## Revisions after critique
- Label column widened (axes left edge 2.96 in) and right edge pulled in so the tight-cropped PNG is 5.49 in wide:
  printed at the 5.5 in text width, all text stays at its nominal 8-9 pt.
- Axis labels shortened to "Share of sources (%)" (a) and "Share of physical-AI sources (%)" (b).
- Direct labels "general AI" / "physical AI" placed left-aligned above the top row (x = 0.6 and 19.5) so they do not
  collide; green thin-voice markers moved clear of the value labels.
- Full principle names fit; no truncation used.
