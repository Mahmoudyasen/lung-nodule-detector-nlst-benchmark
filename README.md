# Nodule-detection system versus NLST radiologists at matched sensitivity

Code and the time-stamped analysis plan for the manuscript *Deep-learning nodule detection versus trial radiologists at
matched sensitivity in 72,538 lung screening CT exams* (Yaseen MS, Okatan A; Software Engineering Department, Istanbul
Aydin University).

A frozen two-stage system (3D RetinaNet detector and multi-scale false-positive reducer, trained only on LUNA16) is
applied unchanged to all usable CT screening exams of the National Lung Screening Trial (NLST) and compared, per exam,
with the NLST radiologists at their own sensitivity (H1), and with and without features from the registered prior
screen (H2).

**No NLST images, clinical data or trained weights are included.** The per-exam scores of every system are in
`data/nlst_exam_scores.csv` (since v1.1.0; no outcomes or clinical data, see `data/README.md`). The images and the
public clinical tables are available from The Cancer Imaging Archive (DOI
[10.7937/TCIA.HMQ8-J677](https://doi.org/10.7937/TCIA.HMQ8-J677), CC BY 4.0).

## Time-stamped analysis plan

| File | What it is |
|---|---|
| `report/wp4_nlst_prespec.md` | The analysis plan, byte-identical to the version time-stamped by commit `1393cc8` on 17 Nov 2026 in the project's development repository, before any system score was joined to an outcome. SHA-256 `bf708770a49e51986b03e970033d373207abef8d8c0857fd6d924405baf36a77`. |
| `report/wp4_nlst_prespec_NOTES_at_timestamp.md` | The notes file committed together with the plan (details fixed on 9 Nov 2026, before any NLST system output existed). SHA-256 `fe46c7265d9cf69abee8c3b3780116221899dcad5f90b93634357008de629059`. |
| `report/wp4_nlst_prespec_NOTES.md` | The same notes with the later dated entries (input decision, registration). One participant ID is redacted. |

`lungcad/wp4/guard.py` refuses to join outcomes to scores unless the plan is committed without edits and the
participant splits match the recorded SHA-256.

## Contents

| Path | Purpose |
|---|---|
| `lungcad/` | Preprocessing, NLST conversion, detector and false-positive reducer definitions (inference), score fusion, FROC/CPM, and the NLST analysis modules (`wp4/`: labels and outcome definition, matched-sensitivity metrics, aggregators, registration, temporal features, blinding guard, self-tests) |
| `configs/` | Detector and false-positive reducer configurations |
| `scripts/40_wp4_splits.py` | Participant-level folds (stratified by cancer status) |
| `scripts/41_wp4_infer.py` | Frozen system on NLST (with known-answer check K2 on LUNA16) |
| `scripts/42_wp4_register.py` | Prior-to-current registration and quality control |
| `scripts/43_wp4_aggregate.py` | Exam scores, FeatureGBM, AttentionMIL, temporal features |
| `scripts/44_wp4_analysis.py` | Primary and secondary analyses (K1, K4, H1a/H1b with Holm, H2, secondary tables) |
| `scripts/45_wp4_input_check.py` | Label-free choice between archive and native-resolution input |
| `scripts/46_wp4_farina.py` | Sensitivity for the published NLST nodule positions (Farina et al. 2025) |
| `scripts/47_wp4_native_convert.py` | Native-resolution conversion of the NLST series |
| `paper/` | Manuscript figures, graphical-abstract chart and Table 1 demographics, from the analysis outputs |
| `data/nlst_exam_scores.csv` | Per-exam scores of every system (72,538 exams), written by `paper/export_exam_scores.py`; column guide in `data/README.md` |
| `scripts/32_review_stats.py`, `p2_stats.py`, `e1_multifold.py`, `e1_dose_robustness.py` | Unchanged helpers from the detector's robustness study; script 45 uses their confident-detection matching rule (`match_exam`) |

Training code for the detector and the false-positive reducer is part of a separate publication and is not included.

## Running

Python 3.12; `pip install -r requirements.txt`. Paths are set with environment variables:
`LUNGCAD_DATA` (data and `work/` outputs) and `LUNGCAD_NLST_HDD` (NLST DICOM download). Order: 47 (conversion) →
40 → 41 → 42 → 43 → 44, with 45 and 46 as stand-alone checks; then `paper/make_figures.py` and `paper/demographics.py`.

Check that needs no NLST data: `python -m lungcad.wp4.selftest` (synthetic end-to-end run of scripts 43 and 44).
`python scripts/45_wp4_input_check.py --selftest` also uses synthetic inputs, but it imports the matching rule from
`scripts/32_review_stats.py`, which reads the robustness study's `work/wp0/analysis/e1_dose_pooled/final_cpm.csv` on import. With the clinical tables available, `lungcad.wp4.labels.known_answer_k1()`
reproduces Pinsky et al.'s counts (K1), and `lungcad.wp4.metrics.known_answer_k4()` checks the matched-sensitivity code (K4).
The trained fold-0 detector and reducer checkpoints are required for script 41.

## Citation

See `CITATION.cff`. Licence: MIT.
