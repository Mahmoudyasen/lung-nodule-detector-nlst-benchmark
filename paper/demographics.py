"""Table 1 demographics: age, sex and smoking status of the participants with at least one analysed exam.

Run from the repository root:  LUNGCAD_DATA=/path/to/data python paper/demographics.py /path/to/nlst_780_prsn_idc_20210527.csv
Reads the exam table written by the WP4 pipeline (work/wp4/exam_scores.parquet) and the NLST participant table.
Coding (NLST data dictionary): gender 1 = male, 2 = female; cigsmok 0 = former, 1 = current smoker at randomisation.
"""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lungcad import config as C

exams = pd.read_parquet(C.WORK / "wp4" / "exam_scores.parquet")
prsn = pd.read_csv(sys.argv[1], usecols=["pid", "age", "gender", "cigsmok"], low_memory=False)
q = prsn[prsn.pid.isin(exams.pid.unique())]
n = len(q)
print(f"participants {n:,}; exams {len(exams):,}")
print(f"age {q.age.mean():.1f} ± {q.age.std():.1f} (mean ± SD)")
print(f"men {int((q.gender == 1).sum()):,} ({100 * (q.gender == 1).mean():.1f}%)")
print(f"current smokers {int((q.cigsmok == 1).sum()):,} ({100 * (q.cigsmok == 1).mean():.1f}%)")
