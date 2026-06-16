# Experiment Summary

This project evaluates Zero-to-CAD on an AMD ROCm platform using an execution-guided CAD generation pipeline.

The system generates multiple CadQuery candidate programs from 8-view images, executes them using CadQuery/OpenCascade, applies fallback repair if raw execution fails, exports STEP/STL files, evaluates geometry quality, and selects the best candidate.

Current results:

- part_001: raw success 3/9, pipeline success 9/9.
- part_002: raw success 3/5, pipeline success 3/5.
- part_003: raw success 1/5, pipeline success 4/5.

The major failure types include `StdFail_NotDone`, `Standard_Failure`, `NameError`, and `ValueError`. The results show that generated CAD programs should not be evaluated only as text. Real CAD execution verification and fallback repair are necessary for engineering usability.
