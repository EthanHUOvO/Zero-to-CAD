import argparse
import json
import re
import time
import traceback
from pathlib import Path

import cadquery as cq


def strip_markdown(raw_code: str) -> str:
    return raw_code.replace("```python", "").replace("```", "").strip()


def ensure_imports(code: str) -> str:
    if "import cadquery" not in code:
        code = "import cadquery as cq\n" + code
    return code


def ensure_result_variable(code: str) -> str:
    if re.search(r"(^|\n)\s*result\s*=", code):
        return code
    for name in ["model", "part", "solid", "body", "obj", "assembly"]:
        if re.search(rf"(^|\n)\s*{name}\s*=", code):
            return code + f"\n\nresult = {name}\n"
    assigned = re.findall(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=", code, flags=re.MULTILINE)
    if assigned:
        return code + f"\n\nresult = {assigned[-1]}\n"
    return code


def repair_remove_dangerous_ops(code: str) -> str:
    code = re.sub(r"\.shell\([^\)]*\)", "", code)
    code = re.sub(r"\.fillet\([^\)]*\)", "", code)
    code = re.sub(r"\.chamfer\([^\)]*\)", "", code)
    return code


def repair_shrink_parameters(code: str) -> str:
    def shrink(match):
        op = match.group(1)
        num = float(match.group(2))
        return f".{op}({max(num * 0.25, 0.1):.4f})"
    code = re.sub(r"\.(fillet|chamfer)\(\s*([0-9]+(?:\.[0-9]+)?)\s*\)", shrink, code)
    return code


def execute(code: str, step_path: Path, stl_path: Path):
    namespace = {"cq": cq, "cadquery": cq}
    exec(code, namespace)
    result = namespace.get("result", None)
    if result is None:
        raise RuntimeError("No variable named result found in generated code.")
    cq.exporters.export(result, str(step_path))
    cq.exporters.export(result, str(stl_path))


def try_strategy(name, code, outdir, cid):
    step = outdir / f"candidate_{cid}_{name}.step"
    stl = outdir / f"candidate_{cid}_{name}.stl"
    code_out = outdir / f"candidate_{cid}_{name}.py"
    code_out.write_text(code, encoding="utf-8")
    success, error_type, error_message = False, None, None
    t0 = time.time()
    try:
        execute(code, step, stl)
        success = True
    except Exception as e:
        error_type = type(e).__name__
        error_message = traceback.format_exc()
    t1 = time.time()
    return {
        "strategy": name, "success": success, "time_sec": t1 - t0,
        "code_path": str(code_out),
        "step_path": str(step) if success else None,
        "stl_path": str(stl) if success else None,
        "error_type": error_type,
        "error_message": error_message,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--code", required=True)
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--candidate", type=int, required=True)
    args = parser.parse_args()

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    raw = Path(args.code).read_text(encoding="utf-8")
    base = ensure_result_variable(ensure_imports(strip_markdown(raw)))

    strategies = [
        ("raw_cleaned", base),
        ("shrink_params", repair_shrink_parameters(base)),
        ("remove_risky_ops", repair_remove_dangerous_ops(base)),
        ("safe_result_fix", ensure_result_variable(ensure_imports(repair_remove_dangerous_ops(base)))),
    ]

    all_results, final = [], None
    for name, code in strategies:
        print(f"===== Try strategy: {name} =====")
        r = try_strategy(name, code, outdir, args.candidate)
        all_results.append(r)
        if r["success"]:
            final = r
            break

    if final is None:
        final = {"strategy": "failed", "success": False, "step_path": None, "stl_path": None}

    summary = {
        "candidate": args.candidate,
        "original_code": args.code,
        "final_success": final["success"],
        "selected_strategy": final["strategy"],
        "step_path": final.get("step_path"),
        "stl_path": final.get("stl_path"),
        "all_results": all_results,
    }
    p = outdir / f"repair_candidate_{args.candidate}.json"
    p.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
