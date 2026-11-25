# WP4: notes and deviations from the pre-specified plan

This file records, with a date, every fixed artefact and every deviation from `report/wp4_nlst_prespec.md`.

## Note 1 — 9 Nov 2026: participant splits fixed

- File: `nlst/meta/wp4_splits.csv`, written by `scripts/40_wp4_splits.py` (StratifiedKFold(5, shuffle,
  random_state=0) over participants sorted by pid, stratified by "any cancer-present exam").
- 26,234 participants. Cancer participants per fold: 132 / 132 / 132 / 132 / 131. Exams per fold:
  14,491 / 14,577 / 14,477 / 14,507 / 14,486.
- **SHA-256 `5db6a5b69b757de47523a5283a733b0aab479c3b65ba60d0e1f259f6497816cf`.**
- K5 passed. At this time no WP4 model output existed: NLST inference had not been run, and no aggregator had been
  trained.

## Note 2 — 9 Nov 2026: registration settings fixed by K3 (no outcome or model output involved)

- First K3 run (5 random scans, `random_state=0`): 4 of 5 recovered the known transform to ≤ 0.05 mm, but one stalled
  at 1.74 mm. The rigid stage cannot absorb scale or shear, and the affine stage stopped early. K3 failed.
- Settings changed to 500 iterations, minimum step 1e-4, gradient tolerance 1e-8. With them that case reached 0.58 mm
  and all 5 passed.
- A validation run on 10 **other** scans (`random_state=1`) exposed an empty lung mask. The archive crop keeps only a
  10 mm margin, so the lungs can touch the crop border, and `lung_mask_classical` then removes them as outside air.
  A fallback was added: below 1 L, keep the air components ≥ 10 % of the largest without the border rule.
- With both changes, K3 **PASS** on those 10 scans: mean error 0.01–0.33 mm, Dice 0.989–0.999.
- Real T0→T1 pairs (8 random participants, QC only): Dice 0.895–0.964, all ≥ 0.85, about 5 s per pair.

## Note 3 — 9 Nov 2026: registration mask fallback changed after the first real-pair test (QC only, label-free)

- On the first 12 real prior/current pairs, 3 failed the Dice ≥ 0.85 QC (0.75–0.78), all with the Note 2 fallback
  mask. The visual check showed correct anatomical alignment. The fallback mask, however, had kept the air outside the
  body, so the Dice penalised the mask, not the registration.
- New fallback (still used only when `lung_mask_classical` gives < 1 L): remove border-touching air **per axial
  slice**, then keep the 3D components ≥ 10 % of the largest.
- Result: 12/12 pairs pass (Dice 0.916–0.974). K3 rerun on the same 10 scans: **PASS** (0.015–0.219 mm).
- The 12 superseded results are kept in `work/wp4/registration/_superseded_v1/`. The registration thresholds
  (Dice 0.85, matching radius) are unchanged.

## Note 4 — 9 Nov 2026: implementation details fixed while writing the code (before any NLST model output existed)

These items are not changes to any hypothesis or decision rule. They fill in details the plan left open, and they
were fixed while the code was tested on a fully synthetic cohort (`wp4_dev/selftest.py`).

1. **H2 training set.** Both FeatureGBMs of the H2 pair (single-scan and temporal) are trained on the after-baseline
   exams of the training folds only. They are evaluated out-of-fold on the after-baseline exams. Only the features
   differ. The RQ5 secondary `gbm_single` is trained on all exams.
2. **Temporal features**, taken from the exam's top candidate and the exam:
   - present on the prior screen; diameter change; score change;
   - prior exam's maximum score; gap in days (from the DICOM StudyDate);
   - confident (≥ 0.5) new and matched candidate counts;
   - indicators for no usable prior and for registration failure. A registration failure also sets the no-prior
     indicator.
3. **AttentionMIL.** The extra per-candidate inputs are [fused score, largest diameter / 10, z-fraction]. The
   training loop is a copy of `lungcad/wp4/aggregators.train_mil` with a device argument (same model, optimiser, loss,
   batch size, 40 epochs). `aggregators.py` is tracked and is not edited during the ablation run.
4. **Matching vs radiologist records.** This is computed at exam level: pre-existing / growth records in `ctabc`
   (code 51) against the top candidate's match and diameter change. The slice-level version (±5 slices) needs the
   orientation of the NLST slice numbering, which will first be verified on the Farina nodules. Until then only the
   exam-level version is reported.
5. **Ceiling of the matched-sensitivity rule (reported, not a new rule).** The synthetic test showed that the rule
   is discontinuous. When the system's ROC has a plateau just below the radiologists' sensitivity (cancer exams with
   no candidate at all score 0, tied with every other candidate-free exam), reaching s* can add a whole block of exams
   at once. The bootstrap distribution of the FPR then becomes bimodal. The analysis therefore also reports, per group,
   the share of cancer exams with at least one candidate ("sensitivity ceiling") and flags when it is below the
   radiologists' sensitivity. The pre-specified rule and the verdict wording are unchanged.

## Note 5 — 9 Nov 2026: Farina 2025 nodules mapped, and the detection rule fixed (label-free; before any NLST output)

- 1,930 of the 1,996 nodules lie in our primary series (the other 66 are on other reconstructions and are not used).
- **Orientation**, chosen on the images only: the share of nodules whose 3 × 3 × 3 neighbourhood in the archive
  exceeds −500 HU is **0.933** with the documented (i = column, j = row, k ascending) orientation, against
  0.51–0.57 for the three other variants and 0.21 for random in-lung points. The documented orientation is used.
  Output: `work/wp4/farina/farina_world.csv`.
- **Detection rule** (fills in what the plan left open): a nodule is detected if a candidate with score ≥ the
  threshold lies within 10 mm.
- **Operating points, fixed on LUNA16** (pooled 888 test scans, own regime, seed 0), the thresholds where the system
  first reaches 90 / 95 % sensitivity:
  - detector alone: 0.804 / 0.297;
  - B fused: 0.489 / 0.246;
  - also "any candidate" (0.02).
- Reported overall and by Farina's per-nodule cancer label. The cancer label is read only in the `sensitivity`
  step, which needs the committed plan (`wp4_dev/guard.py`).
- **Slice orientation now verified** (k ascending with world z). This allows the slice-level matching against `ctab`
  that Note 4 item 4 deferred, if `sct_slice_num` follows the same convention. That is to be checked on the exams where
  both a Farina nodule and a `ctab` record exist (label-free: slice numbers only).

## Note 6 — 17 Nov 2026: image input decided by the Section 3 check: native (label-free; no outcome joined)

- **K2** passed (after a JSON-serialisation fix in `scripts/41_wp4_infer.py`, no logic change): 760/760 identical candidates,
  max |Δp1| 1e-16, max |Δfused| 2.0e-4, CPM 0.91837 = S6 own/B/fold0/seed0.
- **Check** on the 1,955-series sample, full WP4 system, both inputs (archive 4.64 h, native 4.19 h on the GPU at 300 W;
  1,955/1,955 series each, no failures). Output: `work/wp4/input_decision.json`.
  - Confident detections (score ≥ 0.5): 3,636 archive, 3,986 native, 3,106 matched.
  - Agreement (mean of both directions) **0.815**, criterion ≥ 0.891: **not met**.
  - Spearman of the per-exam maximum fused score **0.929**, criterion ≥ 0.90: met.
  - Both are required, so by the pre-specified rule **all of WP4 uses native-resolution input**.
- The archive changes the confident detections more than a real reconstruction-kernel change does, while the exam-level
  ranking is largely kept. It is reported as a finding (Chapter 5), not acted on further.
- **Implementation** (no change to the converter or the model code):
  - `lungcad.data.nlst.NATIVE` can now be set with `LUNGCAD_NLST_NATIVE`; the default (the P2 sample on thesis-data) is unchanged.
  - The full set goes to `/mnt/nlst-data/nlst_native_detector/` (decision 10.3). The 1,955 sample is copied there, so the
    sample series are byte-identical to the ones the check used. Two sample series re-converted into a test store were
    byte-identical to the stored ones.
  - `scripts/47_wp4_native_convert.py` converts the 72,545 series with `convert_native` (as `scripts/20`).
  - `scripts/41_wp4_infer.py --converted-only` runs inference on the series already converted, so inference can start
    before the conversion ends. A final pass without the flag requires every series. setup.json records `native_root`.
  - Chain: `scripts/wp4_native_chain.sh`. User, 17 Nov: one CPU-heavy job at a time, so the conversion starts only after
    registration. Inference (GPU) runs alongside the conversion; the GPU-plus-one-CPU-job pairing was measured on 17 Nov
    (9 h, CPU max 62 °C, GPU max 68 °C at 300 W).

## Note 7 — 19 Nov 2026: registration finished; WP4 modules moved to `lungcad/wp4` (label-free)

- **Registration** (`scripts/42`, 10 procs, 44 h, ended 06:07): 46,308 pairs, 0 processing errors.
  - 45,172 pass the Dice ≥ 0.85 QC (97.55 %). Median Dice 0.957 (IQR 0.942–0.967), 1st percentile 0.712.
  - Pass rate by transition: T0→T1 97.0 % (23,359), T1→T2 98.2 % (22,329), T0→T2 96.9 % (620).
  - Pairs with the fallback mask (NOTES 3): 7,030, pass rate 95.7 % (97.9 % without it).
  - The 1,136 failures are handled as pre-specified (NOTES 4 item 2: registration-failure indicator, no-prior indicator set).
  - Summary: `work/wp4/registration/summary.json`.
- **Visual check**, 30 random pairs (`--qc-montage 30`, random_state 0; `work/wp4/registration/qc_montage_1-5.png`):
  29 well aligned. One pair ([participant ID redacted], T1→T2, Dice 0.673) is clearly misaligned, and the Dice QC had already failed it.
  No change to the threshold.
- **Move** (planned in the plan's header): `wp4_dev/{guard,labels,metrics,register,selftest,temporal}.py` →
  `lungcad/wp4/` with `git mv`. Only the import paths and the repo-root depth in guard/selftest changed. Self-test
  figures now go to `work/wp4/selftest/`. `scripts/41` does not import these modules, so the running inference is unaffected.
- **Rerun after the move:**
  - K1 PASS, K4 PASS.
  - `scripts/45 --selftest` PASS; the synthetic end-to-end self-test of 43 + 44 PASS.
  - K3 PASS on the 10 scans (`random_state=1`), mean errors 0.013–0.072 mm.
  - The guard still finds the plan commit (1393cc8).
