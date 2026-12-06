#!/usr/bin/env bash
# Rerun every analysis on one layer of the document-by-principle matrix.
#
#   bash run_analyses.sh closed|open [tables_dir]
#
# Scripts run a few at a time and each writes a log to <tables_dir>/../analysis/logs/. Outputs go to
# values_study/results/<layer>/ (aggregates only) and, for per-source outputs, to the private analysis folder.
set -u
LAYER="${1:-closed}"; TABLES="${2:-/home/user/work/tables}"
HERE="$(cd "$(dirname "$0")" && pwd)"; LOGS="$(dirname "$TABLES")/analysis/logs"; mkdir -p "$LOGS"
run() { local name="$1"; shift; if python3 "$@" > "$LOGS/${name}_${LAYER}.log" 2>&1; then echo "ok   $name"; else echo "FAIL $name (see $LOGS/${name}_${LAYER}.log)"; fi; }
cd "$HERE"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
run 20_prevalence 20_prevalence.py --layer "$LAYER" --tables "$TABLES" &
run 23_embodiment 23_embodiment_sector.py --layer "$LAYER" --tables "$TABLES" &
run 24_time 24_time.py --layer "$LAYER" --tables "$TABLES" &
run 33_context 33_context_fields.py --layer "$LAYER" --tables "$TABLES" &
wait
for by in voice role wb_region north_south; do run "21_$by" 21_groups.py --by "$by" --layer "$LAYER" --tables "$TABLES" & done; wait
for by in income country legal_force document_form; do run "21_$by" 21_groups.py --by "$by" --layer "$LAYER" --tables "$TABLES" & done; wait
for by in jurisdiction_level stance language_group; do run "21_$by" 21_groups.py --by "$by" --layer "$LAYER" --tables "$TABLES" & done
run 34_tensions 34_tensions_gaps.py --layer "$LAYER" --tables "$TABLES" &
wait
run 30_diversity 30_diversity.py --layer "$LAYER" --tables "$TABLES" &
run 31_worldviews 31_worldviews.py --layer "$LAYER" --tables "$TABLES" &
run 32_operational 32_operationalisation.py --layer "$LAYER" --tables "$TABLES" &
run 35_instruments 35_instruments.py --layer "$LAYER" --tables "$TABLES" &
run 37_voice_adds 37_voice_adds.py --layer "$LAYER" --tables "$TABLES" &
wait
run 36_robustness 36_robustness.py --layer "$LAYER" --tables "$TABLES"
echo "done $LAYER"
