# Tasks

## 1. Status reflects the current solve

- [x] 1.1 Add `solve_failed` (Bool) to `PP_Calibration` in `blender/props.py`, and verify an old .blend without it loads with the default False (tests/blender/test_persist.py still passes)
- [x] 1.2 In `calibration.reapply()`:
  - set `solve_failed` with `status` on failure;
  - on success, clear `status` and the flag only if the flag was set;
  - verify with a case in `tests/blender/test_line_feedback.py`: drag to "same side of the image centre", then back to a valid layout → `status == ""`, `solve_failed` False.
- [x] 1.3 In `ui.PP_PT_main`, choose the ERROR icon from `solve_failed` instead of `invalid_pair >= 0`, and verify:
  - an origin-above-horizon error shows ERROR;
  - "Calibrated automatically" survives a camera-height change (checks in the background test `tests/blender/test_line_feedback.py`, so no Blender window is needed).

## 2. Stability check in core

- [x] 2.1 Add `solve.line_stability(pairs, axes, w, h, focal_px=None)` (D2): ±δ perpendicular jitter of each endpoint, per-pair max rotation in degrees, max relative focal change, and a failed-solve flag. Verify with unit tests in `tests/core/test_solve.py` on synthetic cameras:
  - long, spread lines → < 1°;
  - one 34 px line in a 3465x2131 frame → over threshold on that pair;
  - two near-parallel verticals 600 px apart → over threshold;
  - parallel verticals far apart with a given focal → under threshold.
- [x] 2.2 Add `solve.line_warning(...)` returning `(pair, cause)` for the worst pair over 1° / 10%, with the short-line cause when a line is < 5% of the diagonal (D3), and verify the cause selection with unit tests for both causes.
- [x] 2.3 Time 100 calls of the stability check on a 4000 px photo, and verify the mean stays under 5 ms (assert in a test marked slow or record it in the test output).

## 3. Warning in the add-on

- [x] 3.1 Add `line_warning` (String) and `weak_pair` (Int, default -1) to props. Fill them in `reapply()` on success and clear them on failure. Verify in `test_ui_editor.py`: a seeded 34 px X line sets `weak_pair == 0` and the "too short" text, and lengthening it clears both.
- [x] 3.2 Show `line_warning` in `PP_PT_camera` under the pair selectors with the built-in `ERROR` icon. Verify by panel draw in the Blender test run, with no exceptions, and visually in the designer's Blender.
- [x] 3.3 Draw the `weak_pair` segments dashed in `editor._draw_lines()` (D4). Verify with a viewport screenshot in a background test or in the designer's Blender (no windowed test runs without asking).

## 4. Seed separation

- [x] 4.1 Change `_pick_two()` to the perpendicular-distance score with the 5% floor and a pool of 30, falling back to the old rule (D5). Verify with a unit test: inlier segments where the two longest are collinear → the chosen pair is not collinear.
- [x] 4.2 Run seeding on the Chicago photo (designer's local file) through `vp_detect` + `lines_from_detection` without touching the scene, and verify:
  - the X lines are no longer both on y≈407;
  - the Z lines are farther apart than 600 px;
  - camera A's horizon is near the sea line (y≈405).

## 5. Regression and thresholds

- [x] 5.1 Run `python -m pytest tests/core` and verify all pass, including `test_real_photos.py` with the new seeds.
- [x] 5.2 Compute the warning on the seeded lines of the 10 photos in `tests/data/media`, and verify no photo with confidence ≥ 0.5 warns. Tune the 1° / 10% thresholds if needed and record the per-photo numbers in `tests/data/README.md`.
- [x] 5.3 Run `python tests/run_blender.py` on Blender 5.2 and 4.2 LTS and `tests/e2e/run_e2e.py`, and verify all are green.
- [x] 5.4 Update `task.md` (status, what changed, open questions), and verify it names this change.

## Workflow follow-up

- The designer checks the Chicago photo in their own Blender: warning text, dashed pair, status clearing.
- Archive the change after the designer's approval, then rebuild the zips and bump the version if it ships as 1.0.1.
