# Feature Commands

There is a large number of feature commands for creating and modifying geometry. A complete description of all commands is given in the [command reference](reference/index.md). The same descriptions are available in the ISCAD editor in the "Insert feature" dialog (Ctrl+F). The commands can be grouped as follows:

| Category | Commands |
|---|---|
| 1D (curves, wires) | Line, Arc, Arc3P, Ellipse, Polyline, Polygon, ClosedPolyline, SplineCurve, RapproximatedCurve, Helix, Spring, Spiral, SineWave, CoilPath, Wire, WireFillet, ClipWire, FaceIsoCurve, MaxSurfaceCurvature, SingleVertex |
| 2D (faces) | Quad, Tri, Circle, RegPoly, SplineSurface, BoundedFlatFace, FillingFace, Airfoil, Naca4 |
| 3D (solids) | Box, Cylinder, Ring, Shoulder, Cone, Sphere, Torus, Pyramid, Bar, SheetBar, SpurGear, BevelGear, Coil |
| From sections and paths | Extrusion, Revolution, Pipe, Sweep, RotatedHelicalSweep, Sheet, Offset, Stringer, Tongue |
| Sketches | Sketch, ConstrainedSketch |
| Import and submodels | import, STL, FreeCADModel, SailCut3D, loadmodel, for, asModel |
| Boolean and modification | MergeSolids, Compound, Fillet, Chamfer, Cutaway, CutUp, Split, Partition, SplitSurface, GlueFaces, StitchedShell, StitchedCompound, StitchedSolid, FixShape, Projected, ProjectedOutline |
| Transformation and patterns | Transform, Rotate, Place, Mount, RefPlace, AlignWithBoundingBox, InhomScale, Mirror, FlipX, FlipY, FlipXY, LinearPattern, CircularPattern, CurvePattern, Exploded |

Some frequently used commands are shown below.

## Transformation

`Transform(<feature:f>, <vector:delta>, <vector:phi> [, <scalar:scale>])`

Transformation of feature f. Translation by vector delta and rotation around axis vector phi (magnitude of phi gives rotation angle). Optionally, the feature is scaled by the factor scale.

`Place(<feature:f>, <vector:p_0>, <vector:e_x>, <vector:e_z>)`

Places the feature f in a new coordinate system. The new origin is at point p_0, the new x-axis along vector e_x and the new z-direction is e_z.

## Import

`import(<path>)`

Imports solid geometry from a file. The format is recognized from the filename extension. Supported formats are IGS, STP, BREP.

`Sketch(<datum:pl>, <path:file>, <string:name> [, <identifier>=<scalar>, ... ])`

Reads a sketch (i.e. a singly closed contour) from a file. The geometry in the sketch is expected to be drawn in the X-Y-Plane. It is placed on the given plane pl. Sketch file format is recognized from the file name extension. Supported are ".dxf" and ".fcstd" (FreeCAD). The name is interpreted as layer name in DXF and sketch name in FreeCAD files.

For FreeCAD sketches, a list of parameter values can optionally be supplied. Upon loading, the sketch will be regenerated through FreeCAD with these values.

Parametric sketches can also be defined directly in the script with [ConstrainedSketch](reference/sketches.md#constrainedsketch), which can be edited graphically in ISCAD.

`loadmodel( <identifier:modelname> [, <identifier> = <feature>|<datum>|<vector>|<scalar>, ... ] )`

Parses another InsightCAD model (submodel) and inserts a compound of all features into the current model, which were marked as components in the submodel (i.e. which were defined with the colon ":" operator instead of the equal sign "=" in the submodel).

The model filename has to be "<modelname>.iscad". It is searched for in the following directories:

1.  the directories listed in the environment variable "ISCAD_MODEL_PATH" (separated by ":")

2.  the subdirectory "iscad-library" in InsightCAEs shared file directory

3.  in the current directory

Optionally, a list of symbols is inserted into the namespace of the submodel (additional optional parameters). See the [command reference](reference/import.md#loadmodel) for how vectors are passed as directions and how datums are passed.

## Geometry Construction

`Extrusion(<feature:f>, <vector:L> [, centered ] )`

Extrude the feature f with direction and length vector L. When the keyword "centered" is given, the extrusion is centered around f.

`Revolution( <feature:f>, <vector:p_0>, <vector:axis>, <scalar:phi> [, centered] )`

Creates a revolution of the planar feature f. The rotation axis is specified by origin point p_0 and the direction vector axis. Revolution angle is specified by phi. By giving the keyword "centered", the revolution is created symmetrically around the base feature.
