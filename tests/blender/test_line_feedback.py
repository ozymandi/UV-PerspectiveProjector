"""Status line follows the current solve; warning for unstable vanishing lines (background)."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import _helpers as H  # noqa: E402
import bpy  # noqa: E402

H.reset_scene()
path, synth = H.make_photo(yaw_deg=-35, pitch_deg=-14, focal_px=3000)
props = H.props()
H.load(path)
res = bpy.ops.perspective_projector.calibrate(open_editor=False)
H.check(res == {"FINISHED"}, f"calibrate {res}")

# ---- Calibrate message survives later successful solves
H.check(props.status.startswith("Calibrated automatically"), props.status)
H.check(not props.solve_failed, "solve_failed set after a good calibration")
props.camera_height = 3.0
H.check(props.status.startswith("Calibrated automatically"), f"message lost: {props.status!r}")

# ---- a line error clears once the lines solve again
good = list(props.lines)
vals = list(good)
vals[12], vals[13] = vals[8], vals[9] + 0.1  # pair 2 line B = line A shifted down -> parallel
vals[14], vals[15] = vals[10], vals[11] + 0.1
props.lines = vals
H.check(props.solve_failed and props.invalid_pair == 1, f"no error for parallel pair: {props.status!r}")
props.lines = good
H.check(props.status == "" and not props.solve_failed, f"stale error: {props.status!r}")
H.check(props.invalid_pair == -1, "pair flag not cleared")

# ---- a position error (no pair) is an error too, and clears as well
props.origin = (0.5, 0.02)  # top of the frame: above the horizon for a camera pitched down
props.origin_set = True
H.check(props.solve_failed and "horizon" in props.status, f"origin error missing: {props.status!r}")
H.check(props.invalid_pair == -1, "origin error flagged a line pair")
props.origin = (0.5, 0.9)
H.check(props.status == "" and not props.solve_failed, f"stale origin error: {props.status!r}")
props.origin_set = False

# ---- instability warning
import numpy as np  # noqa: E402

from bl_ext.user_default.perspective_projector.blender import editor, ui  # noqa: E402

H.check(props.weak_pair == -1 and props.line_warning == "", f"good lines warned: {props.line_warning!r}")
w, h = props.image.size
vals = list(good)
p, q = np.array([vals[0] * w, vals[1] * h]), np.array([vals[2] * w, vals[3] * h])
mid, d = (p + q) / 2, (q - p) / np.linalg.norm(q - p)
p2, q2 = mid - d * 17, mid + d * 17  # 34 px along the same edge
vals[0:4] = [p2[0] / w, p2[1] / h, q2[0] / w, q2[1] / h]
props.lines = vals
H.check(not props.solve_failed, f"short line failed to solve: {props.status!r}")
H.check(props.weak_pair == 0 and "too short" in props.line_warning, f"no short warning: {props.weak_pair} {props.line_warning!r}")
props.lines = good
H.check(props.weak_pair == -1 and props.line_warning == "", "warning not cleared after restoring the lines")

# the warning goes away while the lines fail to solve (the error takes over)
props.lines = vals
bad = list(vals)
bad[12], bad[13] = bad[8], bad[9] + 0.1
bad[14], bad[15] = bad[10], bad[11] + 0.1
props.lines = bad
H.check(props.solve_failed and props.weak_pair == -1, "warning kept next to an error")
props.lines = good

# dashes: a 100 px segment -> 8 dashes of <= 8 px
dashes = editor.dashed([((0, 0), (100, 0))])
H.check(len(dashes) == 16, f"{len(dashes)} dash points")
H.check(all(abs(b[0] - a[0]) <= 8.0 + 1e-9 for a, b in zip(dashes[::2], dashes[1::2])), "dash too long")


# the Camera panel draws the warning without errors (stub layout records labels)
class _Stub:
    def __init__(self, log):
        self.log, self.enabled = log, True

    def __getattr__(self, name):
        def call(*args, **kwargs):
            if name == "label":
                self.log.append((kwargs.get("text"), kwargs.get("icon")))
            return _Stub(self.log)
        return call


props.lines = vals
log = []
panel = type("P", (), {"layout": _Stub(log)})()
ui.PP_PT_camera.draw(panel, bpy.context)
H.check(("Pair 1 is unstable", "ERROR") in log, f"panel labels: {log}")
props.lines = good

# ---- third pair: good lines are quiet, a short line in it is named "Pair 3"


def toward(cam, axis, start, length):
    """Normalised (u, v, u, v) of a segment from ``start`` (px) towards the axis' vanishing point."""
    vp, start = cam.vp(axis), np.array(start, dtype=float)
    d = vp[:2] / vp[2] - start if abs(vp[2]) > 1e-12 else np.array(vp[:2], dtype=float)
    end = start + d / np.linalg.norm(d) * length
    return [start[0] / w, start[1] / h, end[0] / w, end[1] / h]


def set_three(cam, third):
    props.lock_updates = True
    props.pair0_axis, props.pair1_axis = "X", "Y"
    props.lines = [*toward(cam, 0, (0.05 * w, 0.85 * h), 0.5 * w), *toward(cam, 0, (0.05 * w, 0.35 * h), 0.5 * w),
                   *toward(cam, 1, (0.95 * w, 0.85 * h), 0.5 * w), *toward(cam, 1, (0.95 * w, 0.35 * h), 0.5 * w)]
    props.lines3 = third
    props.pair2_enabled = True
    props.lock_updates = False
    H.check(calibration.reapply(bpy.context.scene), f"three pairs failed: {props.status!r}")


from bl_ext.user_default.perspective_projector.blender import calibration  # noqa: E402

left = toward(synth, 2, (0.1 * w, 0.2 * h), 0.6 * h)
set_three(synth, [*left, *toward(synth, 2, (0.9 * w, 0.2 * h), 0.6 * h)])
H.check(props.shift_source == "three vanishing points", f"shift source {props.shift_source!r}")
H.check(props.weak_pair == -1, f"good third pair warned: {props.weak_pair} {props.line_warning!r}")
set_three(synth, [*left, *toward(synth, 2, (0.9 * w, 0.2 * h), 20.0)])
H.check(props.weak_pair == 2 and "too short" in props.line_warning,
        f"third pair not flagged: {props.weak_pair} {props.line_warning!r}")
log = []
panel = type("P", (), {"layout": _Stub(log)})()
ui.PP_PT_camera.draw(panel, bpy.context)
H.check(("Pair 3 is unstable", "ERROR") in log, f"panel labels: {log}")
props.pair2_enabled = False
H.check(props.weak_pair == -1, "warning of the third pair kept after switching it off")

# ---- seeding: the two longest inliers lie on one straight line (a horizon) -> not paired

segs = np.array([
    [0, 410, 800, 408],  # longest: left half of the horizon
    [1480, 407, 2200, 405],  # second longest: right half of the same horizon
    [850, 1800, 540, 1880],  # a shorter edge well below it
    [3000, 1500, 3200, 1450],
], dtype=float)
first, second = calibration._pick_two(segs, range(len(segs)), float(np.hypot(3465, 2131)))
H.check(first == 0 and second != 1, f"collinear seed picked: {first}, {second}")
H.check(second == 2, f"expected the long separated edge, got {second}")
# all candidates on the first line: falls back instead of failing
first, second = calibration._pick_two(segs[:2], range(2), float(np.hypot(3465, 2131)))
H.check((first, second) == (0, 1), "fallback did not return a pair")

print("line feedback ok")
