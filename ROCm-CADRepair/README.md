# ROCm-CADRepair

基于 AMD ROCm 的 Zero-to-CAD 多候选 CAD 程序生成、执行验证、fallback 修复与几何质量筛选系统。

本项目不是简单调用 Zero-to-CAD 模型生成文本，而是将其扩展为一个可执行的 CAD 工作流：输入 8 视角零件图像，在 AMD ROCm GPU 上生成 CadQuery 程序，随后通过 CadQuery/OpenCascade 真实执行验证，失败时进入 safe fallback / repair 流程，最后导出 STEP/STL 并进行几何质量评价。

## Pipeline

```text
8-view images
    ↓
Zero-to-CAD inference on AMD ROCm GPU
    ↓
CadQuery candidate programs
    ↓
Raw CadQuery execution
    ↓
Safe fallback / repair if raw execution fails
    ↓
STEP/STL export
    ↓
Geometry evaluation
    ↓
Best candidate selection
```

## Main Features

- AMD ROCm 上的 Zero-to-CAD 单卡推理
- 多候选 CadQuery 程序生成
- CadQuery/OpenCascade 真实执行验证
- raw-first fallback 策略
- safe 修复：移除 shell / fillet / chamfer 等高风险几何操作
- 错误类型统计：StdFail_NotDone、Standard_Failure、NameError、ValueError
- STEP/STL 导出
- 几何质量评价：watertight、bounding box error、volume error
- 最佳候选选择

## Environment

实验环境使用平台自带 Python：

```bash
/opt/python/bin/python
```

检查 ROCm PyTorch：

```bash
/opt/python/bin/python - <<'PY'
import torch
print("torch:", torch.__version__)
print("hip:", torch.version.hip)
print("cuda available:", torch.cuda.is_available())
print("gpu count:", torch.cuda.device_count())
PY
```

安装上层依赖：

```bash
/opt/python/bin/python -m pip install -r requirements.txt
```

模型权重不包含在本仓库中。请将 Zero-to-CAD 模型放置到：

```text
models/Zero-To-CAD-Qwen3-VL-2B/
```

## Quick Start

生成 part_002 / part_003 的测试样例：

```bash
/opt/python/bin/python src/create_part002.py
/opt/python/bin/python src/create_part003.py
```

单个候选推理：

```bash
/opt/python/bin/python src/infer_one.py \
  --model ./models/Zero-To-CAD-Qwen3-VL-2B \
  --views ./examples/part_003/views \
  --outdir ./outputs/part_003 \
  --candidate 0 \
  --max-new-tokens 1024
```

执行完整验证 pipeline：

```bash
/opt/python/bin/python src/verify_pipeline.py \
  --code ./outputs/part_003/candidate_0.py \
  --outdir ./outputs/part_003 \
  --candidate 0
```

汇总结果：

```bash
/opt/python/bin/python src/summarize_pipeline.py \
  --outdir ./outputs/part_003 \
  --csv ./outputs/part_003/pipeline_summary.csv
```

几何评价：

```bash
/opt/python/bin/python src/evaluate_geometry.py \
  --gt ./examples/part_003/part_003_gt.stl \
  --pred_dir ./outputs/part_003 \
  --out ./outputs/part_003/geometry_eval.csv
```

最佳候选选择：

```bash
/opt/python/bin/python src/select_best_candidate.py \
  --geometry_csv ./outputs/part_003/geometry_eval.csv \
  --out ./outputs/part_003/best_candidate.json
```

## Current Experimental Summary

当前实验中：

- part_001：raw 成功率 3/9，pipeline 成功率 9/9。
- part_002：raw 成功率 3/5，pipeline 成功率 3/5。
- part_003：raw 成功率 1/5，pipeline 成功率 4/5。

实验表明，Zero-to-CAD 原始输出并不总能直接通过 CAD 几何内核执行。真实执行验证、错误分析和 fallback 修复对于提高 STEP/STL 导出成功率是必要的。

## Repository Structure

```text
src/                 core scripts
scripts/             runnable shell scripts
examples/            generated CAD samples and 8-view images
docs/results/        experiment summaries
outputs_sample/      small exported demo outputs
models/              placeholder for local model weights, ignored by git
```
