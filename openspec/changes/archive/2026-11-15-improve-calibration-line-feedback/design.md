# Design

## Context

See proposal.md (Why). Current state relevant to the approach:

- `calibration.reapply()` writes the error to `props.status` and the offending pair to `props.invalid_pair` on failure. On success it resets `invalid_pair` but never touches `status`, so the last error stays and is drawn with the INFO icon.
- Errors from the position step ("origin is above the horizon", reference errors) have no pair, so `invalid_pair` stays -1 and they look like info messages too.
- `Calibrate` always builds camera A from the seeded lines (`reapply()` after `detect()`), so the seed quality decides the camera even for confident photos.
- `_pick_two()` takes the longest inlier, then the candidate with the largest midpoint distance × length.
  - Two segments on one straight line (a horizon) score highest, and they give a degenerate pair.
  - Measured on the Chicago photo: X seed (1,410)-(802,408) and (1477,407)-(1891,406); Z seed two verticals about 600 px apart on the right side.
- `reapply()` runs on every drag event, so anything added to it must stay within a few milliseconds.

## Goals / Non-Goals

**Goals:**
- One measure of input quality that is right for every axis combination and focal mode, including legitimately parallel lines (vanishing point at infinity with a manual or EXIF focal).
- A warning that tells the user which pair to move and how, without blocking the solve.

**Non-Goals:**
- Changing the solver, the detection or the confidence value.
- Auto-correcting the user's lines.
- Warnings for the reference-distance or origin points.

## Decisions

### D1. A separate solve-error flag

**Decision:** add `props.solve_failed` (Bool).
- `reapply()` sets it together with `status` on failure.
- On success, if it was set, `reapply()` clears `status` and the flag.
- The panel uses `solve_failed` (not `invalid_pair >= 0`) to choose the ERROR icon.
- `invalid_pair` keeps its current meaning (which pair to colour orange).

**Alternatives:**
- Clear `status` on every success: this would erase "Calibrated automatically (…)" whenever the height changes.
- Key off `invalid_pair`: this misses position errors, which have no pair.

### D2. Stability by perturbation, not by geometric heuristics

**Decision:** a pure `solve.line_stability(pairs, axes, w, h, focal_px)`.
- It moves each of the 8 endpoints by ±δ perpendicular to its line, with δ = 0.0005 × image diagonal (about 2 px at 4000 px), and re-solves: 16 solves.
- For each pair it returns:
  - the largest rotation of camera A versus the base solve, in degrees (angle of `R_base.T @ R_perturbed`);
  - the largest relative change of the focal length, only when the focal comes from vanishing points;
  - whether any perturbed solve failed, which counts as unstable.
- Thresholds: 3° rotation, 30% focal (planned 1° / 10%; raised during apply because the confident warehouse photo reaches 2.34° / 26%, see tests/data/README.md). The worst pair over threshold is reported.

**Why:** this measures the thing the user cares about (how wrong the camera can be from hand-placement noise) and covers all failure shapes with one rule:
- short lines;
- near-parallel lines close together;
- collinear lines;
- coupling between pairs through the focal length.

Legit parallel verticals with a known focal stay quiet: the direction to an infinite vanishing point barely changes when it flips from +∞ to −∞.

**Alternatives:**
- Angle-between-lines threshold: it flags valid level-camera verticals and misses short lines that are far apart.
- Analytic covariance propagation: it is more exact, but it needs its own derivation and tests for every axis and focal combination, for no visible gain.

**Cost:** 16 extra solves of 3x3 numpy work per drag event, well under 5 ms.

**Moved onto 1.3.1:** `line_stability` takes two or three pairs and finds the principal point again for every nudge, like `solve_state`, so the third pair and the lens shift are part of the measure. A focal length that does not come from the lines (known size, EXIF) is kept while they move: solving the known size again for 16 to 24 nudges would be too slow for dragging. With three pairs it takes about 6 ms.

### D3. Cause and message

The cause is chosen for the flagged pair:
- if one of its lines is shorter than 5% of the image diagonal → "Pair N: line too short; drag it along a longer edge";
- otherwise → "Pair N: lines are nearly parallel and close together; put them on edges far apart in the photo".

The result is stored in:
- `props.line_warning` (String);
- `props.weak_pair` (Int, -1 = none).

Both are cleared when the solve fails (the error takes over) or when the warning goes away. The Camera panel shows the warning under the pair selectors with Blender's built-in `ERROR` icon (a vector UI icon, not a text symbol).

### D4. Dashed drawing for the weak pair

`editor._draw_lines()` draws the weak pair's two segments as dashes: segments of about 8 px with 6 px gaps in region pixels, built as a LINES batch in the same POLYLINE shader and the same axis colour. The thin extensions stay as they are.
- Orange stays reserved for invalid pairs.
- A separate warning colour would hide which axis the pair belongs to.

### D5. Seed separation by perpendicular distance

**Decision:** in `_pick_two()`, score each candidate by its midpoint's perpendicular distance to the first segment's infinite line × its length.
- Candidates closer than 5% of the diagonal to that line are skipped, which removes collinear picks.
- The candidate pool widens from the top 12 to the top 30 inliers by length, so edges on the far side of the image can be found.
- If no candidate passes, the current rule is kept, so the seed never disappears.

**Alternative:** pick the candidate with the best `line_stability`. It is more exact, but it runs a full solve per candidate and couples seeding to both pairs. The perpendicular rule fixes the observed failure, and the warning (D2) catches what is left.

## Risks / Trade-offs

- [Thresholds flag good photos] → tune them on the seeded lines of the 10 test photos. A confident photo (≥ 0.5) must not warn; record the numbers in `tests/data/README.md`.
- [New seeds change regression results] → re-run `tests/core/test_real_photos.py` and `tests/e2e/run_e2e.py`; the accepted thresholds there must still hold.
- [Wider candidate pool picks a weaker second edge] → length is still in the score; a 5%-of-diagonal floor on the second segment's length is added if the regression shows it.
- [Warning flicker while dragging near the threshold] → acceptable; it follows the lines live, like the camera itself.
