# Proposal

## Why

On an aerial city photo (3465x2131, Chicago, auto-detect confidence 44%), camera A came out tilted about 7° away from the true view. Its horizon sat about 770 px above the frame, while the sea line in the photo is at y≈405. The add-on never told the user that the lines it was solving from could not give a reliable camera:

- **Bad starting lines.** The automatic seed put both X lines on the same straight line (the sea horizon, y≈407–410). It also put the two Z lines on neighbouring buildings, where they are almost parallel and only about 600 px apart.
- **No warning while editing.** The user then dragged the lines and left a 34 px line in the X pair. The solve still produced a camera, with no hint that it was unstable.
- **Stale error message.** The panel kept showing an old error ("vanishing points are on the same side of the image centre") after later solves had succeeded. A wrong camera looked like a failed one, and the actual problem stayed hidden.

## What Changes

- The status line stops showing a calibration error once the lines solve again. Messages from the operators (Load, Calibrate) are kept.
- The add-on checks how stable the current solve is: it finds how much camera A would rotate, or how much its focal length would change, if the line endpoints moved by about two pixels.
  - Over a threshold, the Camera panel shows a warning that names the pair and the cause (a line too short, or the lines too close to parallel and to each other) and says how to fix it.
  - The affected lines are drawn dashed over the photo.
  - The camera still updates. This is a warning, not an error.
- The automatic seed picks the two lines of each pair so they lie on clearly different lines across the image. It no longer picks two collinear segments, which give no vanishing point at all.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `camera-calibration`: adds three requirements:
  - the status line reflects the current solve;
  - the add-on warns when the line input is unstable;
  - automatically placed lines are well-conditioned.

  Existing requirements keep their text.

## Impact

- `perspective_projector/core/solve.py`: a pure stability check, unit-tested in `tests/core`.
- `perspective_projector/blender/calibration.py`:
  - `reapply()` manages the error state and stores the stability result;
  - `_pick_two()` uses a new separation rule.
- `perspective_projector/blender/props.py`: new stored fields for the solve error flag and the line warning.
- `perspective_projector/blender/ui.py`: the warning row in the Camera panel and the error icon logic.
- `perspective_projector/blender/editor.py`: dashed drawing for the flagged lines.
- Tests:
  - `tests/core` (stability, seeding);
  - `tests/blender/test_ui_editor.py` (status clearing, warning);
  - the real-photo and e2e regressions must stay green because seeded lines change.
- No new dependencies, no file-format break. Old .blend files load with the new fields at their defaults.
