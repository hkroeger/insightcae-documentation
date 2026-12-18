# 2D Primitives (Faces)

## Quad

```cpp
Quad( <vector:p0>, <vector:Lx>, <vector:Ly> [, <scalar:thickness>] [, centered | center [x][y] ] )
```

Creates a quad face. The quad is located at point p0 and direction and edge lengths are defined by the vectors Lx, Ly.

Optionally, the edges are centered around p0. Either all directions (option `centered`) or only selected directions (option `center [x][y]` where x,y is associated with Lx, Ly respectively).

## Tri

```cpp
Tri( <vector:p0>, <vector:L1>, <vector:L2> )
```

Creates a triangle face from point p0 and spanned by vectors L1 and L2.

## Circle

```cpp
Circle( <vector:p0>, <vector:n>, <scalar:D> [, <scalar:d> ] )
```

Creates a circular face. The circle is centered at p0, the axis vector is n and the diameter D. Optionally, an internal hole with a diameter d is cut out.

## RegPoly

```cpp
RegPoly( <vector:p0>, <vector:n>, <scalar:ne>, <scalar:a> [, <vector:ez>] )
```

Creates a regular polygon. Center of the polygon is at point p0. Normal vector is n. The number of edges is ne. The inner radius (distance from p0 to the edge centers, half the width across flats) is a. The direction from p0 to the first edge center is ez.

## SplineSurface

```cpp
SplineSurface( (<vector:p11>, ..., <vector:p1n>), ..., (<vector:pm1>, ..., <vector:pmn>) )
```

Creates a spline surface through all the given points. Note that all rows need to have the same number of columns.

## BoundedFlatFace

```cpp
BoundedFlatFace( <feature> [, ..., <feature>] )
BoundedFlatFace( <edgesSelection> [, ..., <edgesSelection>] )
```

Creates a flat face from a number of edges. Edges are taken from one or more features or from one or more edge selection sets.

## FillingFace

```cpp
FillingFace( <feature:e0>|<edgeSelection:e0>, <feature:e1>|<edgeSelection:e1> [, inverted] )
```

Creates an interpolated surface between two edges. The two edges e0 and e1 can be given either as edge features or edge selection sets.

## Airfoil

```cpp
Airfoil( <string:name>, <vector:p0>, <vector:L>, <vector:ez>, <scalar:c>, <scalar:t> [, r_EK <scalar:rEK>] [, r_AK <scalar:rAK>] )
```

Creates an airfoil section with specified camber c and thickness t. The camber and thickness distribution are selected by the name argument (e.g. `'naca16'`, `'naca2412'`). Optionally, minimum leading and trailing edge radii can be enforced. The leading edge is positioned at point p0. Length and direction of the chord line are specified by vector L. The normal direction of the foil section, i.e. spanwise direction of the wing, is given by vector ez.

## Naca4

```cpp
Naca4( <string:code>, <vector:p0>, <vector:L>, <vector:ez> )
```

Creates an airfoil section from the NACA four digit series. The four digit code is passed as a string. The leading edge is positioned at point p0. Length and direction of the chord line are specified by vector L. The normal direction of the foil section, i.e. spanwise direction of the wing, is given by vector ez.
