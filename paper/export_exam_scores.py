"""Export the per-exam system scores of the NLST evaluation as data/nlst_exam_scores.csv.

Run (ml env, thesis-data mounted):  python -I paper/export_exam_scores.py

The file holds one row per analysed screening exam (72,538) with the NLST participant identifier, screening round,
series instance UID, the participant-level fold used by the trained aggregators, and the exam score of every system
in the paper. It contains NO outcomes, screen results or other clinical data: these are obtained from The Cancer
Imaging Archive (NLST collection) and joined on pid and round. Scores are written at full float64 precision so that
every number in the paper can be reproduced exactly.
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import pandas as pd

SRC = Path("/run/media/stonecold/thesis-data/work/wp4/exam_scores.parquet")
OUT = Path(__file__).resolve().parents[1] / "data" / "nlst_exam_scores.csv"
COLUMNS = ["pid", "round", "series_uid", "fold", "max_fused_B_s0", "max_p1", "max_p2_B_s0", "max_fused_B_s1", "max_fused_B_s2",
           "max_fused_Bens", "max_fused_A_s0", "max_fused_C_s0", "gbm_single", "mil", "gbm_single_after", "gbm_temporal_after"]

d = pd.read_parquet(SRC).rename(columns={"uid": "series_uid"})
assert len(d) == 72538 and not d.duplicated(["pid", "round"]).any()
assert set(d.columns) == set(COLUMNS), set(d.columns) ^ set(COLUMNS)
d = d[COLUMNS].sort_values(["pid", "round"]).reset_index(drop=True)
OUT.parent.mkdir(exist_ok=True)
d.to_csv(OUT, index=False, float_format="%.17g", lineterminator="\n")
sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
print(json.dumps({"rows": len(d), "columns": len(COLUMNS), "file": str(OUT), "bytes": OUT.stat().st_size, "sha256": sha}, indent=1))
