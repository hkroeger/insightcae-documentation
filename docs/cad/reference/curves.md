# 1D Primitives (Curves and Wires)

## Line

```cpp
Line( <vector:p0>, <vector:p1> )
```

Creates a line between point p0 and p1.

## Arc

```cpp
Arc( <vector:p0>, <vector:et0>, <vector:p1> )
```

Creates an arc between point p0 and p1. At point p0, the arc is tangent to vector et0.

## Arc3P

```cpp
Arc3P( <vector:p0>, <vector:pm>, <vector:p1> )
```

Creates an arc between point p0 and p1 through intermediate point pm.

## Ellipse

```cpp
Ellipse( <vector:p0>, <vector:axmaj>, <vector:axmin> )
```

Creates an ellipse around point p0. The major axis has length and direction of axmaj. The minor axis length is that of axmin. Its direction is corrected to be orthogonal to axmaj.

## Polyline, Polygon, ClosedPolyline

```cpp
Polyline( <vector:p0>, <vector:p1>, ..., <vector:pn> )
Polygon( <vector:p0>, <vector:p1>, ..., <vector:pn> )
ClosedPolyline( <vector:p0>, <vector:p1>, ..., <vector:pn> )
```

These commands create a wire from a number of corners, connected by straight edges. `Polyline` creates an open wire, `Polygon` a closed wire. `ClosedPolyline` also creates a closed polyline from the given list of points p0 to pn.

## SplineCurve

```cpp
SplineCurve( <vector:p0>, ..., <vector:pn> [, der <vector:tan0> <vector:tan1>] )
```

Creates a spline curve through all given points p0 to pn. Optionally, the tangent vectors at the start and end point can be prescribed after the keyword `der`.

## RapproximatedCurve

```cpp
RapproximatedCurve( <vector:p0>, <vector:p1>, <feature:orgCurve> [, der <vector:tan0> <vector:tan1>] )
```

Creates a spline starting at p0 and ending at p1. Both endpoints are projected onto orgCurve; the curve follows orgCurve between those projections, with smooth transition wings blending from the new endpoints to their respective projection points on the original curve. Optionally, tangent vectors tan0 and tan1 can be supplied with the `der` keyword to enforce departure/arrival directions at the new endpoints.

## Helix

```cpp
Helix( <vector:p0>, <vector:p1>, <scalar:d>, <scalar:n> )
```

Creates a helical curve on a cylinder of diameter d. The cylinder axis runs from p0 to p1 and the curve makes n turns over this length. The start and end points are provided as `p0` and `p1`, the tangents at the ends as `et0` and `et1`.

## Spring

```cpp
Spring( <vector:p0>, <vector:p1>, <scalar:d>, <scalar:n> )
```

Like `Helix`, but the result is a wire which additionally contains straight connections from the axis points p0 and p1 to the ends of the helix.

## Spiral

```cpp
Spiral( <vector:p0>, <vector:axis>, <scalar:n>, <scalar:a> [, <scalar:P>] )
```

Creates an Archimedean spiral around center point p0 in the plane normal to axis. The spiral makes n revolutions, the radius grows with factor a per radian. If a pitch P is given (default 0), the spiral additionally advances along the axis by P per revolution.

## SineWave

```cpp
SineWave( <scalar:l>, <scalar:A> )
```

Creates a sine curve (single period) with wave length l and amplitude A.

## CoilPath

```cpp
CoilPath( <scalar:l>, <scalar:dcore>, <scalar:nr>, <scalar:d>, <scalar:R>, <scalar:rmin>, <scalar:nl>, <scalar:dr> )
```

Creates a wire which represents the path of a coil in an electric motor. The straight part of the windings has length l, the core width is dcore, the number of turns nr and the wire distance (approx. equal to wire diameter) is d. The coil is wound on a yoke of radius R. The smallest bending radius is rmin. Multiple radial layers are activated by giving a value for nl. Radial spacing between layers is then dr.

The motor axis is along EZ while the radial direction is EX.

## Wire

```cpp
Wire( <edgeSelection> )
```

Creates a wire from a number of edges.

## WireFillet

```cpp
WireFillet( <vertexSelection:vertices>, <scalar:r> )
```

Creates fillets at selected vertices of a wire. All vertices in the selection set vertices are rounded with radius r.

## ClipWire

```cpp
ClipWire( <feature:wire>, <scalar:Ls>, <scalar:Le> )
```

Modifies an open wire feature by clipping its ends. From the beginning, a segment of length Ls is removed and from the end a segment of length Le.

## FaceIsoCurve

```cpp
FaceIsoCurve( <faceSelection>, u|v, <scalar:isovalue> )
```

Creates a curve in all selected faces along a constant parameter value.

## MaxSurfaceCurvature

```cpp
MaxSurfaceCurvature( <faceSelection> [, <vector:startPoint>] )
```

Traces the ridge line of maximum curvature on each of the selected faces, e.g. the leading edge of an airfoil surface. The trace starts from the point of maximum curvature on the face or, if a start point is given, from the curvature ridge next to the projection of the start point onto the face. It follows the ridge in both directions until it reaches the face boundary or the curvature drops below 5% of the start value. Returns a compound with one edge per face.

## SingleVertex

```cpp
SingleVertex( <vector:location> )
```

Creates a topological vertex at the specified location.
