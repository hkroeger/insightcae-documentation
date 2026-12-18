# Vectors

Example:

```cpp
v ?= 5*EX + 3*EY + [0,0,1];
ev = v/mag(v);
```

The "?=" operator assigns a default value. This needs to be used for symbols which are intended to be used as parameters in the "loadmodel" feature command. Symbols defined by the equal sign operator ("=") cannot be overridden during the loadmodel command.

Supported operations are listed in the [table below](#tab:iscad_vectorOps).

| InsightCAD script | Description |
|---|---|
| `+ -` | basic algebra |
| `[<x>, <y>, <z>]` | vector from components |
| `<scalar>*<vector>` | scaled vector |
| `<vector>/<scalar>` | scaled vector |
| `<vector:a>^<vector:b>` | Cross product a × b |
| `normalized(<vector>)` | unit vector in direction of vector |
| `rot(<vector> by <scalar:angle> [around <vector:axis>])` | vector rotated by angle around axis (default: EZ) |
| `<feature>@<identifier>` | point property of feature |
| `<feature>!<identifier>` | vector (direction) property of feature |
| `<vector> in <feature>` | point given in the coordinate system of the feature (see below) |
| `<vector:p> >> <datum:plane>` | projection of point p onto plane |
| `<vector:p> >> (<datum:plane>, <vector:dir>)` | projection of point p onto plane along direction dir |
| `<vector:p> >> (<feature>, <vector:dir>)` | projection of point p onto the feature along direction dir |
| `bbmin(<feature>)` | minimum corner of feature bounding box |
| `bbmax(<feature>)` | maximum corner of feature bounding box |
| `cog(<feature>)` | center of gravity coordinates of feature |
| `surfcog(<feature>)` | center of gravity of the surface of feature |
| `surfinert1(<feature>)`, `surfinert2`, `surfinert3` | principal inertia axes of the surface of feature |
| `coord(<vertex selection>)` | coordinates of a (single) selected vertex |
| `scoord(<feature>)` | coordinates of a feature which consists of a single vertex |
| `pointOnEdge(<feature>, <scalar:t>)` | point on a single-edge feature at relative curve parameter t (0..1) |
| `circcenter(<edge selection>)` | center of a circular edge |
| `xsec_cc(<feature:c1>, <feature:c2>)` | intersection point of two curves |
| `refpt(<datum>)` | reference point of datum (base point of axis or plane) |
| `refdir(<datum>)` | reference direction of datum (direction of axis or normal of plane) |
| `plnorm(<datum>)` | normal direction of a datum plane |
| `plx(<datum>)`, `ply(<datum>)` | x and y direction of the coordinate system of a datum plane |
| `Mechanism_CrankDrive(<scalar:L>, <vector:c2>, <scalar:r2>, <vector:p1>, <vector:eax>)` | joint location of a two-link mechanism (see below) |
| `Mechanism_Slider(<scalar:L>, <vector:p0>, <vector:psl>, <vector:esl>)` | joint location of a crank-slider mechanism (see below) |

**Table:** Vector operations and functions in ISCAD scripts
{#tab:iscad_vectorOps}

The `in` operator interprets the vector as local coordinates in the coordinate system of a feature. It works for features which provide the reference point `O` and the vectors `EX`, `EY` and `EZ`, e.g. loaded submodels which were transformed. For other features the vector is returned unchanged.

The mechanism functions help with the kinematic positioning of linkages:

-   `Mechanism_CrankDrive` returns the point which has distance L from the fixed point p1 and distance r2 from point c2. The solution is found by rotating the direction from p1 to c2 around the axis eax.
-   `Mechanism_Slider` returns the point which has distance L from point p0 and lies on the slider line through psl with direction esl.

There are vectors predefined in each model. They are included in the [table of predefined symbols](datums.md#tab:iscad_datums).
