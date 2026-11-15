# Real test photos

Ten stock photos (Pixabay Content License, free use, no attribution required) fetched with the
`adobe-operator` media tools (`md_do stock.fetch`) into `media/`. `sources.json` records each file's
Pixabay id, page, author, licence and the licence verdict. Pixabay's API serves 1280 px versions without EXIF.
The photos and the overlays drawn on them are not committed: Pixabay's licence does not allow redistributing the files. Fetch them again by their ids in `sources.json`.

| Photo | Scene | Result | Confidence | Focal (35 mm eq.) |
|---|---|---|---|---|
| warehouse.jpg | aisle between racks | automatic | 0.75 | 23.5 mm |
| towers_three_point.jpg | glass towers from below, three-point | automatic | 0.75 | 28.9 mm |
| church_nave.jpg | nave, one-point | editor: focal not observable | 0.45 | none |
| corridor_one_point.jpg | dark corridor, one-point | editor: focal not observable | 0.37 | none |
| kitchen.jpg | long kitchen, cropped | borderline (0.34–0.75 across runs) | 0.36 | 20.8 mm |
| street_one_point.jpg | cobbled street, one-point | editor | 0.12 | none |
| cafe.jpg | brick wall, frontal | editor | 0.11 | none |
| office.jpg | conference room, frontal | editor | 0.10 | none |
| forest_organic.jpg | foggy forest, only vertical trunks | editor | 0.09 | none |
| street_corner.jpg | corner building, wide lens | editor | 0.08 | none |

Confidence threshold: **0.5** (`CONFIDENCE_THRESHOLD` in `perspective_projector/blender/calibration.py`).

- **Automatic:** photos with two or three clear directions and an observable focal length.
- **Editor, with the auto lines already placed:**
  - one-point views, whose focal length cannot be recovered without EXIF;
  - frontal shots;
  - the organic scene.
- **Not asserted:** the kitchen. It is a cropped photo whose pairwise focal estimates disagree, so it lands on either side of the threshold between runs.
- `tests/core/test_real_photos.py` locks this split. The test uses the same grey conversion as the add-on in Blender.

Detection takes 1.3–3.2 s per photo: three search runs, keeping the one that explains the most edges.

## Focal accuracy against EXIF

There is no EXIF in the Pixabay files, so focal accuracy was checked separately. Five CC0 originals from
Wikimedia Commons with an EXIF focal were downscaled to 1600 px and kept outside the repository:

| Photo | EXIF (35 mm eq.) | Detected | Error | Confidence |
|---|---|---|---|---|
| IBM building corner | 26 mm | 26.6 mm | +2% | 0.76 automatic |
| Corner building, Dresden | 33 mm | 34.5 mm | +4% | 0.61 automatic |
| Kitchen, Fujifilm X100T (23 mm on APS-C) | 35 mm | 39.8 mm | +14% | 0.84 automatic |
| Kitchen café, phone ultra-wide | 12 mm | 25.2 mm | +110% | 0.38 editor |
| Street facade, frontal | 75 mm | none | none | 0.24 editor |

Where the detector is confident, the focal is within 2–14%. The ultra-wide phone photo is far off, but it falls below the threshold and goes to the editor. The X100T photo also showed that EXIF FocalLength + FocalPlaneXResolution can be wrong: it gave 13.9 mm. The add-on therefore reads only FocalLengthIn35mmFilm.

## Line stability warning

`solve.line_stability` nudges each line endpoint by 0.05% of the image diagonal (about 2 px), across its line. For each pair it reports the largest turn of camera A and the largest change of a focal length computed from vanishing points.

Numbers for the auto-placed lines after Calibrate (Blender 5.2, 2026-11-15):

| Photo | Confidence | Axes | Rotation per pair | Focal change | Warning at 3° / 30% |
|---|---|---|---|---|---|
| warehouse.jpg | 0.75 | Y Z | 2.34°, 0.99° | 26%, 9% | none |
| towers_three_point.jpg | 0.73 | X Z | 0.38°, 0.09° | 0.6%, 0.2% | none |
| kitchen.jpg | 0.36 | X Y | 0.42°, 0.40° | 6%, 7% | none |
| forest_organic.jpg | 0.09 | X Z | 7.33°, 2.72° | 23%, 10% | pair 1 |
| office.jpg | 0.10 | X Y | 0.07°, nudge unsolvable | 0%, 27% | pair 2 |

The other five photos open the editor with seed lines that do not solve yet. They show the error, not the warning.

Reference cases outside the repository:

| Case | Rotation | Focal | Warning |
|---|---|---|---|
| Aerial city photo (Unsplash, 3465x2131): lines a user left, a 34 px X line and Z verticals ~540 px apart | 8.6°, 4.6° | 49%, 18% | pair 1 |
| Same photo, old seed with both X lines on the horizon | 73° | | pair 1 |
| Same photo, new seed | 0.91°, 1.24° | | none |
| Synthetic 4000x3000 photo, confident seed | 1.47°, 0.69° | | none |

**Thresholds: 3° and 30%** (`STABILITY_MAX_*` in `perspective_projector/core/solve.py`). The planned 1° / 10% would have warned on warehouse, the confident reference photo. The confident photos stay below 3°, while the lines that produced the wrong aerial camera are above 4°. A line counts as too short below 5% of the diagonal.

The new seed rule (second line chosen by its distance across the first one) gives the same result as the old rule on all ten photos: same pass or fail, same lens. Only the aerial photo changes, from an unsolvable collinear X pair to a camera whose horizon is within ~20 px of the sea line.

## Re-run

```
python tests/data/evaluate.py      # prints the table, writes overlays/<photo>.jpg and overlays/sheet.jpg
```

The overlays show inlier segments per axis (X red, Y green, Z blue) and guide lines towards each
vanishing point.
