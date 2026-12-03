# Per-exam system scores (`nlst_exam_scores.csv`)

One row per analysed NLST CT screening exam (72,538 exams of 26,234 participants), as used in the manuscript
*Deep-learning nodule detection versus trial radiologists at matched sensitivity in 72,538 lung screening CT exams*.
Written by `paper/export_exam_scores.py` from the analysis table; scores are at full float64 precision
(read with `pandas.read_csv(..., float_precision="round_trip")` for bit-exact values).

**The file contains no outcomes, screen results or other clinical data.** To reproduce the analyses, obtain the
NLST clinical tables from The Cancer Imaging Archive (DOI 10.7937/TCIA.HMQ8-J677) and join on `pid` and `round`;
the outcome definition is implemented in `lungcad/wp4/labels.py`. Joined to the analysis table, these scores reproduce
the primary results exactly (difference in false-positive rate at the radiologists' sensitivity +0.320449 at baseline
and +0.449177 after baseline; temporal comparison +0.046699).

| Column | Meaning |
|---|---|
| `pid` | NLST participant identifier |
| `round` | NLST screening round (0 = T0, 1 = T1, 2 = T2). The "baseline" exam of the paper is each participant's first screen received, which is not always round 0 |
| `series_uid` | DICOM SeriesInstanceUID of the analysed CT series (TCIA NLST collection) |
| `fold` | Participant-level fold (0-4, stratified by cancer status) used for the out-of-fold aggregator scores |
| `max_fused_B_s0` | **Primary system**: detector and multi-scale false-positive reducer, fused score, highest candidate score per exam (0 if no candidate) |
| `max_p1` | Detector alone |
| `max_p2_B_s0` | False-positive reducer alone |
| `max_fused_B_s1`, `max_fused_B_s2` | Primary system with the second and third training seed of the reducer |
| `max_fused_Bens` | Three-seed ensemble of the reducer, fused |
| `max_fused_A_s0` | Single-scale reducer, fused |
| `max_fused_C_s0` | Cross-scale attention reducer, fused |
| `gbm_single` | FeatureGBM on single-scan candidate features, trained on all exams (out of fold) |
| `mil` | AttentionMIL over the ten highest-scoring candidates (out of fold) |
| `gbm_single_after` | FeatureGBM with single-scan features, trained on after-baseline exams only (out of fold); empty for baseline exams |
| `gbm_temporal_after` | FeatureGBM with single-scan and temporal features, trained on after-baseline exams only (out of fold); empty for baseline exams |

Licence: CC BY 4.0 (derived from the NLST images, which are released under CC BY 4.0). SHA-256 of the file:
`52e3d9bc48320e966fdf5247532c9482774e08d95e4fa57d215974fc513cfa5d`.
