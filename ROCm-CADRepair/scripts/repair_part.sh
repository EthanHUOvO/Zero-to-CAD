#!/bin/bash
set -e

PART=$1
NUM=$2

if [ -z "$PART" ] || [ -z "$NUM" ]; then
  echo "Usage: bash scripts/repair_part.sh part_003 5"
  exit 1
fi

OUT=./outputs/${PART}

for i in $(seq 0 $((NUM-1)))
do
  echo "Repair ${PART}, candidate ${i}"
  /opt/python/bin/python src/repair_candidate.py \
    --code ${OUT}/candidate_${i}.py \
    --outdir ${OUT} \
    --candidate ${i} || true
done
