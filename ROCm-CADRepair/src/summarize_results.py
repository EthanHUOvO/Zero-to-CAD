import argparse
import json
from pathlib import Path
import pandas as pd

parser = argparse.ArgumentParser()
parser.add_argument("--outdir", required=True)
parser.add_argument("--csv", default=None)
args = parser.parse_args()

outdir = Path(args.outdir)
rows = []
for verify_log in sorted(outdir.glob("verify_candidate*.json")):
    d = json.loads(verify_log.read_text(encoding="utf-8"))
    cid = d.get("candidate")
    infer_path = outdir / f"infer_candidate_{cid}.json"
    infer = json.loads(infer_path.read_text(encoding="utf-8")) if infer_path.exists() else {}
    rows.append({
        "candidate": cid,
        "safe_mode": d.get("safe_mode", False),
        "success": d.get("success"),
        "error_type": d.get("error_type"),
        "inference_time_sec": infer.get("inference_time_sec"),
        "peak_vram_gb": infer.get("peak_vram_gb"),
        "cadquery_time_sec": d.get("cadquery_time_sec"),
        "step_path": d.get("step_path"),
        "stl_path": d.get("stl_path"),
    })
df = pd.DataFrame(rows)
if len(df) > 0:
    df = df.sort_values(["candidate", "safe_mode"])
print(df)
if len(df) > 0:
    raw = df[df["safe_mode"] == False]
    safe = df[df["safe_mode"] == True]
    print("\nRaw success:", int(raw["success"].sum()), "/", len(raw))
    print("Safe success:", int(safe["success"].sum()), "/", len(safe))
if args.csv:
    df.to_csv(args.csv, index=False)
    print("Saved:", args.csv)
