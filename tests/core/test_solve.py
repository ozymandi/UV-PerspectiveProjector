import numpy as np
import pytest

from perspective_projector.core import solve
from synth import SynthCamera, angle_deg

CAMERAS = [
    dict(),
    dict(yaw_deg=-20, pitch_deg=-25, roll_deg=3, focal_px=2200),
    dict(yaw_deg=-60, pitch_deg=5, roll_deg=-2, focal_px=4500, width=3000, height=4000),
    dict(yaw_deg=-45, pitch_deg=-40, focal_px=1800, width=1920, height=1080),
]


@pytest.mark.parametrize("params", CAMERAS)
def test_two_vps_recover_focal_and_rotation(params):
    cam = SynthCamera(**params)
    sol = solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "Y"), cam.width, cam.height)
    assert sol.focal_px == pytest.approx(cam.f, rel=0.005)
    assert angle_deg(sol.rotation, cam.M) < 0.2
    assert sol.focal_source == "vanishing points"


@pytest.mark.parametrize("axes", [("X", "Z"), ("Y", "Z"), ("Z", "X"), ("Y", "X")])
def test_other_axis_pairs(axes):
    cam = SynthCamera(yaw_deg=-30, pitch_deg=-20, focal_px=2500)
    idx = {"X": 0, "Y": 1, "Z": 2}
    sol = solve.solve_from_vps(cam.vp(idx[axes[0]]), cam.vp(idx[axes[1]]), axes, cam.width, cam.height)
    assert sol.focal_px == pytest.approx(cam.f, rel=0.005)
    # Z is up and the frame is right-handed whatever the pair
    assert sol.rotation[1, 2] > 0
    assert np.linalg.det(sol.rotation) == pytest.approx(1.0)
    # every axis is parallel to the true one
    for i in range(3):
        assert abs(np.dot(sol.rotation[:, i], cam.M[:, i])) == pytest.approx(1.0, abs=1e-5)


def test_z_is_up_when_looking_down():
    cam = SynthCamera(pitch_deg=-50, focal_px=2000)
    sol = solve.solve_from_vps(cam.vp(0), cam.vp(2), ("X", "Z"), cam.width, cam.height)
    assert sol.camera_rotation[2, 1] > 0  # camera's up vector has positive world Z


def test_swap_xy_keeps_view():
    cam = SynthCamera()
    sol = solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "Y"), cam.width, cam.height)
    m2 = solve.swap_xy(sol.rotation)
    assert np.allclose(m2[:, 0], sol.rotation[:, 1])
    assert np.allclose(m2[:, 1], -sol.rotation[:, 0])
    assert np.allclose(m2[:, 2], sol.rotation[:, 2])
    assert np.linalg.det(m2) == pytest.approx(1.0)
    # same camera view direction relative to the ground plane: pitch unchanged
    assert m2[2, 2] == pytest.approx(sol.rotation[2, 2])


def test_lens_mm_uses_longer_side():
    cam = SynthCamera(width=4000, height=3000, focal_px=4000)
    sol = solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "Y"), cam.width, cam.height)
    assert sol.lens_mm() == pytest.approx(36.0, rel=0.005)


def _lines(cam, axis_dir, starts):
    return [cam.segment(p, axis_dir, 2.0) for p in starts]


def test_solve_from_lines():
    cam = SynthCamera(yaw_deg=-40, pitch_deg=-10, focal_px=2800)
    x_lines = _lines(cam, (1, 0, 0), [(-1, 4, 0), (-1, 5, 2.5)])
    y_lines = _lines(cam, (0, 1, 0), [(2, 3, 0), (3, 3, 2.0)])
    sol = solve.solve_from_lines([x_lines, y_lines], ("X", "Y"), cam.width, cam.height)
    assert sol.focal_px == pytest.approx(cam.f, rel=0.005)
    assert angle_deg(sol.rotation, cam.M) < 0.2


# ---------------------------------------------------------------- single VP / given focal


def test_one_point_perspective_needs_focal():
    # camera looking straight along +Y, level: X lines are parallel in the image
    cam = SynthCamera(yaw_deg=0, pitch_deg=0, focal_px=3000)
    x_lines = _lines(cam, (1, 0, 0), [(-1, 6, 0), (-1, 6, 2.0)])
    y_lines = _lines(cam, (0, 1, 0), [(1, 3, 0), (-1, 3, 2.0)])
    with pytest.raises(solve.CalibrationError) as err:
        solve.solve_from_lines([x_lines, y_lines], ("X", "Y"), cam.width, cam.height)
    assert err.value.pair == 0
    sol = solve.solve_from_lines([x_lines, y_lines], ("X", "Y"), cam.width, cam.height, focal_px=3000)
    assert sol.focal_source == "given"
    assert angle_deg(sol.rotation, cam.M) < 0.2


def test_two_point_perspective_vertical_at_infinity():
    # level camera: vertical lines parallel, both horizontal VPs finite -> focal still solvable
    cam = SynthCamera(yaw_deg=-40, pitch_deg=0, focal_px=2600)
    sol = solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "Y"), cam.width, cam.height)
    assert sol.focal_px == pytest.approx(cam.f, rel=0.005)
    assert angle_deg(sol.rotation, cam.M) < 0.2


def test_given_focal_with_finite_vps():
    cam = SynthCamera(focal_px=3100)
    sol = solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "Y"), cam.width, cam.height, focal_px=3100)
    assert angle_deg(sol.rotation, cam.M) < 0.2


def test_focal_from_35mm():
    # 36x24 frame, 50 mm -> 50 * 6000 / 36 px along a 6000x4000 image
    f = solve.focal_from_35mm(50, 6000, 4000)
    assert f == pytest.approx(50 * 6000 / 36, rel=0.002)


# ---------------------------------------------------------------- degenerate input


def test_parallel_pair_without_focal_is_flagged():
    lines_parallel = [((0, 0), (100, 0)), ((0, 50), (100, 50))]
    lines_ok = [((0, 0), (100, 10)), ((0, 100), (100, 80))]
    with pytest.raises(solve.CalibrationError) as err:
        solve.solve_from_lines([lines_ok, lines_parallel], ("X", "Y"), 1000, 800)
    assert err.value.pair == 1


def test_zero_length_line_is_flagged():
    with pytest.raises(solve.CalibrationError) as err:
        solve.solve_from_lines([[((5, 5), (5, 5)), ((0, 0), (10, 3))], [((0, 0), (1, 9)), ((5, 0), (4, 9))]],
                               ("X", "Y"), 1000, 800)
    assert err.value.pair == 0


def test_vps_on_same_side_are_flagged():
    # both VPs to the right of the centre on the horizon: not orthogonal for any focal
    with pytest.raises(solve.CalibrationError):
        solve.solve_from_vps((3000, 500, 1), (5000, 500, 1), ("X", "Y"), 2000, 1000)


def test_same_axis_twice_is_rejected():
    cam = SynthCamera()
    with pytest.raises(solve.CalibrationError):
        solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "X"), cam.width, cam.height)


# ---------------------------------------------------------------- position and scale


def _solution(cam):
    return solve.solve_from_vps(cam.vp(0), cam.vp(1), ("X", "Y"), cam.width, cam.height)


def test_default_origin_projects_to_its_pixel():
    cam = SynthCamera(pitch_deg=-20)
    sol = _solution(cam)
    loc = solve.camera_location(sol, 1.6)
    assert loc[2] == pytest.approx(1.6)
    px = solve.project_point(sol, loc, (0, 0, 0))
    assert np.allclose(px, (cam.width / 2, cam.height / 2), atol=1e-6)


def test_default_origin_when_camera_looks_up():
    cam = SynthCamera(pitch_deg=10, focal_px=2000)
    sol = _solution(cam)
    loc = solve.camera_location(sol, 1.6)
    px = solve.project_point(sol, loc, (0, 0, 0))
    assert px[1] == pytest.approx(cam.height * 0.95)


def test_picked_origin():
    cam = SynthCamera()
    sol = _solution(cam)
    corner = cam.project((2.0, 3.0, 0.0))
    loc = solve.camera_location(sol, 1.6, origin_px=corner)
    assert np.allclose(solve.project_point(sol, loc, (0, 0, 0)), corner, atol=1e-6)


def test_origin_above_horizon_is_rejected():
    cam = SynthCamera(pitch_deg=0)
    sol = _solution(cam)
    with pytest.raises(solve.CalibrationError):
        solve.camera_location(sol, 1.6, origin_px=(cam.width / 2, 10))


def test_height_change_only_scales_position():
    cam = SynthCamera()
    sol = _solution(cam)
    corner = cam.project((2.0, 3.0, 0.0))
    a = solve.camera_location(sol, 1.6, corner)
    b = solve.camera_location(sol, 10.0, corner)
    assert np.allclose(b, a * (10.0 / 1.6))
    # the world origin projects to the same pixel at both heights
    assert np.allclose(solve.project_point(sol, a, (0, 0, 0)), solve.project_point(sol, b, (0, 0, 0)))


@pytest.mark.parametrize("axis,p0,p1,dist", [
    ("X", (0.5, 4.0, 0.0), (3.5, 4.0, 0.0), 3.0),
    ("Y", (1.0, 2.0, 0.0), (1.0, 6.5, 0.0), 4.5),
    ("Z", (1.0, 3.0, 0.0), (1.0, 3.0, 2.5), 2.5),
])
def test_reference_distance_recovers_height(axis, p0, p1, dist):
    cam = SynthCamera(location=(0.0, -8.0, 1.75))
    sol = _solution(cam)
    origin_px = cam.project((0.0, 0.0, 0.0))
    h = solve.height_from_reference(sol, cam.project(p0), cam.project(p1), axis, dist, origin_px)
    assert h == pytest.approx(1.75, rel=1e-4)
    loc = solve.camera_location(sol, h, origin_px)
    assert np.allclose(loc, cam.location, atol=1e-3)


def test_level_solution_is_a_level_camera_looking_along_y():
    sol = solve.level_solution(3000, 4000, 2000)
    assert sol.focal_px == 2000
    assert sol.focal_source == "placeholder"
    assert np.linalg.det(sol.rotation) == pytest.approx(1.0)
    # camera space: x right, y up, looking down -Z
    assert np.allclose(sol.rotation[:, 0], [1, 0, 0])   # world X -> image right
    assert np.allclose(sol.rotation[:, 1], [0, 0, -1])  # world Y -> straight ahead
    assert np.allclose(sol.rotation[:, 2], [0, 1, 0])   # world Z -> up
    with pytest.raises(solve.CalibrationError):
        solve.level_solution(3000, 4000, 0)


# ---------------------------------------------------------------- input stability


def _toward(cam, axis, start, length):
    """Image segment from ``start`` (px) towards ``cam``'s vanishing point of ``axis``."""
    vp = cam.vp(axis)
    start = np.asarray(start, dtype=float)
    d = vp[:2] / vp[2] - start if abs(vp[2]) > 1e-12 else vp[:2]
    if abs(vp[2]) > 1e-12 and vp[2] < 0:
        d = -d
    d = d / np.linalg.norm(d)
    return (tuple(start), tuple(start + d * length))


# a Chicago-like aerial frame: 3465 x 2131, pitched down
AERIAL = dict(width=3465, height=2131, focal_px=5000, yaw_deg=-30, pitch_deg=-12)


def _good_pairs(cam):
    """Long lines spread across the frame: X along the bottom and middle, Z left and right."""
    w, h = cam.width, cam.height
    x_pair = [_toward(cam, 0, (0.05 * w, 0.85 * h), 0.5 * w), _toward(cam, 0, (0.05 * w, 0.45 * h), 0.5 * w)]
    z_pair = [_toward(cam, 2, (0.1 * w, 0.2 * h), 0.6 * h), _toward(cam, 2, (0.9 * w, 0.2 * h), 0.6 * h)]
    return [x_pair, z_pair]


def test_stability_good_lines_are_stable():
    cam = SynthCamera(**AERIAL)
    pairs = _good_pairs(cam)
    st = solve.line_stability(pairs, ("X", "Z"), cam.width, cam.height)
    assert all(not s.unstable for s in st), st
    assert all(s.rotation_deg < 1.0 for s in st)
    assert solve.line_warning(pairs, st, cam.width, cam.height) is None


def test_stability_short_line_is_flagged():
    cam = SynthCamera(**AERIAL)
    pairs = _good_pairs(cam)
    w, h = cam.width, cam.height
    pairs[0][1] = _toward(cam, 0, (0.2 * w, 0.31 * h), 34.0)  # the 34 px line from the aerial photo
    st = solve.line_stability(pairs, ("X", "Z"), w, h)
    assert st[0].unstable, st
    assert solve.line_warning(pairs, st, w, h) == (0, "short")


def test_stability_close_near_parallel_verticals_are_flagged():
    cam = SynthCamera(**AERIAL)
    pairs = _good_pairs(cam)
    w, h = cam.width, cam.height
    # two neighbouring verticals ~400 px apart on the right, ~640 px long (like the aerial photo)
    pairs[1] = [_toward(cam, 2, (2600, 1330), 640), _toward(cam, 2, (3000, 540), 640)]
    st = solve.line_stability(pairs, ("X", "Z"), w, h)
    assert st[1].unstable, st
    assert solve.line_warning(pairs, st, w, h) == (1, "spread")


def test_stability_parallel_verticals_with_given_focal_are_stable():
    cam = SynthCamera(width=4000, height=3000, focal_px=3000, yaw_deg=-35, pitch_deg=0)
    w, h = cam.width, cam.height
    x_pair = [_toward(cam, 0, (0.05 * w, 0.85 * h), 0.5 * w), _toward(cam, 0, (0.05 * w, 0.3 * h), 0.5 * w)]
    z_pair = [((0.1 * w, 0.2 * h), (0.1 * w, 0.8 * h)), ((0.9 * w, 0.2 * h), (0.9 * w, 0.8 * h))]
    pairs = [x_pair, z_pair]
    st = solve.line_stability(pairs, ("X", "Z"), w, h, focal_px=cam.f)
    assert all(not s.unstable for s in st), st
    assert all(s.focal_change == 0.0 for s in st)
    # same lines with the focal only as an EXIF fallback: also stable
    st = solve.line_stability(pairs, ("X", "Z"), w, h, fallback_focal_px=cam.f)
    assert all(not s.unstable for s in st), st


def test_stability_raises_on_invalid_lines():
    cam = SynthCamera(**AERIAL)
    pairs = _good_pairs(cam)
    pairs[1] = [((100, 100), (100, 900)), ((300, 100), (300, 900))]  # parallel, no focal
    with pytest.raises(solve.CalibrationError):
        solve.line_stability(pairs, ("X", "Z"), cam.width, cam.height)


def test_stability_is_fast_enough_for_dragging():
    import os
    import time

    cam = SynthCamera(width=4000, height=3000, focal_px=3000, yaw_deg=-35, pitch_deg=-14)
    pairs = _good_pairs(cam)
    solve.line_stability(pairs, ("X", "Z"), cam.width, cam.height)  # warm up
    t0 = time.perf_counter()
    for _ in range(100):
        solve.line_stability(pairs, ("X", "Z"), cam.width, cam.height)
    mean_ms = (time.perf_counter() - t0) * 10.0
    print(f"line_stability mean {mean_ms:.2f} ms")
    assert mean_ms < 5.0 * float(os.environ.get("PP_TIME_FACTOR", "1"))


# ---- stability with the third pair and lens shift


def _wide_three_pairs(cam):
    """X from the left, Y from the right, Z near both sides: long lines far apart."""
    w, h = cam.width, cam.height
    return [[_toward(cam, 0, (0.05 * w, 0.85 * h), 0.5 * w), _toward(cam, 0, (0.05 * w, 0.35 * h), 0.5 * w)],
            [_toward(cam, 1, (0.95 * w, 0.85 * h), 0.5 * w), _toward(cam, 1, (0.95 * w, 0.35 * h), 0.5 * w)],
            [_toward(cam, 2, (0.1 * w, 0.2 * h), 0.6 * h), _toward(cam, 2, (0.9 * w, 0.2 * h), 0.6 * h)]]


THREE_VP = dict(width=4000, height=3000, focal_px=2400, yaw_deg=-40, pitch_deg=-25, pp=(2240.0, 1200.0))
LEVEL_SHIFTED = dict(width=4000, height=3000, focal_px=2800, yaw_deg=-35, pitch_deg=0, pp=(2000.0, 1050.0))


@pytest.mark.parametrize("camera", [THREE_VP, LEVEL_SHIFTED])
def test_stability_three_good_pairs_are_stable(camera):
    cam = SynthCamera(**camera)
    pairs = _wide_three_pairs(cam)
    st = solve.line_stability(pairs, ("X", "Y", "Z"), cam.width, cam.height)
    assert len(st) == 3
    assert all(s.rotation_deg < 1.0 and not s.unstable for s in st), st
    assert solve.line_warning(pairs, st, cam.width, cam.height) is None


def test_stability_bad_third_pair_is_flagged():
    cam = SynthCamera(**THREE_VP)
    w, h = cam.width, cam.height
    for lines, cause in (
        ([_toward(cam, 2, (0.1 * w, 0.2 * h), 0.6 * h), _toward(cam, 2, (0.9 * w, 0.2 * h), 40)], "short"),
        ([_toward(cam, 2, (0.5 * w, 0.2 * h), 300), _toward(cam, 2, (0.53 * w, 0.2 * h), 300)], "spread"),
    ):
        pairs = _wide_three_pairs(cam)
        pairs[2] = lines
        st = solve.line_stability(pairs, ("X", "Y", "Z"), w, h)
        assert not st[0].unstable and not st[1].unstable, st
        assert solve.line_warning(pairs, st, w, h) == (2, cause), st


def test_stability_parallel_verticals_with_lens_shift():
    cam = SynthCamera(**LEVEL_SHIFTED)
    w, h = cam.width, cam.height
    x_pair, _, z_pair = _wide_three_pairs(cam)
    for focal in ({"focal_px": cam.f}, {"fallback_focal_px": cam.f}):
        st = solve.line_stability([x_pair, z_pair], ("X", "Z"), w, h, **focal)
        assert all(not s.unstable for s in st), (focal, st)
        # short verticals side by side: a two-pixel nudge swaps the lens shift for a tilt
        close = [((0.5 * w, 0.3 * h), (0.5 * w, 0.5 * h)), ((0.55 * w, 0.3 * h), (0.55 * w, 0.5 * h))]
        st = solve.line_stability([x_pair, close], ("X", "Z"), w, h, **focal)
        assert solve.line_warning([x_pair, close], st, w, h) == (1, "spread"), (focal, st)
