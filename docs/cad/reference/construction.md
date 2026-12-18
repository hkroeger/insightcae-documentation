# Construction from Sections and Paths

## Extrusion

```cpp
Extrusion( <feature:sec>, <vector:L> [, centered] )
```

Creates an extrusion of the planar feature sec. The direction and length of the extrusion is given by the vector L. If the keyword `centered` is given, the extrusion is centered around the base feature.

## Revolution

```cpp
Revolution( <feature:xsec>, <vector:p0>, <vector:axis>, <scalar:angle> [, centered] )
```

Creates a revolution of the planar feature xsec. The rotation axis is specified by origin point p0 and the direction vector axis. Revolution angle is specified as angle. By giving the keyword `centered`, the revolution is created symmetrically around the base feature.

## Pipe

```cpp
Pipe( <feature:spine>, <feature:xsec> [, fixedbinormal <vector>] [, orient] [, reapprox] )
```

Sweeps the planar section xsec along the curve feature spine. The xsec is expected at global origin [0,0,0] and is moved to the beginning of the spine. By fixing the binormal direction using keyword `fixedbinormal` and a fixed direction, problems with erratic twisting of the section on spiral paths can be avoided. By default, the section is not rotated. If keyword `orient` is given, the z-axis of the section is aligned with the tangent of the spine. The keyword `reapprox` triggers a reapproximation of the spine wire into a single b-spline curve (experimental).

## Sweep

```cpp
Sweep( <feature:xsec0>, ..., <feature:xsecn> )
```

Interpolates a solid through the planar sections xsec0 to xsecn.

## RotatedHelicalSweep

```cpp
RotatedHelicalSweep( <feature:xsec>, <vector:p0>, <vector:axis>, <scalar:P> [, <scalar:revoffset>] )
```

Sweeps the planar section xsec helically around the axis through p0 with direction axis. P is the pitch (axial advance per revolution). Optionally, an angular offset revoffset can be given (default 0).

## Sheet

```cpp
Sheet( <feature:base>, <scalar:t> )
```

Creates a solid from a shell feature by adding thickness t.

## Offset

```cpp
Offset( <feature:base>, <scalar:t> )
```

Creates an offset surface from a shell feature by displacing the surfaces in normal direction by distance t.

## Stringer

```cpp
Stringer( <feature:spine>, <vector:n>, <scalar:t>, <scalar:w> [, ext0 <scalar:ext0> ] [, ext1 <scalar:ext1> ] )
```

Creates a stringer along a curve or a wire on a surface.

## Tongue

```cpp
Tongue( <feature:spine>, <vector:direction>, <vector:insidePt>, <scalar:t>, <scalar:w>, <scalar:overlap>, <scalar:delta> )
```

Creates a tongue extension along a section curve between two surface parts.
