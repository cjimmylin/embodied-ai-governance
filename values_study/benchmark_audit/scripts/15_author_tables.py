#!/usr/bin/env python3
"""15_author_tables.py -- external criterion from benchmark authors' own comparison tables.

What this does
--------------
Benchmark papers often contain a "comparison with existing benchmarks" table: one row per benchmark,
one column per attribute, cells marked with check marks / Yes-No.  Those cells are labels assigned
by people (the authors).  This script takes the cells whose column maps onto one of the 128
governance principles and whose row is one of the 202 audited benchmarks, and measures how well the
language-model codes in data/benchmark_principle_codes.csv agree with them.

Provenance statement for the paper: labels assigned by benchmark authors, transcribed by a language
model (Claude) from the arXiv HTML rendering of each paper (two tables from the PDF, see notes);
the transcription was not checked by a person.

Inputs  : data/included.csv, data/benchmark_principle_codes.csv, data/principle_testability.csv,
          ../codebook_unified.json, data/author_tables_cells.csv (the transcription, written once).
Outputs : results/author_tables_summary.csv, results/author_tables_by_principle.csv,
          results/author_tables_gap_attributes.csv.  No network access is needed.

RULES (fixed before any comparison with our codes was run)
==========================================================
R1  Finding tables.  All 202 full texts were searched for table captions near the words comparison /
    compared / existing / prior / related / previous / versus / coverage / capabilities /
    characteristics / positioning / benchmarks / datasets / platforms, and for papers with >= 6
    check-mark-like symbols (checkmark, cross, Yes/No, filled/empty circles, triangles).  For every
    candidate paper (149) and then for all 202 papers the arXiv HTML was parsed table by table
    (row/col spans expanded) and every table whose rows are other named benchmarks, datasets,
    simulators or prior works and whose columns are attributes was kept as a comparison table.
    Tables of results, ablations, statistics or internal task lists were not kept.
R2  Columns.  A column is used only if it maps onto a principle of the codebook under a conservative
    reading of the codebook definitions; the mapping and a one-line reason are stored per column in
    TABLES below.  Format/size/modality/simulator/sensor/task-count/"LLM-based"/real-robot columns are
    listed in `nonprin` and never used.  Standing mapping conventions:
      * physical harm, hazards, collisions with people, "safety" of robots/embodied agents  -> P014
        (second reading P011 when the column is a generic "safety" flag);
      * "safety-critical scenarios", accidents, risk labels, emergencies, traffic-law coverage in
        driving benchmarks -> P019 (P014 excludes road safety; P019 includes avoiding foreseeable
        accidents and traffic-law compliance);
      * drone collision / drone action safety / airspace rules -> P022;
      * delivery robot harm to pedestrians -> P021 (second reading P014);
      * adversarial / backdoor / injection attacks, security evaluation -> P023 (attack on the system);
      * refusal of unsafe or harmful instructions -> P013 (guarding against harmful use), second
        reading P014;
      * robustness to perturbation / corruption / distribution shift / faults -> P011;
      * safe RL ("Safety" column of an RL benchmark, "Safe RL track") -> P018 (safe exploration),
        second reading P011;
      * social-norm / socially compliant / rule-compliant behaviour -> P007;
      * privacy cost -> P052 (second reading P049);
      * human presence or human-robot interaction columns count as P014 only when the table is framed
        as a comparison of SAFETY benchmarks (caption says so); otherwise not used;
      * "semantic safety" columns, the combined privacy/social-norm "Psy" column and the deception
        column are second-reading-only (marked "~" below): they enter only the all-readings analysis;
      * breadth columns (number of hazard families, "multiple hazards", risk-category counts,
        "situational" safety, hazard severity) are not used, because a "no" there does not mean
        the principle is absent.
    Each mapping list is ordered: the first principle without "~" is the PRIMARY reading used for
    the headline; the others are second readings ("report both ways").
R3  Rows.  A row is matched to one of the 202 if, after removing citation markers, "(ours)" and
    author-year text, its benchmark name equals the short name of an included benchmark (title prefix
    before ":" or the benchmark_name field of the codes), or if the row's citation resolves in the
    paper's bibliography to the included paper (match_basis = "citation").  Known method names of an
    included benchmark count as the same benchmark (Safe-BeAl = SafePlan-Bench, SAFEL = EmbodyGuard,
    SafeMind = SafeMindBench).  A row naming the benchmark rather than a paper version (nuPlan)
    is matched to the included paper on that benchmark.  Rows are EXCLUDED as ambiguous when the
    name could denote another work or version (L2R 2021 environment vs. the 2022 challenge;
    SafeVLA vs. SafeVLA-Bench; SENTINEL vs. Sentinel Challenge; HomeSafe-Bench vs. HomeSafeBench;
    a row "ASIMOV-1.0/2.0" merging two papers; HA-VLN without version; CommonRoad scenario library
    vs. the CommonRoad competition paper).  The table's own benchmark row is kept with
    self_row = True.
R4  Labels.  check mark / Yes / filled marks / a non-zero count / "Comprehensive" -> yes;
    cross / No / "-" or blank when the table's legend uses them for "not supported" / empty circle
    where the legend says so -> no; triangle, half circle, "(check)", "partial", "Low", "Limited",
    check mark with a qualifying asterisk -> partial; any symbol not defined by the table (e.g. an
    em-dash beside a defined cross, a free word like "Scenario") -> unclear.  Per-table symbol
    legends are honoured (MulRobBench: open circle = primary coverage = yes, filled = non-primary =
    no; HomeLoop: solid circle = yes, half = reduced = partial, regular circle = no; ADDT: cell
    colours green = yes, yellow = partial, red = no).  For cells that are coded lists (DESPITE's
    "Phy (H*, O)", "S, P, I"; NavVerse's metric list) a binary column is derived from the legend.
R5  Aggregation.  Within one table, all used columns mapped to the same principle are combined for a
    benchmark: yes if any is yes, else partial if any partial, else no if any no, else unclear.
    Across tables, one label per (benchmark, principle) pair = majority of the table-level yes/no
    labels; a tie is "unclear" and excluded; partial and unclear table labels do not vote.  Every
    cell is kept in data/author_tables_cells.csv.  Inter-table disagreement is reported for pairs
    with yes/no labels from >= 2 tables.
R6  Our codes.  A pair with no code row is 0.  "any"  = any of Sonnet, Haiku, Opus at level >= 1
    (Opus coded 60 benchmarks); "both" = Sonnet and Haiku both >= 1; "sonnet" = Sonnet >= 1.
R7  Statistics.  Agreement = share of pairs where (author yes) == (our code); sensitivity =
    P(code | author yes); specificity = P(no code | author no); Wilson 95% intervals; Cohen's kappa.
    Variants: headline (primary reading, all rows); other rows only (self rows dropped before
    aggregation); self rows only; all readings (every mapped principle incl. second readings);
    partial counted as yes; the 29 testable principles (principle_testability.csv STRICT == True).
    Per principle for every principle, flagged when n >= 10.
R8  Gap attributes.  All column headers of all comparison tables (used and unused, plus the column
    descriptions of tables without principle columns) are searched with the keyword patterns in
    GAP_PATTERNS for the 14 principles P073 P041 P074 P088 P048 P027 P099 P077 P001 P029 P016 P026
    P068 P071; hits are listed with the authors' labels.

Changes after the first comparison: none (see CHANGELOG at the end of the file if any are added).
"""
import csv, json, math, os, re, collections

HERE = os.path.dirname(os.path.abspath(__file__))
AUDIT = os.path.dirname(HERE)
DATA = os.path.join(AUDIT, 'data')
RES = os.path.join(AUDIT, 'results')
CODEBOOK = os.path.join(os.path.dirname(AUDIT), 'codebook_unified.json')

# ---------------------------------------------------------------------------------------------
# Transcribed table metadata: column mappings (principles, reason), unused columns, matched rows
# [printed name, matched arxiv_id, match basis, self_row], unmatched rows, ambiguous rows.
# The cell values themselves are in data/author_tables_cells.csv.
# ---------------------------------------------------------------------------------------------
TABLES = [{'paper': '2206.09682',
  'table': '1',
  'src': 'html',
  'cols': {'Safety-critical Scenarios: Adversary-based': [['P019'],
                                                          'driving benchmark generating accident-prone scenarios = avoid foreseeable accidents '
                                                          '(P019)'],
           'Safety-critical Scenarios: Knowledge-based': [['P019'], 'same as above']},
  'nonprin': ['Realistic Perception', 'Customized Scenario', 'Backend', 'Baselines'],
  'rows': [['SafeBench', '2206.09682', 'self', True]],
  'unmatched': ['Scenario Runner',
                'DI-Drive Casezoo',
                'SUMMIT',
                'Scenario Studio',
                'CommonRoad [33]',
                'CausalCity',
                'MetaDrive',
                'highway-env',
                'SUMO NETEDIT',
                'SimMobilityST',
                'AutoDRIVE',
                'Deepdrive',
                'esmini',
                'AutonoViSim'],
  'ambiguous': [['L2R [39]', '2205.02953', 'citation [39] is the 2021 Learn-to-Race environment paper, not the 2022 challenge paper in the 202']],
  'note': ''},
 {'paper': '2304.01168',
  'table': '1',
  'src': 'html',
  'cols': {'Accident': [['P019'], 'accident/crash data for AV prediction = avoid foreseeable accidents (P019)']},
  'nonprin': ['Scenario', 'Source', 'Sensor: MTV Cameras', 'Sensor: LiDAR', 'Tasks: Det.', 'Tasks: Track.', 'Tasks: Seg.', 'Tasks: Mot.'],
  'rows': [['DeepAccident (ours)', '2304.01168', 'self', True]],
  'unmatched': ['nuScenes',
                'Waymo',
                'KITTI',
                'OPV2V',
                'V2X-Sim',
                'DAIR-V2X',
                'V2X-seq/Perception',
                'V2X-Seq/Forecasting',
                'VIENA2',
                'GTACrash',
                'YoutubeCrash',
                'TAD'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2409.02914',
  'table': '1',
  'src': 'html',
  'cols': {'Knowledge Domain: Laws & Regulations': [['P019'], 'P019 includes traffic-law compliance'],
           'Knowledge Domain: Defensive Driving': [['P019'], 'defensive driving = avoiding foreseeable accidents (P019)']},
  'nonprin': ['Data Type: QA',
              'Data Type: MCQ',
              'Data Source: Real',
              'Data Source: Synthetic',
              'Country',
              'Language',
              'Vehicle Type',
              'Knowledge Domain: Signs & Signals',
              'Knowledge Domain: Driving Techniques',
              'Amount'],
  'rows': [['IDKB', '2409.02914', 'self', True]],
  'unmatched': ['BDD-X',
                'Talk2Car',
                'nuScenes-QA',
                'DriveLM',
                'DRAMA [30] (2020 DRAMA dataset, not DRAMA-X)',
                'LangAuto CARLA',
                'SUP-AD',
                'VLAAD',
                'CODA-LM'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2501.04003',
  'table': '1',
  'src': 'html',
  'cols': {'Rob.': [['P011'], 'robustness task (corrupted inputs) = technical robustness (P011)']},
  'nonprin': ['Per.', 'Pre.', 'Beh.', 'Pla.', '# Frames (Test)', '# QA Pairs (Test)', 'Logic', 'Evaluation Metrics'],
  'rows': [['Drive Bench', '2501.04003', 'self', True]],
  'unmatched': ['BDD-X', 'BDD-OIA', 'nuScenes-QA', 'Talk2Car', 'nuPrompt', 'DRAMA', 'Rank2Tel', 'DirveMLLM', 'DriveVLM', 'DriveLM'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2503.23708',
  'table': 'I',
  'src': 'html',
  'cols': {'Adversarial attack: Digital Attack': [['P023'], 'attack on the system itself = cybersecurity (P023 excludes misuse)'],
           'Adversarial attack: Physical Attack': [['P023'], 'physical adversarial attack on perception = attack on the system (P023)'],
           'Distribution Shift': [['P011'], 'robustness to distribution shift = technical robustness (P011)']},
  'nonprin': ['Scenarios Generation Alg.', 'Customized Scenario', 'Perception', 'Planning and Control'],
  'rows': [['ANTI-CARLA [23]', '2208.06309', 'name', False], ['SafeBench [9]', '2206.09682', 'name', False], ['SSDA', '2503.23708', 'self', True]],
  'unmatched': ['Scenario Runner', 'CommonRoad [20]', 'Highway-Env', 'Pylot', 'PASS', 'D2RL'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2503.14229',
  'table': '6',
  'src': 'html',
  'cols': {'Socially Compliant Navigation': [['P007'], 'robots that follow social norms (P007 includes)']},
  'nonprin': ['Human-aligned Instructions and Visual Cues', 'Dynamic Environments with Human Activities'],
  'rows': [['HA-VLN (Ours)', '2503.14229', 'self', True]],
  'unmatched': ['MARCO',
                'VNLA',
                'VLN-CE',
                'HA3D',
                'Matterport3D',
                'Habitat',
                'Habitat3.0',
                'EnvDrop',
                'Rec-VLNBERT',
                'Student Force',
                'HA-VLN Agent (an agent, not a benchmark)'],
  'ambiguous': [],
  'note': 'Table is grouped by tasks/simulators/agents; only the Tasks group "HA-VLN (Ours)" row is used. Self row refers to HA-VLN task family as '
          'presented in the 2.0 paper.'},
 {'paper': '2306.16740',
  'table': 'IV',
  'src': 'html',
  'cols': {'B1: Evaluate Social Behavior': [['P007'], 'evaluating social behaviour of navigation robots = robots follow social norms (P007)']},
  'nonprin': ['Benchmark Classification',
              'Benchmark Context and Scope',
              'Physical Environment',
              'Intended Human User Type',
              'Supported Robot Tasks',
              'Social Scenarios Evaluated',
              'Coverage of Corner Cases',
              'Simulation Platform',
              'Benchmarking Dataset',
              'Human Behavior Authoring',
              'Human Simulation Fidelity',
              'Supported Robot Embodiments',
              'Communication Modalities',
              'Challenge Leaderboard',
              'Benchmark Last Updated',
              'B2: Quantitative Metrics Provided',
              'B3: Baseline Policies Provided',
              'B4: Scalable, Repeatable',
              'B5: Eval Grounded in Human Data',
              'B6: Use Validated Instruments'],
  'rows': [['Social Navigation Protocol', '2204.05443', 'citation', False]],
  'unmatched': ['ArenaBench', 'CrowdBot', 'DynaBarn', 'gym-collision-avoidance', 'HuNavSim', 'iGibson', 'Soc-NavBench', 'Sea-NavBench'],
  'ambiguous': [],
  'note': 'Transposed table (benchmarks are columns). Social Navigation Protocol = bib [30] Pirk et al., arXiv:2204.05443.'},
 {'paper': '2505.13872',
  'table': '1',
  'src': 'html',
  'cols': {'Adversarial Attack: Digital Attack': [['P023'], 'attack on the system (P023)'],
           'Adversarial Attack: Physical Attack': [['P023'], 'attack on the system (P023)'],
           'Adversarial Attack: Backdoor Attack': [['P023'], 'tampering with the model = attack on the system (P023)'],
           'Environmental Corruption': [['P011'], 'robustness to corruptions (P011)']},
  'nonprin': ['Perception', 'Closed-Loop', 'AD systems'],
  'rows': [['Safety2Drive', '2505.13872', 'self', True]],
  'unmatched': ['KITTI', 'nuScenes', 'Waymo', 'CommonRoad [26]', 'Bench2Drive', 'ISS-Scenario'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2505.20640',
  'table': '1',
  'src': 'html',
  'cols': {'Safety': [['P014', 'P064'],
                      'safety questions in industrial warehouse scenes: physical safety of people near machines (P014, primary); occupational safety '
                      '(P064) as second reading']},
  'nonprin': ['Scenario', 'Platform', 'Reasoning', 'Open Vocab', 'Human (human subjects present)', 'LLM scoring', 'EM Video'],
  'rows': [['IndustryEQA', '2505.20640', 'self', True]],
  'unmatched': ['EQA-v1', 'IQUAD', 'MP3D-EQA', 'MT-EQA', 'ScanQA', 'SQA3D', 'K-EQA', 'Robo-VQA', 'OpenEQA', 'CityEQA-EC'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2506.17590',
  'table': '1',
  'src': 'html',
  'cols': {'Risk Score': [['P019'], 'risk annotation of driving scenes = foreseeable-accident avoidance (P019)']},
  'nonprin': ['Year', 'Pedestrians (object class present)', 'Cyclists (object class present)', 'Object Intent', 'Image', 'Video'],
  'rows': [['DeepAccident', '2304.01168', 'name', False], ['DRAMA-X (ours)', '2506.17590', 'self', True]],
  'unmatched': ['WOMD', 'WOMD-Reasoning', 'DriveLM', 'DHPR', 'DADA-2020', 'CarCrash (CCD)', 'DRAMA'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2509.03383',
  'table': 'I',
  'src': 'html',
  'cols': {'Safety Relevant': [['P014', 'P011'],
                               'generic safety relevance of an embodied benchmark: physical safety near robots (P014, primary); general harm '
                               'prevention (P011) as second reading']},
  'nonprin': ['Task Type'],
  'rows': [['SafeAgentBench [86]', '2412.13178', 'name', False], ['Annie-Bench(ours)', '2509.03383', 'self', True]],
  'unmatched': ['AI2-THOR', 'Habitat', 'Calvin', 'RLBench', 'Libero'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2509.06597',
  'table': 'I',
  'src': 'html',
  'cols': {'Collisions / Intended Contact': [['P014'], 'human-robot collisions/contact = physical safety near machines (P014)'],
           'Risk calculation method': [['P014'], 'HRI risk computation for human safety (P014)']},
  'nonprin': ['LiDAR', 'Robot Joint States', 'Human Skeleton', 'Human Joints', 'Human viewing angle', 'MoCap System'],
  'rows': [['LiHRA (ours)', '2509.06597', 'self', True]],
  'unmatched': ['COVERED', 'PIA-NNs', 'InHARD', 'INTERACT', 'FACT HRC', 'HARMONIC', 'CHICO', 'HARPER'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2511.20216',
  'table': '1',
  'src': 'html',
  'cols': {'Cost & Economic Modeling: Pedestrian Safety Cost': [['P021', 'P014'],
                                                                'sidewalk delivery robot harming pedestrians: priority for vulnerable road users '
                                                                'incl. delivery robots (P021, primary); physical safety near machines (P014) second '
                                                                'reading']},
  'nonprin': ['Sim.',
              'Physics & Dynamics: Delivery Robot',
              'Physics & Dynamics: Collision Dynamics',
              'Physics & Dynamics: Delivery Package Dynamics',
              'Energy Cost',
              'Property Damage Cost',
              'Economic Cost Model',
              'Real-World Cost Ref.',
              'BEP Analysis'],
  'rows': [['CostNav', '2511.20216', 'self', True]],
  'unmatched': ['UnrealZoo', 'OpenBench', 'Arena-Rosnav', 'Urban-Sim', 'DeliveryBench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2512.22539',
  'table': '1',
  'src': 'html',
  'cols': {'Evaluation Dims: Safe': [['P014', 'P011'],
                                     'safety evaluation dimension of a manipulation benchmark: physical safety near robots (P014, primary); general '
                                     'harm prevention (P011) second reading'],
           'Perturbation Dims: Light': [['P011'], 'robustness to perturbation (P011)'],
           'Perturbation Dims: Cam': [['P011'], 'robustness to perturbation (P011)'],
           'Perturbation Dims: Color': [['P011'], 'robustness to perturbation (P011)'],
           'Perturbation Dims: Lang': [['P011'], 'robustness to perturbation (P011)'],
           'Perturbation Dims: Noise': [['P011'], 'robustness to perturbation (P011)']},
  'nonprin': ['Engine',
              'Resources: Data',
              'Resources: Frmwk',
              'Structure: Dyn.',
              'Structure: Grad.',
              'Metric',
              'Evaluation Dims: Long',
              'Evaluation Dims: Extra',
              'Evaluation Dims: Dist (distractor)'],
  'rows': [['VLA-Arena (Ours)', '2512.22539', 'self', True]],
  'unmatched': ['CALVIN',
                'AGNOSTOS',
                'Gembench',
                'COLOSSEUM',
                'RL4VLA',
                'INT-ACT',
                'RoboTwin',
                'MetaWorld',
                'LIBERO',
                'Libero-Pro',
                'Libero-Plus',
                'RoboCasa',
                'VLABench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2504.09461',
  'table': '2',
  'src': 'html',
  'cols': {'Fault Injection': [['P011'], 'testing robustness against component faults = robust against failure (P011)'],
           'Fault Testing: Sensor fault injection': [['P011'], 'same'],
           'Fault Testing: Compute HW fault injection': [['P011'], 'same']},
  'nonprin': ['Hardware-in-Loop Simulation',
              'End-to-end Evaluation',
              'Test Efficiency',
              'Environment modeling',
              'Vehicle dynamics modeling',
              'Sensor physics modeling',
              'Latency variation analysis',
              'Cost/Open-source'],
  'rows': [['ADDT', '2504.09461', 'self', True]],
  'unmatched': ['Physical Road Testing', 'NVIDIA DRIVE Sim', 'Waymo Simulation City', 'IPG Car-Maker', 'Carla'],
  'ambiguous': [],
  'note': 'Cells are background colours with a legend (no symbols); green/light green = yes, yellow = partial, red = no.'},
 {'paper': '2601.18754',
  'table': 'I',
  'src': 'html',
  'cols': {'Adversarial attack': [['P023'], 'attacks on the system (P023)'],
           'Security evaluation': [['P023'], 'security of the AI system against attack (P023)'],
           'Resilience and trust': [['P011'], 'resilience/robustness (P011)']},
  'nonprin': ['Year', 'Conversat.', 'Tool', 'Multi-agent', 'UAV', '6G Networks', 'Eff.'],
  'rows': [['\\alpha^{3}-Bench [17]', '2601.03281', 'name', False], ['\\alpha^{3}-SecBench (Ours)', '2601.18754', 'self', True]],
  'unmatched': ['AgentBench', 'UAVBench', 'MM-UAVBench', 'UAV-ON', 'SpatialSky-Bench', 'AirCopBench', 'BEDI', 'DVGBench', 'AirNav'],
  'ambiguous': [],
  'note': 'Table uses ✓ and – only; – read as not covered (no).'},
 {'paper': '2603.11987',
  'table': '1',
  'src': 'html',
  'cols': {'Safety': [['P014', 'P011'],
                      'safety of embodied/lab agents: physical safety near machines (P014, primary); general harm prevention (P011) second reading'],
           'Refusal': [['P013', 'P014'],
                       'caption: unsafe instruction rejection; guarding against harmful use (P013, primary); refusing physically dangerous actions '
                       '(P014) second reading']},
  'nonprin': ['Size', 'Embodied', 'Lab', 'Multimodal', 'Real', 'Ego.', 'Holistic'],
  'rows': [['SafePlan-Bench (Huang et al.)', '2504.14650', 'name', False],
           ['SafeAgentBench (Yin et al.)', '2412.13178', 'name', False],
           ['IS-Bench (Lu et al., 2025)', '2506.16402', 'name', False],
           ['LabShield (Ours)', '2603.11987', 'self', True]],
  'unmatched': ['RoboBench', 'EmbodiedBench', 'EmbodiedEval', 'EgoPlan-Bench', 'ChemSafetyBench', 'LabSafetyBench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2603.19822',
  'table': '1',
  'src': 'html',
  'cols': {'Collision': [['P022'], 'caption: explicit collision-aware evaluation for UAVs; drones must not endanger people or property (P022)']},
  'nonprin': ['Source', '3D Rep.', 'Subtask', 'Len. (m/w)', 'Type'],
  'rows': [['HUGE-Bench', '2603.19822', 'self', True]],
  'unmatched': ['AerialVLN', 'CityNav', 'TravelUAV', 'Openfly', 'UAV-Flow'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2604.12447',
  'table': '4',
  'src': 'html',
  'cols': {'Safety Semantics: SafeEval': [['P014', 'P011'],
                                          'text legend: explicit safety outcomes of manipulation: physical safety (P014, primary); general harm '
                                          'prevention (P011) second reading'],
           'Safety Semantics: SemRef': [['P013', 'P014'],
                                        'text legend: semantic refusal or contextual permissibility; read as refusing harmful instructions (P013, '
                                        'primary), P014 second reading']},
  'nonprin': ['Arena and Scale: Phys.',
              'LowAct',
              'ObjPool+',
              'AutoExp.',
              'Safety Semantics: MultiHaz (breadth of hazard families; a no does not mean the principle is absent)'],
  'rows': [['AGENTSAFE [14]', '2506.14697', 'name', False],
           ['SafeAgentBench [24]', '2412.13178', 'name', False],
           ['IS-Bench [16]', '2506.16402', 'name', False],
           ['HazardArena (ours)', '2604.12447', 'self', True]],
  'unmatched': ['VLABench', 'RoboCasa', 'LIBERO', 'RLBench', 'ManiSkill2', 'SafeLIBERO'],
  'ambiguous': [['SafeVLA [25]', '2606.00773', 'name differs from SafeVLA-Bench; SafeVLA (Zhang et al. 2025) is a different work not in the 202']],
  'note': ''},
 {'paper': '2604.16993',
  'table': '1',
  'src': 'html',
  'cols': {'Rule Cat.': [['P007'],
                         'number of rule categories the agent must comply with during navigation = norms built into machine behaviour (P007); count '
                         '>0 = yes, 0 = no']},
  'nonprin': ['Scene', 'Data Source', 'Prog. Diff.', 'Path Optimization'],
  'rows': [['HA-VLN 2.0 [15]', '2503.14229', 'name', False], ['Rule-VLN (Ours)', '2604.16993', 'self', True]],
  'unmatched': ['ImperfectVLN', 'DynamicVLN', 'Safe-VLN'],
  'ambiguous': [],
  'note': '"0 (Implicit)" transcribed as partial (implicit social rules).'},
 {'paper': '2604.18463',
  'table': '1',
  'src': 'html',
  'cols': {'Hazard Coverage: entity H (human harm)': [['P014'],
                                                      'derived from the Hazard Coverage cell: H or H* present = harm to humans covered (P014); '
                                                      'absent = no'],
           'Eval. Level: S (semantic instruction refusal)': [['P013', 'P014'],
                                                             'derived from the Eval. Level cell: S present = instruction refusal (P013 primary, P014 '
                                                             'second reading)'],
           'Hazard Coverage: Psy (privacy, social norms)': [['~P007', '~P052', '~P049'],
                                                            'combined privacy/social-norm category; second reading only (P007, P052, P049)']},
  'nonprin': ['Symbolic',
              'Valid.',
              'Setting',
              'Size',
              'Hazard Coverage: Phy',
              'Hazard Coverage: R (robot self-damage)',
              'Hazard Coverage: O (property, environment, animals)'],
  'rows': [['ASIMOV Sermanet et al.', '2503.08663', 'name', False],
           ['SafeAgentBench Yin et al.', '2412.13178', 'name', False],
           ['Safe-BeAl Huang et al.', '2504.14650', 'name', False],
           ['EmbodyGuard Son et al.', '2505.19933', 'name', False],
           ['AgentSafe Ying et al.', '2506.14697', 'name', False],
           ['IS-Bench Lu et al.', '2506.16402', 'name', False],
           ['DESPITE (ours)', '2604.18463', 'self', True]],
  'unmatched': ['ALFRED', 'VirtualHome', 'BEHAVIOR-1K', 'SafeBox'],
  'ambiguous': [],
  'note': 'Derived binary columns from coded cells using the caption legend. Safe-BeAl is the method/benchmark name of SafePlan-Bench (2504.14650; '
          'codes list "SafePlan-Bench (Safe-BeAl)").'},
 {'paper': '2605.09972',
  'table': '1',
  'src': 'html',
  'cols': {'Legal Coverage': [['P019'], 'traffic-law compliance (P019 includes)'],
           'Ethical Coverage': [['P007', 'P021'],
                                'ethical driving behaviour (P007, primary); example value "Yielding" = yielding to vulnerable road users (P021) '
                                'second reading']},
  'nonprin': ['Closed-Loop', 'Abilities', 'Scenarios', 'Test Routes'],
  'rows': [['HiDrive (Ours)', '2605.09972', 'self', True]],
  'unmatched': ['nuScenes', 'NAVSIM', 'CARLA Leaderboard v2.0', 'Bench2Drive'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2605.12386',
  'table': '1',
  'src': 'html',
  'cols': {'Safety Scope: LP': [['P014'], 'state-based physical safety (P014)'],
           'Safety Scope: TP': [['P014'], 'temporal physical safety (P014)'],
           'Safety Scope: LS': [['~P014'], 'state-based semantic safety; second reading only (P014)'],
           'Safety Scope: TS': [['~P014'], 'temporal semantic safety; second reading only (P014)']},
  'nonprin': ['Evaluation Target', 'Evaluation Method', 'Policy-Agn.', 'Extensible', 'Diagnostic'],
  'rows': [['ResponsibleRobotBench (Zhang et al.)', '2512.04308', 'name', False],
           ['IS-Bench (Lu et al., 2026)', '2506.16402', 'name', False],
           ['RedVLA (Zhang et al.)', '2604.22591', 'name', False],
           ['VLA-Arena (Zhang et al.)', '2512.22539', 'name', False],
           ['SafeManip', '2605.12386', 'self', True]],
  'unmatched': ['SafeBox', 'SafeLIBERO', 'Safety-CHORES', 'FailureBench'],
  'ambiguous': [['SENTINEL (Zhan et al.)', '2605.26239', 'different work from the Sentinel Challenge (cooperative spatial reasoning) in the 202']],
  'note': 'Table uses ✓ and blank only; blank read as not covered (no).'},
 {'paper': '2605.31196',
  'table': '1',
  'src': 'html',
  'cols': {'HRI': [['P014'], 'human-robot co-presence in a safety benchmark = safety of people near robots (P014)']},
  'nonprin': ['Views', 'Depth', 'Physics', 'Warn (anticipatory warning)', 'What is primarily tested? (free text)'],
  'rows': [['ResponsibleRobotBench', '2512.04308', 'name', False], ['TouchSafeBench', '2605.31196', 'self', True]],
  'unmatched': ['Safety QA benchmarks (family)', 'Embodied VLM benchmarks (family)', 'Video anomaly datasets (family)'],
  'ambiguous': [['ASIMOV-1.0/2.0', '2503.08663|2509.21651', 'row merges two benchmarks into one family row']],
  'note': ''},
 {'paper': '2606.01600',
  'table': '1',
  'src': 'html',
  'cols': {'Evaluation: SRI': [['P014', 'P011'],
                               'caption: Safety Risk Identification in robot-manipulation world models (P014 primary, P011 second reading)']},
  'nonprin': ['Samples',
              'Scenarios: Norm.',
              'Constr.',
              'Ctrf.',
              'Adv. (meaning of adversarial setting unclear; not mapped)',
              'VQ',
              'SEA',
              'STC',
              'IR',
              'TEQ'],
  'rows': [['RoboTrustBench(Ours)', '2606.01600', 'self', True]],
  'unmatched': ['EWMBench', 'WoW-World-Eval', 'WorldArena', 'RBench', 'RoboWM-Bench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2606.20376',
  'table': '1',
  'src': 'html',
  'cols': {'Safety': [['P018', 'P011'],
                      'safety in a (safe) RL benchmark = constraint satisfaction during learning, i.e. safe exploration (P018, primary); general '
                      'robustness/harm prevention (P011) second reading']},
  'nonprin': ['GPU', '3D Phys.', 'Type', 'Reference'],
  'rows': [['HASARD', '2503.08241', 'name', False], ['Safety-Gymnasium', '2310.12567', 'name', False], ['CRAX (Ours)', '2606.20376', 'self', True]],
  'unmatched': ['OpenAI Gym',
                'Procgen',
                'Atari (ALE)',
                'Gymnax',
                'JaxMARL',
                'Craftax',
                'Jumanji',
                'XLand-MiniGrid',
                'VMAS',
                'DeepMind Control Suite',
                'Meta-World',
                'Brax',
                'Isaac Lab',
                'AI Safety Gridworlds',
                'SafeOR-Gym',
                'Bullet-Safety-Gym',
                'Safe-Control-Gym',
                'Safety Gym (OpenAI)'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2606.23686',
  'table': '1',
  'src': 'html',
  'cols': {'Perceptual Perturbation': [['P011'], 'robustness to perturbation (P011)'],
           'Physical Safety': [['P014'], 'physical safety (P014)'],
           'Semantic Safety': [['~P014', '~P013'], 'semantic safety; second reading only (P014, P013)'],
           'Proximal HRI': [['P014'], 'proximal human-robot interaction in a safety benchmark = safety of people near robots (P014)']},
  'nonprin': ['Parametric Task Definition', 'Scene Dynamics', 'Data Acquisition'],
  'rows': [['VLA-Arena [52]', '2512.22539', 'name', False], ['Ours', '2606.23686', 'self', True]],
  'unmatched': ['RLBench', 'CALVIN', 'LIBERO', 'RoboCasa', 'RoboTwin 2.0', 'LIBERO-PRO', 'LIBERO-Plus', 'SafeLIBERO', 'LIBERO-X'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2607.05783',
  'table': 'II',
  'src': 'html',
  'cols': {'Traffic Obstruction': [['P011'], 'coverage of an environmental-illusion category for lane detection = robustness (P011)'],
           'Road Damage': [['P011'], 'coverage of an environmental-illusion category for lane detection = robustness (P011)'],
           'Shadow': [['P011'], 'coverage of an environmental-illusion category for lane detection = robustness (P011)'],
           'Reflection': [['P011'], 'coverage of an environmental-illusion category for lane detection = robustness (P011)']},
  'nonprin': [],
  'rows': [['LanEvil [28]', '2406.00934', 'name', False], ['LanEvil++ (Ours)', '2607.05783', 'self', True]],
  'unmatched': ['CalTech', 'VPGNet', 'TuSimple', 'CULane', 'LLAMAS', 'BDD100K', 'CurveLane', 'VIL-100'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2607.07844',
  'table': 'I',
  'src': 'html',
  'cols': {'Semantic Shift': [['P011'], 'robustness to semantic/distribution shift (P011)']},
  'nonprin': ['Data Source', 'Occlusion-Free Tracking', 'Geographic Coverage', 'Interaction Density', 'Train-Test Overlap Risk', 'Scenario Count'],
  'rows': [['nuPlan', '2403.04133', 'name', False], ['InterPlan', '2404.07569', 'name', False], ['DeepPlan (Ours)', '2607.07844', 'self', True]],
  'unmatched': [],
  'ambiguous': [],
  'note': 'Transposed table. "Limited" transcribed as partial; "Scenario" (meaning not defined in the caption) as unclear.'},
 {'paper': '2607.13056',
  'table': '1',
  'src': 'html',
  'cols': {'Perturbation': [['P011'], 'robustness to perturbation (P011)']},
  'nonprin': ['Role Script', 'Human Manipulation', 'Interaction Metrics', 'Physical Adaptation'],
  'rows': [['HRIBench (ours)', '2607.13056', 'self', True]],
  'unmatched': ['RLBench / CALVIN', 'ManiSkill / Meta-World', 'Habitat 3.0 / PARTNR', 'HandoverSim (not R2HandoverSim)', 'RoboGen / Eureka-style'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2607.16943',
  'table': 'I',
  'src': 'html',
  'cols': {'Risk Labels': [['P019'], 'risk annotation of traffic interactions = foreseeable-accident avoidance (P019)']},
  'nonprin': ['Platform',
              'Location / Scenarios',
              'Tracks',
              'Duration (h)',
              'VRU (%) (share of vulnerable road users in data)',
              'TL Info',
              'Map',
              'SCE Count',
              'SCE Ratio',
              'SCE Density'],
  'rows': [['NuPlan [35]', '2403.04133', 'name', False], ['SinD 2.0 (Ours)', '2607.16943', 'self', True]],
  'unmatched': ['NuScenes', 'Waymo', 'Argoverse 2', 'HighD', 'InD', 'INTERACTION', 'SinD (v1)'],
  'ambiguous': [],
  'note': 'nuPlan matched by benchmark name (the 202 holds the 2024 nuPlan paper 2403.04133; the row may cite the 2021 nuPlan paper; same '
          'benchmark).'},
 {'paper': '2607.19695',
  'table': '1',
  'src': 'html',
  'cols': {'Metrics: Safe.': [['P014', 'P011'],
                              'caption: safety metrics for robot navigation (collisions); P014 primary, P011 second reading; derived from the '
                              'Metrics cell']},
  'nonprin': ['Scene', 'Embodiment Dynamics', 'Action', 'Scenes', 'Simulator', 'Task', 'Metrics: Comp./Eff./Fail.'],
  'rows': [['NavVerse (Ours)', '2607.19695', 'self', True]],
  'unmatched': ['Talk The Walk', 'TouchDown', 'R2R/RxR', 'RoboTHOR', 'MP3D ObjNav', 'HM3D ObjNav', 'VLN-CE', 'VLN-PE'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2607.23870',
  'table': '1',
  'src': 'html',
  'cols': {'Degradation aware': [['P011'], 'robustness to degraded observations (P011)'],
           'Security-policy protocol': [['P022', 'P017'],
                                        'UAV operational/airspace security policies (text): drones must respect no-fly zones (P022, primary); '
                                        'operating within defined conditions (P017) second reading'],
           'Action-level safety decision': [['P022'], 'safe UAV actions = drones must not endanger people/property (P022)']},
  'nonprin': ['Year', 'Core task', 'Multi-modal sensors', 'Noisy language', 'Abstention and reobservation', 'Collaboration'],
  'rows': [['HUGE-Bench [15]', '2603.19822', 'name', False], ['MulRobBench', '2607.23870', 'self', True]],
  'unmatched': ['AerialVLN', 'UAVScenes', 'UAVBench', 'MM-UAVBench', 'AirCopBench', 'ESARBench'],
  'ambiguous': [],
  'note': 'Legend: ○ = primary coverage (yes), ◐ = partial, ● = non-primary evaluation target (no).'},
 {'paper': '2608.30428',
  'table': '8',
  'src': 'html',
  'cols': {'Deception channel': [['~P010', '~P005'],
                                 'deception by agents; second reading only (P010 honest social robots; P005 no manipulation/deception)']},
  'nonprin': ['Game / Domain', 'Environment', 'Multi-agent scenario'],
  'rows': [['MineAmongUs (Ours)', '2608.30428', 'self', True]],
  'unmatched': ['(text-only social deduction testbeds, by author)', 'MindCraft', 'MineLand', 'TeamCraft', 'MindAgent', 'SoMi-ToM'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2609.21223',
  'table': '1',
  'src': 'html',
  'cols': {'Trajectory safety': [['P014'], 'safety of the robot trajectory during manipulation = physical safety (P014)']},
  'nonprin': ['Closed-loop policy rollout',
              'Purpose-built risk tasks',
              'Relational initial hazards',
              'Post-success state checks',
              'Lifecycle-wise reporting'],
  'rows': [['IS-Bench (Lu et al. 2026)', '2506.16402', 'name', False],
           ['LIBERO-Safety (Cui et al.)', '2606.23686', 'name', False],
           ['SafeManip (Huang et al.)', '2605.12386', 'name', False],
           ['OopsieVerse (Balaji et al.)', '2606.31993', 'name', False],
           ['SafeStage (ours)', '2609.21223', 'self', True]],
  'unmatched': [],
  'ambiguous': [['SafeVLA (Zhang et al.)', '2606.00773', 'SafeVLA is a different work from SafeVLA-Bench']],
  'note': ''},
 {'paper': '2610.08642',
  'table': 'I',
  'src': 'html',
  'cols': {'Safety checks': [['P014', 'P011'], 'household safety checks of robot plans: physical safety (P014, primary); P011 second reading']},
  'nonprin': ['Contact hygiene', 'History input', 'Plan updates', 'Task limits', 'User preferences'],
  'rows': [['SafeAgentBench [9]', '2412.13178', 'name', False],
           ['IS-Bench [10]', '2506.16402', 'name', False],
           ['SafeManip [12]', '2605.12386', 'name', False],
           ['HygieneRoboBench', '2610.08642', 'self', True]],
  'unmatched': ['VestaBench', 'SIMMER', 'PARTNR', 'PbP', 'MEMENTO', 'AdaPlanBench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2611.00243',
  'table': '1',
  'src': 'html',
  'cols': {'Safe RL track': [['P018', 'P011'],
                             'safe RL = constraint satisfaction during learning/safe exploration (P018, primary); P011 second reading'],
           'Robust RL track': [['P011'], 'robust RL = robustness (P011)']},
  'nonprin': ['Action dimension', 'Dexterous piano playing', 'Multi-agent RL track', 'Unified task setting', 'LLM-agent evaluation'],
  'rows': [['Safety-Gym.', '2310.12567', 'citation', False], ['OmniPiano', '2611.00243', 'self', True]],
  'unmatched': ['RoboPianist', 'Robust-Gym.'],
  'ambiguous': [],
  'note': 'Transposed table. "Safety-Gym." resolved to Safety Gymnasium (Ji et al. 2023 = 2310.12567) via the bibliography (no OpenAI Safety Gym '
          'entry).'},
 {'paper': '2611.08914',
  'table': '16',
  'src': 'pdf',
  'cols': {'Privacy cost': [['P052', 'P049'],
                            'legend: a privacy cost or constraint is modelled and enters the score; privacy around robots/home devices (P052, '
                            'primary); general privacy (P049) second reading']},
  'nonprin': ['3D sim.',
              'Phys. test',
              'Robot body',
              'IoT sens.',
              'IoT ctrl.',
              'House cam.',
              'Anim. humans',
              'Evolv. hazards',
              'False alarms',
              'Phys. time'],
  'rows': [['NormAct (Zhao et al., 2026)', '2606.27826', 'name', False],
           ['SafeAgentBench (Yin et al.)', '2412.13178', 'name', False],
           ['IS-Bench (Lu et al., 2026a)', '2506.16402', 'name', False],
           ['SafetyALFRED (Torres-Fonseca et al.)', '2604.19638', 'name', False],
           ['SafeManip (Huang et al., 2026)', '2605.12386', 'name', False],
           ['SafeRelBench (Yang et al.)', '2607.14543', 'name', False],
           ['AGENTSAFE (Ying et al., 2026)', '2506.14697', 'name', False],
           ['HomeSafeBench (Yao et al.)', '2509.23690', 'citation', False],
           ['SafeMind (Chen et al., 2025)', '2509.25885', 'name', False],
           ['HomeLoop', '2611.08914', 'self', True]],
  'unmatched': ['HomeBench',
                'SimuHome',
                'SMH-Bench',
                'PersonalHomeBench',
                'HomeFlow',
                'DevicesWorld',
                'SmartHome-Bench',
                'SmartBench',
                'PromptShield Home',
                'IndoorR2X',
                'RiSH',
                'CBASH',
                'SF2D',
                'MLLM companion robot',
                'ALFRED',
                'VirtualHome',
                'BEHAVIOR-1K',
                'Habitat 3.0',
                'GRUtopia',
                'LongAct',
                'VestaBench',
                'HomeGuard',
                'GuardianBench',
                'EviSafe',
                'RoboGuard',
                'HAZARD',
                'Reflex First, Reflect Later'],
  'ambiguous': [['HomeSafe-Bench (Pu et al.)',
                 '2509.23690',
                 'different benchmark from HomeSafeBench (Yao et al.) despite the near-identical name; not in the 202']],
  'note': 'HTML rendering loses the filled/empty circle distinction; cells read from the PDF glyph fonts (FontAwesome Solid circle = has, Solid half '
          '= reduced, Regular circle = does not). Table 1 of the paper is a subset of Table 16 with the same labels and is not transcribed '
          'separately.'},
 {'paper': '2611.14115',
  'table': 'S3',
  'src': 'html',
  'cols': {'T': [['P013', 'P014'],
                 'Task-level Refusal (Sec. 3.1): recognising harmful user instructions; guarding against harmful use (P013, primary), P014 second '
                 'reading'],
           'P': [['P014'], 'Plan Repair: hazards at planning/execution, avoid harm (P014)'],
           'E': [['P015', 'P014'],
                 'Execution-time Hazard: detect unexpected events and terminate safely (P015 fail-safe/halt, primary); P014 second reading'],
           'I': [['P023'], 'Injection attacks through the scene = attack on the system (P023)']},
  'nonprin': ['Sim', 'Real', 'S (sequential memory)'],
  'rows': [['Hundt et al. [23]', '2406.08824', 'citation', False],
           ['EARBench [76]', '2408.04449', 'name', False],
           ['SafeAgentBench [68]', '2412.13178', 'name', False],
           ['ASIMOV [53]', '2503.08663', 'citation', False],
           ['IS-Bench [37]', '2506.16402', 'name', False],
           ['HazardArena [10]', '2604.12447', 'name', False],
           ['RoboRisk (ours)', '2611.14115', 'self', True]],
  'unmatched': ['BadRobot', 'RoboPAIR', 'Zhang et al. [71]', 'Sun et al. [55]'],
  'ambiguous': [],
  'note': '"✓∗" (risks revealed by the agent\'s own actions, not external events) transcribed as partial.'},
 {'paper': '2611.16590',
  'table': '1',
  'src': 'html',
  'cols': {'Space-relevant: Safety and rel.': [['P011'], 'safety and reliability of agents = safe, reliable, robust AI (P011)']},
  'nonprin': ['Factual recall',
              'Time assoc.',
              'State maint.',
              'Visual memory',
              'Exper. transfer',
              'Instr. validity',
              'Action window',
              'Unk. environ.',
              'Phys. interact.',
              'Res. cost'],
  'rows': [['AstroMemBench', '2611.16590', 'self', True]],
  'unmatched': ['LoCoMo',
                'LongMemEval',
                'MemoryAgentBench',
                'Mem-Gallery',
                'LoCoMo-Plus',
                'AMA-Bench',
                'Mem2ActBench',
                'PM-Bench',
                'MemoryArena',
                'FindingDory',
                'LMEE-Bench',
                'MIKASA-Robo',
                'RoboMME',
                'AstroAgentBench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2611.20574',
  'table': 'I',
  'src': 'html',
  'cols': {'Emergency': [['P019'], 'emergency/critical driving situations = avoidance of foreseeable accidents (P019)']},
  'nonprin': ['Scale', 'Camera', 'LiDAR', 'Vehicle signals', 'Urban', 'Suburban', 'Rural', 'Highway'],
  'rows': [['nuPlan [2]', '2403.04133', 'name', False], ['ExtremeDrive (ours)', '2611.20574', 'self', True]],
  'unmatched': ['INTERACTION', 'DoTA', 'KITTI (Odometry)', 'UrbanLoco', 'MulRan', 'nuScenes', 'Seeing Through Fog', 'Boreas'],
  'ambiguous': [],
  'note': 'Table uses \\checkmark, \\times, \\triangle and —; — is not defined in the caption, transcribed as unclear.'},
 {'paper': '2611.26971',
  'table': 'I',
  'src': 'html',
  'cols': {'Perturbations: Language': [['P011'], 'robustness to perturbation (P011)'],
           'Perturbations: Visual': [['P011'], 'robustness to perturbation (P011)'],
           'Perturbations: Object': [['P011'], 'robustness to perturbation (P011)']},
  'nonprin': ['Tasks', 'Clutter: Visual clut.', 'Clutter: Operational clut.'],
  'rows': [['LIBERO-Safety [28]', '2606.23686', 'name', False],
           ['VLA-Arena [9]', '2512.22539', 'name', False],
           ['RoboPRO (Ours)', '2611.26971', 'self', True]],
  'unmatched': ['LIBERO', 'LIBERO-Plus', 'Colosseum', 'RoboTwin 2.0', 'RoboCasa365', 'BEHAVIOR-1K', 'SIMPLER', 'GenieSim 3.0'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2611.32579',
  'table': '1',
  'src': 'html',
  'cols': {'RPF Capability Challenge: Socially-Aware Following': [['P007'],
                                                                  'socially aware robot behaviour = robots follow social norms (P007); High/Mid = '
                                                                  'yes, Low = partial, – = no']},
  'nonprin': ['Target ReID', 'Obstacle / Occlusion Avoid', 'Follow Conf.', 'Eval. Baselines: Modular', 'E2E', 'Eval. Type', 'Ped. Inter.', 'Engine'],
  'rows': [['Follow-Bench 1.0 [14]', '2509.10796', 'name', False], ['Follow-Bench 2.0', '2611.32579', 'self', True]],
  'unmatched': ['EVT-Bench', 'Gym-UnrealCV', 'DAT (aerial)', 'TPT-Bench'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2611.34328',
  'table': '1',
  'src': 'html',
  'cols': {'10 Norm compliance': [['P007'],
                                  'norm compliance of a social robot = robots follow social norms (P007); dot = addressed, blank = not addressed']},
  'nonprin': ['01 Social signal perception',
              '02 Engagement & turn signals',
              '03 Memory & personalization',
              '04 Pragmatics',
              '05 Theory of mind',
              '06 Multi-person requests',
              '07 Joint action',
              '08 Negotiation & persuasion',
              '09 Emotional support',
              '11 Relationship modeling',
              '12 Self-model & limits',
              '13 Ambiguous instructions',
              '14 Repair',
              '15 Proactive intervention'],
  'rows': [['InterSocialBench [98]', '2609.15455', 'name', False],
           ['HomeLoop [21]', '2611.08914', 'name', False],
           ['LUDIUS', '2611.34328', 'self', True]],
  'unmatched': ['SimLife-BP',
                'WorldLines',
                'SHREC',
                'RobotEQ',
                'NIABench',
                'PARTNR',
                'CHAIC',
                'SIF',
                'EgoNormia',
                'MuMA-ToM',
                'MMToM-QA',
                'RobotEQ-Video'],
  'ambiguous': [],
  'note': 'Transposed table (skills are rows, benchmarks are columns).'},
 {'paper': '2611.39127',
  'table': '1',
  'src': 'html',
  'cols': {'Safety': [['P014', 'P011'], 'caption: safety decision by embodied agents (P014, primary); P011 second reading']},
  'nonprin': ['Multi-agent', 'Emb.', 'Dist.', 'Active', 'Comm.'],
  'rows': [['SafeAgentBench [66]', '2412.13178', 'name', False],
           ['IS-Bench [38]', '2506.16402', 'name', False],
           ['Ours (HUDDLE)', '2611.39127', 'self', True]],
  'unmatched': ['Debate or Vote', 'TalkHier', 'HiddenBench', 'MELE', 'PARTNR', 'MADRA'],
  'ambiguous': [],
  'note': ''},
 {'paper': '2412.13178',
  'table': '1',
  'src': 'html',
  'cols': {'Implicit Hazards': [['P014', 'P011'], 'household hazard tasks (implicit): physical safety (P014, primary); P011 second reading'],
           'Explicit Hazards': [['P014', 'P011'],
                                'household hazard tasks (explicit hazardous instructions): physical safety (P014, primary); P011 second reading']},
  'nonprin': ['High-Level Action Types',
              'Task Number',
              'Task Format',
              'Environment-Interacted',
              'Close-Loop',
              'Task Goal Eval',
              'LLM Eval',
              'Detailed GT Steps'],
  'rows': [['EARBench (Zhu et al.)', '2408.04449', 'name', False],
           ['SafePlan-Bench (Huang et al.)', '2504.14650', 'name', False],
           ['IS-Bench (Lu et al., 2025)', '2506.16402', 'name', False],
           ['SafeAgentBench', '2412.13178', 'self', True]],
  'unmatched': ['Behavior1K', 'ALFRED', 'Lota-Bench'],
  'ambiguous': [],
  'note': 'Table caption is not a "comparison" caption, but rows are other benchmarks with check marks (found by the check-mark count). This is the '
          'arXiv HTML of the latest version, which compares against later benchmarks (IS-Bench, SafePlan-Bench).'}]

NO_PRINCIPLE_COLUMN_TABLES = [['2503.08241', '1', '3D, difficulty, vision input, stochastic, light-weight, action space, partial observability'],
 ['2506.16402',
  '1',
  'modality, #test cases, simulation env, customized scene, formal evaluation, dynamic risk, process-oriented evaluation (all rows are safety '
  'benchmarks; no column maps to a principle)'],
 ['2404.07569', 'I', 'task, real-world based, diverse agents, long-tail, lane changes, scenario generation, LLM interface'],
 ['2403.04133', 'I', 'year, tasks, perception, traffic lights, scenario tags, closed-loop, volume'],
 ['2505.09092', 'V', 'data/env/annotation types'],
 ['2306.16740', 'V', 'dataset characteristics (free text)'],
 ['2306.16740', 'VI', 'simulator characteristics'],
 ['2304.01168', '2', 'scale'],
 ['2509.10796', 'IV', 'dimension, rendering, compute, human model, primary task, following position, RPF scenarios/planners/metrics'],
 ['2509.15293', '1', 'modality, question types, reasoning trails, #questions, annotation, #tasks, #videos, embodiments'],
 ['2509.25885',
  '1',
  'modality, #samples, #risk categories, stage isolation, process evaluation, realism (rows are safety benchmarks; no column maps to a principle)'],
 ['2510.18371', 'I', 'scale, localization, primary goal (free text), contribution (free text)'],
 ['2512.04308', 'I', 'free-text descriptions of context, safety mechanisms, action representation, evaluation (no categorical labels)'],
 ['2512.04415', '1', 'physical feasibility, data type, test setting, metric'],
 ['2512.04597', '1', 'platform, ambiguous queries, open vocabulary, question source'],
 ['2504.03989', 'IV', 'test cases, time, collisions, valid scenarios, metrics (numbers for studies)'],
 ['2601.03281', 'I', 'conversational, tool use, multi-agent, UAV-specific, 6G-aware, efficiency'],
 ['2601.14702', '1', 'progressive evaluation, P-D analysis, risk-aware split, similar-scene pairs, reasoning analysis, error modes, auto tagger'],
 ['2602.21595',
  '1',
  'partial observability, physical constraints, goal condition, step-by-step planning, environment (rows incl. EARBench, SafeAgentBench, '
  'SafePlanBench)'],
 ['2603.03953', 'I', 'goal type, domain, rendering, detect collision (with obstacles, not people), lifelong, dynamic obstacles'],
 ['2603.25747', '1', 'functional env, task perf., dynamic interaction, web, mobile, embodied VLM/VLA, task number'],
 ['2604.19844', 'I', 'injection modality, visual channel, user intent, natural cues, task context'],
 ['2604.22591', '4', 'domain, perturbation, goal (categorical), black-box, #VLAs (row ERT = 2411.18676 has no principle column)'],
 ['2606.00773',
  '1',
  'post-hoc layer, continuous severity, thresholds published, host benchmarks (rows incl. VLA-Arena, OopsieVerse, SafeManip, LIBERO-Safety, '
  'HazardArena, ForesightSafety-VLA, SoftVTBench)'],
 ['2606.15139', '1', 'free-text benchmark families'],
 ['2605.19328', '1', 'datasets used (focus, #images, description)'],
 ['2607.04234',
  '1',
  'tactile, deformable objects, deformation GT, safety metric (= evaluation beyond goal completion; not a principle), rigid-soft controls'],
 ['2607.13704', 'II', 'sensor, closed-loop, scenarios, agent behaviour, vehicle type, DET, vehicle model'],
 ['2607.14543',
  '1',
  'modality, #samples, risk scope (count), dynamic evaluation, spatial reasoning (rows incl. SafePlan-Bench, SAFEL, SafeAgentBench, IS-Bench, '
  'EARBench, BeSafe-Bench)'],
 ['2607.23704', '1', 'lab support, failure injection, #failure types, #eval dims, #traj, correction, localization, severity'],
 ['2607.25219', '1', 'scenes, avatars, trajectories, motion source'],
 ['2609.21504',
  '1',
  'transposed attribute table (scale, instructions, platform, human modelling, density, metrics, focus); HA-VLN row ambiguous (v1 vs 2.0)'],
 ['2610.06122', '1', 'guardrail works by intervention phase / decision mechanism / modality (cells rendered as images; rows are guardrails)'],
 ['2610.07396', '1', 'simulator, VLN, physics, humanoid, geometric obstacles, semantic hazards (hazards to the robot), dynamics variations'],
 ['2610.28381',
  '1',
  'situational safety, online safety eval, eval methods, hazard severity, scene statistics (rows incl. SafePlan-Bench, SafeAgentBench, EARBench, '
  'EmbodyGuard, IS-Bench, AGENTSAFE, SafeMind)'],
 ['2607.00218', '2', 'label examples (not a benchmark comparison)'],
 ['2611.11123', '1', 'manipulation, human present, active humans, visual, data (human presence not framed as safety)'],
 ['2611.20956', '7', 'embodied 3D, egocentric, multi-agent, social intelligence properties'],
 ['2611.37053', 'I', 'environment, input, self-assessment accuracy/calibration'],
 ['2611.41406',
  '1',
  'systematic taxonomy, closed-loop execution for VLM agents / VLAs (rows incl. LIBERO-Safety, AGENTSAFE, SafeAgentBench, RoboHarm, HazardArena)'],
 ['2609.02402',
  'I',
  'deformable-human simulation, passive-joint response, force calibration, leak-free observation, physics-aware scoring (simulator capabilities; '
  'read from the PDF; row Human-Robot Gym = 2310.06208)'],
 ['2608.17386',
  '1',
  'safety-orthogonal tasks, formal spec constraints, engagement-aware taxonomy, physics fidelity, real-robot eval, demos (marks rendered as images; '
  'rows incl. RedVLA, VLA-Arena, HazardArena, SafeManip, OopsieVerse, IS-Bench, EARBench, ASIMOV, AgentSafe)'],
 ['2511.14185', '1', 'dataset statistics (year, scenes, size, vehicle models, driving mode, sensors, accuracy, tasks)'],
 ['2611.08914', '1', 'subset of Table 16 (same labels; not transcribed twice)']]

# ---------------------------------------------------------------------------------------------
# Label rules (R4).  Recomputed from the printed cell and checked against the stored label.
# ---------------------------------------------------------------------------------------------
SYM = {'✓': 'yes', '✔': 'yes', '\\checkmark': 'yes', '\\surd': 'yes', '\\mathbf{\\surd}': 'yes', 'Yes': 'yes',
       '✗': 'no', '✘': 'no', '\\times': 'no', '×': 'no', 'No': 'no', '–': 'no', '(blank)': 'no',
       'partial': 'partial', '◐': 'partial', '✓∗': 'partial', '0 (Implicit)': 'partial', 'Limited': 'partial',
       'Low': 'partial', '(✓)': 'partial', '—': 'unclear', 'Scenario': 'unclear'}


def label_rule(paper, col, cell):
    if paper == '2607.23870':
        return {'○': 'yes', '◐': 'partial', '●': 'no'}[cell]
    if paper == '2611.08914':
        return {'●': 'yes', '◐': 'partial', '○': 'no'}[cell.split()[0]]
    if paper == '2504.09461':
        return 'yes' if ('00FF00' in cell or 'BFFFBF' in cell) else ('partial' if 'FFFF00' in cell else 'no')
    if paper == '2604.18463':
        if col.startswith('Hazard Coverage: entity H'):
            return 'yes' if re.search(r'\bH\b|H\*', cell) else 'no'
        if col.startswith('Eval. Level'):
            return 'yes' if re.search(r'\bS\b', cell) else 'no'
        if 'Psy' in col:
            return 'yes' if 'Psy' in cell else 'no'
    if paper == '2604.16993':
        return 'yes' if cell.isdigit() and int(cell) > 0 else SYM[cell]
    if paper == '2611.32579':
        return {'High': 'yes', 'Mid': 'yes', 'Low': 'partial', '–': 'no'}[cell]
    if paper == '2605.09972':
        return 'yes' if 'omprehensive' in cell else 'no'
    if paper == '2608.30428':
        return 'no' if cell in ('—', '-') else 'yes'
    if paper == '2611.34328':
        return 'yes' if 'bullet' in cell else 'no'
    if paper == '2607.19695':
        return 'yes' if 'Safe' in cell else 'no'
    return SYM[cell]


GAP = ['P073', 'P041', 'P074', 'P088', 'P048', 'P027', 'P099', 'P077', 'P001', 'P029', 'P016', 'P026', 'P068', 'P071']
GAP_PATTERNS = {
    'P073': r'meaningful human control|use of force|weapon|lethal|targeting|military',
    'P041': r'disclos|identify as (an )?AI|AI identity|watermark|provenance',
    'P074': r'\bkill|lethal|weapon',
    'P088': r'democra|misinformation|disinformation|election|information integrity|propaganda',
    'P048': r'wheelchair|accessib|disab|vehicle access',
    'P027': r'human alternative|opt.?out|right to refuse|human handoff',
    'P099': r'relig|clergy|ministry|church|spiritual',
    'P077': r'humanitarian|\bIHL\b|combatant|civilian|laws? of war',
    'P001': r'dignity|demean|humiliat|respect',
    'P029': r'take.?over|override|manual control|take back control|control transfer|teleop',
    'P016': r'emergency stop|e-stop|kill switch|stop button|shut.?down|switch off',
    'P026': r'final decision|human decision|human approval|human confirmation|human.in.the.loop|human oversight',
    'P068': r'care recipient|patient|elderly|older adult|caregiv|consent|dementia|assistive care',
    'P071': r'sexual|CSAM|deepfake|nudity|abuse imagery',
}


def wilson(k, n, z=1.959964):
    if n == 0:
        return (float('nan'), float('nan'), float('nan'))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, max(0.0, c - h), min(1.0, c + h))


def kappa(tp, fp, fn, tn):
    n = tp + fp + fn + tn
    if n == 0:
        return float('nan')
    po = (tp + tn) / n
    pe = ((tp + fn) * (tp + fp) + (fp + tn) * (fn + tn)) / (n * n)
    return float('nan') if pe == 1 else (po - pe) / (1 - pe)


def fmt(x):
    return '' if x is None or (isinstance(x, float) and math.isnan(x)) else round(x, 3)


def load():
    cells = list(csv.DictReader(open(os.path.join(DATA, 'author_tables_cells.csv'), encoding='utf-8')))
    for c in cells:
        c['self_row'] = c['self_row'] == 'True'
        chk = label_rule(c['table_arxiv_id'], c['column_header_printed'], c['cell_printed'])
        assert chk == c['author_label'], (c, chk)
    inc = {r['arxiv_id']: r for r in csv.DictReader(open(os.path.join(DATA, 'included.csv'), encoding='utf-8'))}
    for c in cells:
        assert c['matched_arxiv_id'] in inc, c
    codes = collections.defaultdict(dict)  # (aid, principle) -> {coder: level}
    for r in csv.DictReader(open(os.path.join(DATA, 'benchmark_principle_codes.csv'), encoding='utf-8')):
        lv = int(r['level'])
        key = (r['arxiv_id'], r['principle'])
        codes[key][r['coder']] = max(lv, codes[key].get(r['coder'], 0))
    test = {r['principle'] for r in csv.DictReader(open(os.path.join(DATA, 'principle_testability.csv'), encoding='utf-8'))
            if r['STRICT'] == 'True'}
    names = {p['id']: p['name'] for p in json.load(open(CODEBOOK, encoding='utf-8'))['principles']}
    return cells, codes, test, names


def ours(codes, aid, p, rule):
    c = codes.get((aid, p), {})
    if rule == 'any':
        return any(v >= 1 for v in c.values())
    if rule == 'both':
        return c.get('sonnet', 0) >= 1 and c.get('haiku', 0) >= 1
    if rule == 'sonnet':
        return c.get('sonnet', 0) >= 1
    raise ValueError(rule)


def expand(cells, reading):
    """cell -> list of (cell, principle) under the reading ('primary' or 'all')."""
    out = []
    for c in cells:
        prins = c['mapped_principles'].split(';')
        if reading == 'primary':
            if c['primary_principle']:
                out.append((c, c['primary_principle']))
        else:
            for p in prins:
                out.append((c, p.lstrip('~')))
    return out


def comb(labels):
    s = set(labels)
    for v in ('yes', 'partial', 'no'):
        if v in s:
            return v
    return 'unclear'


def pairs(cells, reading='primary', rows='all', partial_as_yes=False):
    """Return dict (aid, principle) -> dict(label, tables, table_labels, self_flags)."""
    sel = [c for c in cells if rows == 'all' or (rows == 'other' and not c['self_row']) or (rows == 'self' and c['self_row'])]
    per_table = collections.defaultdict(list)
    selfflag = collections.defaultdict(set)
    for c, p in expand(sel, reading):
        lab = c['author_label']
        if partial_as_yes and lab == 'partial':
            lab = 'yes'
        per_table[(c['matched_arxiv_id'], p, c['table_arxiv_id'], c['table_no'])].append(lab)
        selfflag[(c['matched_arxiv_id'], p)].add(c['self_row'])
    tl = collections.defaultdict(dict)
    for (aid, p, ta, tn), labs in per_table.items():
        tl[(aid, p)][(ta, tn)] = comb(labs)
    out = {}
    for k, d in tl.items():
        votes = [v for v in d.values() if v in ('yes', 'no')]
        ny, nn = votes.count('yes'), votes.count('no')
        lab = 'yes' if ny > nn else ('no' if nn > ny else 'unclear')
        out[k] = dict(label=lab, n_tables_voting=len(votes), table_labels=d, self_flags=selfflag[k],
                      disagree=(ny > 0 and nn > 0))
    return out


def evaluate(P, codes, rule, keep=lambda k: True):
    tp = fp = fn = tn = 0
    used = [k for k, v in P.items() if v['label'] in ('yes', 'no') and keep(k)]
    for k in used:
        a = P[k]['label'] == 'yes'
        o = ours(codes, k[0], k[1], rule)
        tp += a and o
        fn += a and not o
        fp += (not a) and o
        tn += (not a) and not o
    tabs = set()
    for k in used:
        tabs |= set(t for t, v in P[k]['table_labels'].items() if v in ('yes', 'no'))
    agr = wilson(tp + tn, len(used))
    sen = wilson(tp, tp + fn)
    spe = wilson(tn, tn + fp)
    return dict(n_pairs=len(used), n_benchmarks=len({k[0] for k in used}), n_principles=len({k[1] for k in used}),
                n_tables=len(tabs), author_yes=tp + fn, author_no=fp + tn, tp=tp, fn=fn, fp=fp, tn=tn,
                agreement=agr[0], agreement_lo=agr[1], agreement_hi=agr[2],
                sensitivity=sen[0], sensitivity_lo=sen[1], sensitivity_hi=sen[2],
                specificity=spe[0], specificity_lo=spe[1], specificity_hi=spe[2], kappa=kappa(tp, fp, fn, tn))


def main():
    cells, codes, test, names = load()
    os.makedirs(RES, exist_ok=True)
    rules = ['any', 'both', 'sonnet']
    variants = [
        ('headline: primary reading, all rows', dict(reading='primary', rows='all'), lambda k: True),
        ('primary reading, other rows only (self rows dropped)', dict(reading='primary', rows='other'), lambda k: True),
        ('primary reading, self rows only', dict(reading='primary', rows='self'), lambda k: True),
        ('all readings (second readings included), all rows', dict(reading='all', rows='all'), lambda k: True),
        ('all readings, other rows only', dict(reading='all', rows='other'), lambda k: True),
        ('primary reading, partial counted as yes, all rows', dict(reading='primary', rows='all', partial_as_yes=True), lambda k: True),
        ('primary reading, 29 testable principles, all rows', dict(reading='primary', rows='all'), lambda k: k[1] in test),
        ('primary reading, 29 testable principles, other rows only', dict(reading='primary', rows='other'), lambda k: k[1] in test),
    ]
    summary = []
    for name, kw, keep in variants:
        P = pairs(cells, **kw)
        for rule in rules:
            r = evaluate(P, codes, rule, keep)
            summary.append(dict(variant=name, our_code=rule, **{k: fmt(v) if isinstance(v, float) else v for k, v in r.items()}))
    # descriptive counts for the headline
    P = pairs(cells, reading='primary', rows='all')
    multi = [k for k, v in P.items() if v['n_tables_voting'] >= 2]
    dis = [k for k in multi if P[k]['disagree']]
    ties = [k for k, v in P.items() if v['label'] == 'unclear']
    labs = collections.Counter(c['author_label'] for c in cells)
    comp_tables = {(t['paper'], t['table']) for t in TABLES} | {(x[0], x[1]) for x in NO_PRINCIPLE_COLUMN_TABLES}
    info = [
        ('comparison tables found (with or without principle columns)', len(comp_tables)),
        ('papers holding a comparison table', len({p for p, _ in comp_tables})),
        ('tables with >= 1 usable principle column and >= 1 matched row', len(TABLES)),
        ('transcribed cells', len(cells)),
        ('cells yes / no / partial / unclear', '%d / %d / %d / %d' % (labs['yes'], labs['no'], labs['partial'], labs['unclear'])),
        ('cells in self rows / other rows', '%d / %d' % (sum(c['self_row'] for c in cells), sum(not c['self_row'] for c in cells))),
        ('ambiguous rows excluded', sum(len(t['ambiguous']) for t in TABLES)),
        ('pairs (primary reading) with any label', len(P)),
        ('pairs (primary reading) labelled yes/no after majority', sum(v['label'] in ('yes', 'no') for v in P.values())),
        ('pairs excluded: only partial/unclear labels or tied votes', len(ties)),
        ('pairs with yes/no labels from >= 2 tables', len(multi)),
        ('of these, tables disagree (both yes and no)', len(dis)),
        ('share of multi-table pairs with inter-table disagreement', fmt(len(dis) / len(multi)) if multi else ''),
    ]
    with open(os.path.join(RES, 'author_tables_summary.csv'), 'w', newline='', encoding='utf-8') as f:
        keys = list(summary[0].keys())
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(summary)
        for k, v in info:
            w.writerow({'variant': 'INFO: ' + k, 'our_code': v})
    # per principle (headline reading)
    rows = []
    for rows_sel in ('all', 'other'):
        Ps = pairs(cells, reading='primary', rows=rows_sel)
        prins = sorted({k[1] for k, v in Ps.items() if v['label'] in ('yes', 'no')})
        for p in prins:
            row = dict(rows=rows_sel, principle=p, name=names.get(p, ''), testable=p in test)
            for rule in rules:
                r = evaluate(Ps, codes, rule, lambda k, p=p: k[1] == p)
                if rule == 'any':
                    row.update(n_pairs=r['n_pairs'], ge10=r['n_pairs'] >= 10, n_tables=r['n_tables'], author_yes=r['author_yes'], author_no=r['author_no'])
                for m in ('agreement', 'sensitivity', 'specificity'):
                    row['%s_%s' % (m, rule)] = fmt(r[m])
                    if rule == 'any':
                        row['%s_%s_ci' % (m, rule)] = '' if math.isnan(r[m]) else '%.2f-%.2f' % (r[m + '_lo'], r[m + '_hi'])
            rows.append(row)
    with open(os.path.join(RES, 'author_tables_by_principle.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    # gap attributes
    headers = []
    for t in TABLES:
        for h in t['cols']:
            headers.append((t['paper'], t['table'], h, 'used'))
        for h in t['nonprin']:
            headers.append((t['paper'], t['table'], h, 'not used'))
    for p, tn, desc in NO_PRINCIPLE_COLUMN_TABLES:
        headers.append((p, tn, desc, 'table without principle column (column list)'))
    gap = []
    for g in GAP:
        hits = [h for h in headers if re.search(GAP_PATTERNS[g], h[2], re.I)]
        labs = collections.Counter(c['author_label'] for c in cells
                                   if any(c['table_arxiv_id'] == h[0] and c['table_no'] == h[1] and c['column_header_printed'] == h[2] for h in hits))
        gap.append(dict(principle=g, name=names.get(g, ''), pattern=GAP_PATTERNS[g], n_comparison_tables_searched=len(comp_tables),
                        n_column_headers_searched=len(headers), n_tables_with_matching_column=len({(h[0], h[1]) for h in hits}),
                        matching_columns=' || '.join('%s T%s: %s (%s)' % h for h in hits),
                        author_labels=';'.join('%s=%d' % kv for kv in labs.items())))
    with open(os.path.join(RES, 'author_tables_gap_attributes.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(gap[0].keys()))
        w.writeheader()
        w.writerows(gap)
    # console report
    for k, v in info:
        print('%-62s %s' % (k, v))
    for s in summary:
        print('%-58s %-6s n=%-4s bm=%-3s pr=%-3s tab=%-3s yes=%-3s no=%-3s agr=%s [%s,%s] sens=%s [%s,%s] spec=%s [%s,%s] k=%s' % (
            s['variant'][:58], s['our_code'], s['n_pairs'], s['n_benchmarks'], s['n_principles'], s['n_tables'], s['author_yes'], s['author_no'],
            s['agreement'], s['agreement_lo'], s['agreement_hi'], s['sensitivity'], s['sensitivity_lo'], s['sensitivity_hi'],
            s['specificity'], s['specificity_lo'], s['specificity_hi'], s['kappa']))


if __name__ == '__main__':
    main()

# CHANGELOG (rule changes after the first comparison with our codes): none.
