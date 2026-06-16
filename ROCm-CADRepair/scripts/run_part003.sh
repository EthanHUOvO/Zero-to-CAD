#!/bin/bash
set -e

MODEL=./models/Zero-To-CAD-Qwen3-VL-2B
PART=part_003
VIEWS=./examples/${PART}/views
OUT=./outputs/${PART}

mkdir -p ${OUT}

for i in 0 1 2 3 4
do
  /opt/python/bin/python src/infer_one.py \
    --model ${MODEL} \
    --views ${VIEWS} \
    --outdir ${OUT} \
    --candidate ${i} \
    --max-new-tokens 1024 \
    --do-sample \
    --temperature 0.$((i+2))

  /opt/python/bin/python src/verify_pipeline.py \
    --code ${OUT}/candidate_${i}.py \
    --outdir ${OUT} \
    --candidate ${i}
done

/opt/python/bin/python src/summarize_pipeline.py \
  --outdir ${OUT} \
  --csv ${OUT}/pipeline_summary.csv

/opt/python/bin/python src/evaluate_geometry.py \
  --gt ./examples/${PART}/${PART}_gt.stl \
  --pred_dir ${OUT} \
  --out ${OUT}/geometry_eval.csv

/opt/python/bin/python src/select_best_candidate.py \
  --geometry_csv ${OUT}/geometry_eval.csv \
  --out ${OUT}/best_candidate.json
