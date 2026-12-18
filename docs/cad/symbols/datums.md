# Datums

Some simple examples are given below.

```cpp
myaxis   ?= RefAxis(O, EX+EY); # diagonal axis
myplane  = Plane(5*EX, EY);  # offset plane
myplane2 = XZ << 5*EX; # same offset plane
axis2    = xsec_plpl(XY, myplane); # axis at intersection of XY-Plane and offset plane
```

The "?=" operator assigns a default value. This needs to be used for symbols which are intended to be used as parameters in the "loadmodel" feature command. Symbols defined by the equal sign operator ("=") cannot be overridden during the loadmodel command.

Supported operations are listed in the [table below](#tab:iscad_datumOps).

| InsightCAD script | Description |
|---|---|
| `<feature>%<identifier>` | Access datum inside another feature. |
| `<datum> << <vector:Δ>` | Copy of datum, translated by Δ (works for all kinds of datums) |
| `RefPt(<vector:p>)` | Datum point at location p. |
| `RefAxis(<vector:p0>, <vector:e_x>)` | Axis with origin p0 and direction e_x. |
| `Plane(<vector:p0>, <vector:n>)` | Datum plane with origin p0 and normal n. |
| `SPlane(<vector:p0>, <vector:n>, <vector:e_up>)` | Additionally, the y-direction of the plane CS is aligned with e_up. |
| `TPlane(<vector:p0>, <vector:p1>, <vector:p2>)` | Datum plane through three points. |
| `xsec_axpl(<datum:ax>, <datum:pl>)` | Datum point at intersection between axis ax and plane pl |
| `xsec_plpl(<datum:pl1>, <datum:pl2>)` | Datum axis at intersection between plane pl1 and pl2 |
| `xsec_ppp(<datum:pl1>, <datum:pl2>, <datum:pl3>)` | Datum point at intersection between three planes |

**Table:** Datum operations and functions in ISCAD scripts
{#tab:iscad_datumOps}

There are datums predefined in each model. They are listed in the [table below](#tab:iscad_datums).

| InsightCAD script | Description |
|---|---|
| `M_PI` | π |
| `deg` | Conversion factor from degrees to radians (π/180) |
| `EX` | Unit vector in X direction (1 0 0)^T |
| `EY` | Unit vector in Y direction (0 1 0)^T |
| `EZ` | Unit vector in Z direction (0 0 1)^T |
| `O` | Origin (0 0 0)^T |
| `XY` | X-Y-Plane |
| `XZ` | X-Z-Plane |
| `YZ` | Y-Z-Plane |

**Table:** Predefined symbols (scalars, vectors and datums) in ISCAD scripts
{#tab:iscad_datums}
