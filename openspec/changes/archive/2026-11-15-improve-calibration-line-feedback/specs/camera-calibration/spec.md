# Spec Delta

## ADDED Requirements

### Requirement: Status reflects the current solve
The panel SHALL show a calibration error only while the current calibration inputs fail to solve. When they solve again, the error message and its error icon SHALL disappear. Messages from Load Photo and Calibrate SHALL stay until the next action replaces them.

#### Scenario: Error clears after a valid drag
- **GIVEN** the manual editor shows an error because the two vanishing points are on the same side of the image centre
- **WHEN** the user drags an endpoint so the lines solve again
- **THEN** camera A updates and the panel no longer shows that error or an error icon

#### Scenario: Position error clears
- **GIVEN** the panel shows that the picked origin is above the horizon
- **WHEN** the user picks an origin on the ground
- **THEN** the error disappears from the panel

#### Scenario: Calibrate message is kept
- **GIVEN** Calibrate finished with the message "Calibrated automatically"
- **WHEN** the user changes the camera height
- **THEN** the message stays in the panel

### Requirement: Warning for unstable vanishing lines
When moving any line endpoint by about two pixels would turn camera A by more than 3° or change a focal length derived from vanishing points by more than 30%, the Camera panel SHALL show a warning. The warning SHALL name the pair, the cause (a line too short, or the two lines nearly parallel and close together) and the fix. Camera A SHALL still update.

#### Scenario: Very short line
- **GIVEN** a calibrated photo 3465x2131 px
- **WHEN** the user shortens one line of the X pair to 34 px
- **THEN** the Camera panel warns that a line of pair 1 is too short and asks for a longer edge, and camera A keeps following the lines

#### Scenario: Nearly parallel lines close together
- **WHEN** both lines of the Z pair lie on neighbouring vertical edges that are almost parallel in the image
- **THEN** the Camera panel warns that pair 2 is unstable and asks to place its lines farther apart across the image

#### Scenario: Well-placed lines
- **WHEN** each pair's lines are long and lie on edges far apart in the image
- **THEN** no warning is shown

#### Scenario: Parallel verticals with a known focal length
- **GIVEN** Focal length is Manual or comes from EXIF
- **WHEN** the Z pair's lines are parallel in the image because the camera is level, and they lie far apart
- **THEN** no warning is shown

#### Scenario: Third pair
- **GIVEN** the third pair is on and its vanishing point sets the lens shift
- **WHEN** one of its lines is too short
- **THEN** the Camera panel warns about pair 3

#### Scenario: Lens shift with parallel verticals
- **GIVEN** a level photo with a vertical lens shift, and a focal length that is Manual, from a known size or from EXIF
- **WHEN** the Z pair's lines are long and lie far apart
- **THEN** no warning is shown
- **WHEN** they are short and lie side by side, so that moving an endpoint by two pixels swaps the lens shift for a tilt
- **THEN** the Camera panel asks to place the lines of that pair farther apart

### Requirement: Flagged lines are marked over the photo
While the manual editor is open, the lines of a pair that triggers the instability warning SHALL be drawn dashed in their axis colour, so the user can see which lines to move.

#### Scenario: Dashed pair
- **GIVEN** the panel warns that pair 2 is unstable
- **WHEN** the user looks at camera A's view in the editor
- **THEN** the two lines of pair 2 are drawn dashed and pair 1 is drawn solid

#### Scenario: Warning resolved
- **WHEN** the user moves the lines of pair 2 until the warning disappears
- **THEN** pair 2 is drawn solid again

### Requirement: Automatically placed lines are well-conditioned
When the automatic calibration pre-places the two lines of a pair, it SHALL choose them on clearly different lines in the image, spread across the image where the detected edges allow. It SHALL NOT place both lines of a pair on the same straight line.

#### Scenario: Collinear edges are not chosen together
- **GIVEN** the strongest detected edges of one direction lie on a single straight line, such as a sea horizon
- **WHEN** the user presses Calibrate
- **THEN** the two pre-placed lines of that pair lie on different lines in the image

#### Scenario: Verticals spread across the image
- **GIVEN** a photo with vertical edges on both its left and right sides
- **WHEN** the user presses Calibrate
- **THEN** the two pre-placed Z lines lie on edges far apart across the image rather than on neighbouring edges
