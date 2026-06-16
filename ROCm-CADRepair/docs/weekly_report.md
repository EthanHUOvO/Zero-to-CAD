# Weekly Report

本周完成 Zero-to-CAD 在 AMD ROCm 平台上的单卡部署与实验验证。项目实现了从 8 视角输入、ROCm GPU 推理、CadQuery 代码生成、执行验证、fallback 修复，到 STEP/STL 导出的完整流程。

环境方面，服务器可以通过 `rocm-smi` 和 `rocminfo` 识别 AMD GPU，单卡显存约 48GB。自建 Python 环境中 PyTorch ROCm 存在不匹配问题，后续切换到平台自带 `/opt/python/bin/python` 后，GPU tensor 测试和 Zero-to-CAD 推理均可正常运行。单卡推理峰值显存约 4.48GB，GPU 利用率最高约 79%。

系统方面，实现了 Zero-to-CAD 推理、CadQuery 执行验证、safe fallback 修复、raw-first pipeline、错误分析、几何质量评价和最佳候选选择等模块。当前系统不只是生成 CAD 文本，而是通过真实 CadQuery/OpenCascade 执行判断其能否导出 STEP/STL。

实验方面，part_001 的 raw 成功率为 3/9，pipeline 后提升到 9/9。part_002 的 raw 成功率为 3/5，pipeline 保持 3/5，说明 raw-first 策略可以避免过度修复。part_003 的 raw 成功率为 1/5，pipeline 后提升到 4/5，说明复杂结构中 fallback 对提升导出率有效。

几何质量方面，part_002 的最佳候选为 candidate_2，watertight=True，但 bbox 平均误差约 55.7%，volume 误差约 202.1%。part_003 的最佳候选为 candidate_3，watertight=True，bbox 平均误差约 7.8%，volume 误差约 30.4%，几何一致性更好。

下周计划扩展样例数量，完善多级修复策略，引入执行反馈驱动的 LLM 修复，并补充 ROCm 性能数据，包括 GPU 利用率、显存、功耗和推理延迟。
