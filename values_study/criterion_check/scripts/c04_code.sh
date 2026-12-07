#!/usr/bin/env bash
# Criterion check, step 4: closed pass on the retrieved documents with the main run's settings, unchanged
# (03_annotate.py, codebook_pass2.md, schema_pass2.json, default excerpt limits). Haiku is the primary coder,
# Sonnet the second. Outputs stay in the private work folder.
# Usage: bash c04_code.sh <work_dir>
set -u
S=/home/user/embodied-ai-governance/values_study/scripts; W=${1:-/home/user/work/criterion}
cd $W
for M in haiku sonnet; do
  python3 -I $S/03_annotate.py $W/corpus.csv $W/pass2/$M --model claude-$M-5-5 \
    --codebook values_study/codebook_pass2.md --schema values_study/schema_pass2.json --workers 8 --minutes 240 \
    > $W/pass2/run_$M.log 2>&1
  echo "== $M done $(date -u +%T): $(ls $W/pass2/$M | grep -c '\.json$') outputs; $(tail -n 1 $W/pass2/run_$M.log)"
done
