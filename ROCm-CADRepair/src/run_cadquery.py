import argparse
import json
import time
import traceback
from pathlib import Path

import cadquery as cq


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--code", required=True)
    parser.add_argument("--outdir", required=True)
    parser.add_argument("--candidate", type=int, default=0)
    args = parser.parse_args()

    code_path = Path(args.code)
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    step_path = outdir / f"candidate_{args.candidate}.step"
    stl_path = outdir / f"candidate_{args.candidate}.stl"
    log_path = outdir / f"verify_candidate_{args.candidate}.json"

    raw_code = code_path.read_text(encoding="utf-8")
    code = raw_code.replace("```python", "").replace("```", "").strip()

    namespace = {"cq": cq, "cadquery": cq}
    success, error_type, error_message = False, None, None
    t0 = time.time()

    try:
        exec(code, namespace)
        result = namespace.get("result", None)
        if result is None:
            raise RuntimeError("No variable named result found in generated code.")
        cq.exporters.export(result, str(step_path))
        cq.exporters.export(result, str(stl_path))
        success = True
    except Exception as e:
        error_type = type(e).__name__
        error_message = traceback.format_exc()

    t1 = time.time()
    log = {
        "candidate": args.candidate,
        "code": str(code_path),
        "success": success,
        "cadquery_time_sec": t1 - t0,
        "step_path": str(step_path) if success else None,
        "stl_path": str(stl_path) if success else None,
        "error_type": error_type,
        "error_message": error_message,
    }
    log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

    if success:
        print("Candidate success:", args.candidate)
        print("STEP:", step_path)
        print("STL:", stl_path)
    else:
        print("Candidate failed:", args.candidate)
        print("Error:", error_type)
        print("See:", log_path)


if __name__ == "__main__":
    main()
