# Listing text for Superhive (superhivemarket.com)

Paste the sections below into the matching fields of the product form. Images (all 1920x960, 2:1) are in
`C:\Projects\UV_Projector\listing\superhive\`: `featured.jpg` is the featured image, `01`..`06` are the
gallery. Superhive wants the documentation written on the page itself, so the Documentation section below
is complete without the GitHub README.

## Title

Perspective Projector

## Short description

Match a camera to a single photo and project the photo onto geometry: Calibrate, Blockout, Project, Remap.

## Category and tags

Category: Addons. Tags: camera matching, camera projection, photo projection, projection mapping,
vanishing points, perspective, matte painting, blockout, UV, bake.

## Demo video

https://youtube.com/shorts/xXOt831LoDw

## Gallery captions (in upload order)

1. `01_calibrate.png`: Calibrate finds the vanishing points and builds the projection camera.
2. `02_line_editor.png`: Line editor: drag the handles onto real edges when a photo is hard to read.
3. `03_blockout_wall.png`: Blockout: build floors, walls and boxes by clicking on the photo.
4. `04_project.png`: Project puts the photo onto your geometry.
5. `05_remap.png`: Remap bakes the projection into regular UVs and a texture.
6. `06_remap_orbit.png`: After Remap the object holds up from a new angle.

## Description

Turn a single photo into a camera-matched 3D set without leaving Blender. No fSpy, no external tools and
no Python packages to install.

**1. Calibrate**

- Load a photo and press Calibrate.
- The add-on finds the vanishing points and works out the focal length and camera rotation.
- It creates a projection camera with the photo as its background and sets the render resolution to the photo size.
- If the photo is hard to read, the line editor opens with the best guess already placed. This happens with one-point views, organic scenes and cropped photos. Drag the handles onto real edges and the camera updates live.

**2. Blockout (optional)**

- Build the geometry to project onto by clicking on the photo: floor, walls, boxes (also boxes on a table or sticking out of a wall), boxes against a wall from their near edge, and ceilings.
- No floor in the photo? Pick a building corner and an assumed distance, and build the facades on a vertical reference plane.
- An alignment overlay draws the edges over the photo, so a misplaced object shows at once.

**3. Project**

- With nothing selected, Project creates a card that exactly fills the camera's frame. With meshes selected (your blockout or your own model), it projects onto them instead.
- It adds a simple subdivision, a UV Project modifier with the photo's aspect, and an unlit material that is transparent outside the frame.
- A second, movable render camera is created. Move it to get parallax while the photo stays where it belongs.

**4. Remap**

- Remap bakes the projection into a regular UV map and texture, then removes the UV Project modifier.
- The object no longer depends on the projection camera: move it, bend it or paint on it.
- Surfaces the projection camera never saw (back faces, faces hidden behind other objects) get a flat Hidden colour instead of stretched photo. Plug your own colour or texture into the Hidden node.
- Textures are saved next to your .blend file, or packed into it if the file has never been saved.

**Also included**

- Swap X/Y, camera height, pick the world origin on the photo, scale from a known distance.
- Focal length from a known size (two ground segments), from EXIF (35 mm equivalent) or entered by hand.
- Lens shift: renders with parallel verticals stay level, and an optional third line pair solves the shift of cropped or shifted photos.
- Each step is a single undo step, and the calibration is saved with the .blend file.
- Every tool can be called from Python with photo coordinates.
- Works offline: OpenCV is bundled, so nothing has to be installed.

**Requirements**

- Blender 4.2 LTS or newer.
- Windows x64, macOS (Apple Silicon or Intel) or Linux x64. Download the zip for your platform.

**Limitations**

- Lens distortion is not corrected. With converging verticals and only two line pairs, the optical centre is assumed at the centre of the image.
- Areas the projection camera could not see show a flat colour after Remap, not real content. Paint them or plug in a texture.
- Before Remap, the live projection still puts the photo on faces the projection camera cannot see.

## Documentation

### Installation

1. Download the zip for your platform: `windows_x64`, `macos_arm64` (Apple Silicon), `macos_x64` (Intel) or `linux_x64`. Do not unpack it.
2. In Blender open **Edit → Preferences → Get Extensions**, open the drop-down in the top right corner and choose **Install from Disk…**, then pick the zip. You can also drag the zip into the Blender window.
3. Open the 3D Viewport sidebar (press **N**) and go to the **Projector** tab.

Installing works offline. To update, install the newer zip the same way. To remove the add-on, open
**Preferences → Add-ons**, find Perspective Projector and choose **Uninstall**.

### Quick start

1. **Load Photo** and pick a photo with visible straight edges.
2. Press **Calibrate**. If the line editor opens, drag the handles onto real edges of the scene and press **Finish Editing**.
3. Optional: build a blockout with **Floor**, **Wall** and **Box**.
4. Select the blockout objects (or nothing, for a flat card) and press **Project**.
5. Select the projected objects and press **Remap**.
6. Move or animate `Render_Cam_B` and render.

### 1. Calibrate

- **Load Photo** accepts JPEG, PNG, TIFF, EXR and WebP.
- **Calibrate** detects straight edges and three orthogonal vanishing points. It then sets the projection camera `Proj_Cam_A` (focal length, rotation, position), puts the photo in its background and sets the render resolution to the photo size.
- If detection is confident, you are done. If not (organic scenes, few straight edges), the line editor opens with the best guess already placed.
- **Edit Lines**: drag the eight round handles over the photo. There are two pairs of lines, and each pair runs along one scene axis (red X, green Y, blue Z). The camera updates live while you drag. An invalid pair turns orange, and the camera keeps its last valid state.
- **Pair 1 / Pair 2**: which axis each pair follows.
- **Third pair**: adds four more handles for the remaining axis. When all three pairs converge, the lens shift is solved from them instead of being assumed at the centre.
- **Swap X/Y**: turns the scene 90° about Z without changing what the camera sees.
- **Focal length**: *Auto* takes it from the vanishing points. When the lines do not fix it (one-point perspective), it uses the known size if set, then EXIF. *Manual* always uses the 35 mm-equivalent value you enter.
- **Lens shift**: when the vertical lines are parallel in the photo, the camera stays level and the horizon's offset from the centre becomes vertical lens shift instead of a tilt. The panel shows the shift and where it came from.

Which layout is which:

| What you see in the photo | What to set |
|---|---|
| Two horizontal directions converge, verticals converge | Nothing extra |
| Two horizontal directions converge, verticals parallel | A Z pair with parallel lines: lens shift is applied |
| Only one horizontal direction converges (corridor, street) | **Use known size**, or EXIF / Manual focal |
| All three directions converge, photo was shifted or cropped | **Third pair** |

**Position and Scale** (optional):

- **Camera height**: 1.6 m by default. Changing it scales the scene, and the view stays the same.
- **Pick Origin**: click a ground point on the photo to make it the world origin.
- **Use known size**: pick **A Start / A End** on the ground along one horizontal axis and **B Start / B End** along the other, and type their real lengths (for example the length and the depth of a bench). In a one-point photo this solves the focal length; in every case it sets the scale. It replaces the camera height and the reference distance while it is on.
- **Use reference distance**: pick two points along an axis and type their real distance. X/Y points lie on the ground; for Z, the start is on the ground and the end is straight above it.

### 2. Blockout (optional)

Build simple geometry that lines up with the photo by clicking on it in the projection camera's view.
The tools switch the view to that camera. Objects go into a `Blockout` collection as `Floor.001`,
`Wall.001`, `Box.001`, `Ceiling.001`, ready for Project and Remap.

- **Floor**: click the corners of a floor area. Enter or a click on the first corner finishes.
- **Wall**: click two points where the wall meets the floor (or another blockout surface), then a point on its top edge. The base snaps to X or Y when it is within 5° of it.
- **Box**: click two opposite corners of a footprint, then its top edge. The box stands on whatever you clicked: the floor, the top of another box, or a wall. On a wall the third click sets how far the box sticks out (balconies, pylons).
- **Box from Edge**: for furniture against a wall, whose far footprint corner is hidden. Click the near bottom corner, the top of that vertical edge, then the opposite top corner.
- **Ceiling**: click where the ceiling meets a wall of the blockout. The ceiling spans the whole blockout, so build the floor or two walls first.
- Clicks land on blockout objects first, then on the floor. Esc or right click cancels a tool. Each tool is one undo step.
- **Alignment overlay**: draws the edges of blockout and projected objects over the photo.
- **No floor in the photo** (looking up at a building): press **Pick Reference Corner** and click a vertical corner edge of the building, set the **Assumed distance** to that corner, and choose the reference plane **Along X** or **Along Y**. Clicks that hit neither a blockout object nor the floor land on that vertical plane, so walls and boxes can be built on the facades. The scale is a guess: doubling the distance doubles everything without changing the view. Switch the plane before clicking the other facade.

A good order is floor, walls, boxes, ceiling.

### 3. Project

- With nothing selected, **Project** creates `Proj_Plane`, a card with the photo's aspect ratio that exactly fills the camera's frame. **Plane distance** moves it along the view and keeps it fitted.
- With meshes selected, the projection goes onto them instead. Non-mesh objects are skipped.
- Each projected object gets a **Simple** subdivision (up to level 6, editable on the modifier), a **UV Project** modifier from the projection camera, and an emission material that shows the photo unlit and is transparent outside the frame.
- `Render_Cam_B` is created once as a copy of the projection camera and becomes the scene camera. Move or animate it for parallax. `Proj_Cam_A` stays where it is as the projector.
- Project switches the scene's view transform to **Standard** so the photo keeps its original colours.

### 4. Remap

- Select projected objects and press **Remap**. Each one is baked with Cycles into a texture on a regular UV map. An existing UV map is reused; otherwise a Smart UV unwrap named `RemapUV` is created.
- The material switches to the baked texture, the UV Project modifier is removed, and the subdivision stays.
- **Remap resolution**: 0 means automatic, a power of two between 1024 and 8192 chosen from how many photo pixels the object covers. Set a number to override it.
- **Visibility mask**: faces turned away from the projection camera and faces hidden behind other objects do not get the photo. They show the material's **Hidden** colour, a flat colour taken from the visible part. Replace the `Hidden` node with any colour or texture.
- **Grazing threshold**: 0 means off. Raise it (in degrees) to also treat surfaces seen almost edge-on as hidden, which removes stretched photo on long floors and walls.
- Textures are saved to `textures/<object>_remap.png` and the masks to `textures/<object>_vis.png` next to the .blend file. If the file has never been saved, they are packed into it.
- The render engine, bake settings and lights are restored afterwards.

### Scripting

Every blockout tool takes its clicks as photo coordinates (`u` right, `v` down, 0 to 1):

```python
import bpy

def clicks(*uvs):
    return [{"name": str(i), "uv": uv} for i, uv in enumerate(uvs)]

ops = bpy.ops.perspective_projector
ops.blockout_floor(points=clicks((0.2, 0.9), (0.8, 0.9), (0.7, 0.6), (0.3, 0.6)))
ops.blockout_box(points=clicks((0.40, 0.80), (0.55, 0.75), (0.55, 0.65)))
```

### Known limitations

- Lens distortion is not corrected. Strong wide-angle distortion bends straight lines and lowers accuracy.
- The optical centre is at the image centre unless the photo says otherwise. A cropped photo with converging verticals and only two pairs calibrates as if uncropped; add the third pair.
- Before Remap, the photo still lands on faces the projection camera cannot see.
- Hidden areas are not filled with real content. After Remap they show the flat Hidden colour.
- UV Project works per vertex. On large surfaces that run close to the camera (a long floor), faces nearest the camera can bend slightly. Split such surfaces into smaller pieces before projecting.

## FAQ

**Which Blender versions are supported?**
Blender 4.2 LTS and newer, including 5.x.

**Which file do I download?**
The zip that matches your system: `windows_x64`, `macos_arm64` for Apple Silicon, `macos_x64` for Intel Macs, `linux_x64`.

**Do I need fSpy, OpenCV or an internet connection?**
No. Calibration is built in and OpenCV comes inside the zip. Nothing is downloaded.

**Calibrate opened the line editor instead of finishing. Is something wrong?**
No. The photo had too few clear straight edges for a confident automatic result. Drag the handles onto real edges of the scene: two lines per axis, as far apart as possible.

**My photo is a corridor or a street with one vanishing point. Can it be calibrated?**
Yes. One vanishing point does not fix the focal length, so give it another way: turn on Use known size, rely on EXIF, or set Focal length to Manual.

**The projection looks stretched on a long floor or wall.**
Raise Grazing threshold before Remap so that surfaces seen almost edge-on get the Hidden colour, and split very long surfaces into smaller pieces before Project.

**What do I get behind objects, where the photo has no information?**
A flat Hidden colour. The add-on does not invent the missing content. Paint it or plug a texture into the Hidden node.

**Can I move the object after projecting?**
After Remap, yes: the texture is baked to regular UVs. Before Remap the projection is live and follows the projection camera.

**Where are the baked textures?**
In a `textures` folder next to your .blend file. If the file was never saved, they are packed into it.

**Does it work with EEVEE and Cycles?**
Yes, both render the result. Remap uses Cycles for baking and restores your render engine afterwards.

**Is the photo's lens distortion corrected?**
No. Undistort the photo first if it was shot with a strong wide-angle lens.

## License

GPL (GPL-3.0-or-later).
