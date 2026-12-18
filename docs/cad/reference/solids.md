# 3D Primitives (Solids)

## Box

```cpp
Box( <vector:p0>, <vector:L1>, <vector:L2>, <vector:L3> [, centered | center [x][y][z] ] )
```

Creates a box volume. The box is located at point p0 and edge directions and lengths are defined by the vectors L1, L2, L3. By default, p0 is a corner and the other corners are found by translating p0 along combinations of L1, L2, L3. Optionally, the edges are centered around p0. Either all directions (option `centered`) or only selected directions (option `center [x][y][z]` where x,y,z is associated with L1, L2, and L3 respectively, e.g. `center xy`).

## Cylinder

```cpp
Cylinder( <vector:p0>, [ax] <vector:p1_or_axis>, <scalar:Da> [, <scalar:Di>] [, centered] )
```

Creates a cylinder based on point p0. The cylinder extends up to point p1_or_axis or, if the keyword `ax` is given, along the length vector p1_or_axis. The outer diameter of the cylinder is Da. If an inner diameter Di is given, a hollow cylinder is created. The cylinder is centered with respect to p0, if the keyword `centered` is supplied.

## Ring

```cpp
Ring( <vector:p0>, <vector:p1>, <scalar:Da>, <scalar:Di> )
```

Creates a hollow cylinder (ring) between points p0 and p1 with outer diameter Da and inner diameter Di.

## Shoulder

```cpp
Shoulder( <vector:p0>, <vector:dir>, <scalar:d> [, <scalar:Dmax>] )
```

Creates a semi-infinite annular volume starting at p0 and extending in direction dir. The inner diameter is d, the outer diameter is Dmax (default: 1e6, i.e. practically unbounded).

## Cone

```cpp
Cone( <vector:p0>, <vector:p1>, <scalar:D0>, <scalar:D1> )
```

Creates a cone between point p0 and p1. At point p0, the diameter is D0 and at p1 it is D1.

## Sphere

```cpp
Sphere( <vector:p0>, <scalar:D> )
```

Creates a sphere around point p0 with diameter D.

## Torus

```cpp
Torus( <vector:p0>, <vector:axisTimesD>, <scalar:d> )
```

Creates a torus around center point p0. The axis is specified by the direction of axisTimesD and the torus diameter by its magnitude. The tube diameter is d.

## Pyramid

```cpp
Pyramid( <feature:base>, <vector:ptip> )
```

Creates a pyramid from the planar base feature and the tip point ptip.

## Bar

```cpp
Bar( <vector:p0> [ext <scalar:ext0>] [vmiter <scalar:vmiter0>] [hmiter <scalar:hmiter0>],
     <vector:p1> [ext <scalar:ext1>] [vmiter <scalar:vmiter1>] [hmiter <scalar:hmiter1>],
     <feature:xsec>, <vector:up> [, <vector:attractPt>] )

Bar( <feature:spine>, [start [ext ...] [vmiter ...] [hmiter ...],] [end [ext ...] [vmiter ...] [hmiter ...],]
     <feature:xsec>, <vector:up> [, <vector:attractPt>] )
```

This command creates a straight extruded volume from a planar section.

The location of the bar is specified by its start point p0 and end point p1. Alternatively, the end points can be taken from a straight edge feature spine; the end modifications then follow the keywords `start` and `end`. Also needed is a face feature xsec defining the cross section. For orienting the cross section an upward direction up has to be given. If attractPt is given, the cross section is shifted so that the section vertex which is farthest from attractPt lies on the bar axis.

The end points can optionally be shifted along the bar axis by offsets ext0 and ext1. Furthermore, the bar ends can be mitered around the vertical axis (vmiter0, vmiter1) and the horizontal axis (hmiter0, hmiter1).

A bar provides the reference points `p0`, `p1` (shifted end points), `start`, `end`, the vector `ex` (axis direction), the value `L` (length) and the subshapes `xsec` and `spine`.

## SheetBar

```cpp
SheetBar( <vector:p0> [ext <scalar:ext0>] [vmiter <scalar:vmiter0>] [hmiter <scalar:hmiter0>],
          <vector:p1> [ext <scalar:ext1>] [vmiter <scalar:vmiter1>] [hmiter <scalar:hmiter1>],
          <feature:xsec>, <scalar:thickness>, <vector:up> [, <vector:attractPt>] )
```

Like `Bar`, but the section is expected to consist only of lines and the resulting bar will be made of sheets with some added thickness. The sheets are accessible as subshapes (`shell`) for possible use in e.g. FEM models.

## SpurGear, BevelGear

```cpp
SpurGear( <scalar:m>, <scalar:z>, <scalar:t> [, <scalar:clearance>] )
BevelGear( <scalar:m>, <scalar:z>, <scalar:t> [, <scalar:clearance>] )
```

Creates a gear with thickness t. The diameter follows from module m and tooth number z. Optionally, the clearance (as a fraction of module) can be specified. If not specified, 0.2 is used.

## Coil

```cpp
Coil( <vector:p0>, <vector:b>, <vector:l>, <scalar:r>, <scalar:d>, <scalar:nv>, <scalar:nr> )
```

Creates the wire path of a coil wound around a rectangular core. The coil is located at p0, the width and direction of the core are given by vector b and its length and direction by vector l. The bending radius of the windings is r (must not exceed half the core width), the wire diameter is d. nv is the number of layers in vertical direction and nr the number of layers in radial direction.

## SailboatHull

```cpp
SailboatHull( <scalar:L>, <function:keelHeight>, <function:deckWidth>, <function:deckHeight>,
              <scalar:bowAngle>, <scalar:transomAngle> )
```

Creates the solid of a simple sailboat hull, symmetric about the center plane y=0 (x forward, y to starboard, z up, base plane z=0). The deck reaches from x=0 (top of the transom) to x=L (top of the bow). The three shape parameters are 1D functions (e.g. `SplineFunction(...)` or a constant), evaluated at t=0 (stern) ... t=1 (bow):

- `keelHeight`: elevation of the keel line above the base plane,
- `deckWidth`: full beam of the deck; it has to be zero at t=1,
- `deckHeight`: elevation of the deck above the base plane.

The cross section consists of a horizontal deck line, a vertical side line and a quarter circle with the half beam as radius, which is tangent to the side line and meets the center plane orthogonally at the keel. If the depth (deck height minus keel height) is less than the half beam, the side line vanishes and the arc becomes a quarter ellipse.

At the bow, the side surfaces of both sides merge into a straight bow line in the center plane, while the bottom and deck surfaces end in a point at its lower and upper end. `bowAngle` is the rake of the bow line against the vertical (positive: top forward). The stern is closed by a planar transom, `transomAngle` is its rake (positive: top aft, negative: reverse transom). The section planes are tilted about the y-axis, blending linearly from the transom angle to the bow angle. An error is raised, if the angles are so large that neighbouring sections would intersect.

| Property | Description |
|---|---|
| face sets `deck`, `transom`, `side_starboard`, `side_port`, `bottom_starboard`, `bottom_port` | the hull surfaces, e.g. `hull?faces deck` |
| points `transom_top`, `transom_bottom`, `bow_top`, `bow_bottom` | ends of the transom and the bow line in the center plane |
| values `L`, `beam_max`, `bow_line_length` | deck length, maximum beam and length of the bow line |

Example ([download](../examples/sailboathull.iscad)):

```cpp
# Parametric sailboat hull, built with SailboatHull
# units: m, kg

L = 10;          # length on deck

# the functions are evaluated at t=0 (stern) ... t=1 (bow)
keel  = SplineFunction(cubic, (0, 0.6) (0.5, 0) (1, 0.4));      # keel line elevation
beam  = SplineFunction(cubic, (0, 2.4) (0.4, 3) (0.8, 2) (1, 0)); # full deck width (0 at the bow)
sheer = SplineFunction(cubic, (0, 2.2) (0.5, 2.1) (1, 2.6));    # deck elevation

hull: SailboatHull(L, keel, beam, sheer, 20*deg, 10*deg) 'hull';
hull -> density = 217.5; # average density: 8.5 t, floats at 0.8 m

# named faces and reference points of the hull
deck = hull?faces deck;
transom = hull?faces transom;

forestay = hull@bow_top;
LOA = hull$L;
Bmax = hull$beam_max;

# hydrostatics at the design waterline 0.8 m above the base plane
Hydrostatics(hs, 0.8*EZ, EZ, EX, EZ) << (hull, hull);
```
