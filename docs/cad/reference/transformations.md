# Transformation and Patterns

## Transform

```cpp
Transform( <feature:base>, <vector:trans>, <vector:rot> [, <scalar:scale>] )
```

Transforms the base feature by translating it by vector trans and rotating it around vector rot (magnitude gives angle, axis goes through global origin). Optionally, the base feature is scaled by the factor scale.

## Rotate

```cpp
Rotate( <feature:base>, <vector:rot>, <vector:origin> )
```

Rotates the base feature around vector rot (magnitude gives angle), the axis goes through point origin.

## Place

```cpp
Place( <feature:base>, <vector:p0>, <vector:ex>, <vector:ez> [, <vector:refpt> ] )
Place( <feature:base>, <feature:other_place> )
```

Places the feature base in a new coordinate system. The new origin is at point p0, the new x-axis along vector ex and the new z-direction is ez. Optionally, the point refpt is made coincident with p0 instead of the origin. With the second form, the placement is copied from another Place-feature other_place.

## Mount

```cpp
Mount( <feature:part>, <datum:from>, <datum:to> [, rotate <scalar:angle>] [, offset <scalar:distance>] [, flip] )
```

Moves the feature part such that its frame `from` coincides with the frame `to`: origin onto origin, normal onto normal and x direction onto x direction. Frames are datum planes, typically the mounting frame of a part, which implements an [interface](../submodels.md#interfaces) (e.g. `screw%mount`). If a datum is an axis instead, an arbitrary x direction is used (sufficient for rotationally symmetric parts). The options have to be given in the order shown:

* `rotate`: the target frame is rotated about its normal by the given angle,
* `offset`: the target frame is shifted along the normal of `to` by the given distance,
* `flip`: the normal of the target frame is reversed, e.g. if a frame does not follow the convention of the [library interfaces](../submodels.md#interfaces-of-the-model-library) (normal = outward normal of the surface, onto which the part is mounted).

All subshapes and datums of the part are moved along, so that e.g. the tool for a matching hole can be used directly:

```cpp
s = loadmodel(ScrewDINHexa, Dn=8) implements Screw;
top = SPlane([25,25,0], EZ, EY);
ms = Mount(s, s%mount, top);
plate: Box(O, 50*EX, 50*EY, -10*EZ) - ms.throughhole;
```

## RefPlace

```cpp
RefPlace( <feature:base>, [ <placement condition>, ...] )
```

Places the feature base by solving a set of placement conditions numerically (experimental). Available placement conditions are:

- `<vector> == <vector>` (same point coordinates or vector components)
- `<vector> parallel <vector>` (same vector orientation)
- `<datum> aligned <datum> [inverted]` (direction properties of two datums are parallel or antiparallel. The latter holds, if keyword `inverted` is present)
- `<datum> inclined <datum> <scalar>`
- `<datum> coaxial <datum> [inverted]`
- `<vector> inplane <datum>`
- `<vector> onaxis <datum>`

## AlignWithBoundingBox

```cpp
AlignWithBoundingBox( <feature:base>,
    <feature:other>, <vector:direction>, min|center|max, min|center|max
    [, <feature:other2>, <vector:direction2>, min|center|max, min|center|max, ... ] )
```

Translates the base feature along direction such that the extremities of its bounding box line up with those of other, measured along direction. The first location keyword refers to the bounding box of other, the second to that of base. Several alignments can be given; they are applied one after another.

```cpp
# put b on top of a
b2 = AlignWithBoundingBox(b, a, EZ, max, min);
```

## InhomScale

```cpp
InhomScale( <feature:base>, <vector:scalefactor> )
```

Scales the base feature by independent factors for each coordinate direction (components of scalefactor).

## Mirror, FlipX, FlipY, FlipXY

```cpp
Mirror( <feature:base>, <datum:plane> )
FlipX( <feature> )
FlipY( <feature> )
FlipXY( <feature> )
```

`Mirror` mirrors the base feature over the given datum plane. `FlipX` mirrors over the YZ plane, `FlipY` over the XZ plane and `FlipXY` over the diagonal plane with normal n=[1,1,0].

## LinearPattern

```cpp
LinearPattern( <feature:base>, <vector:delta_l>, <scalar:n> )
```

Copies the base feature into a linear pattern. The copies of the base feature are shifted in increments of delta_l. The number of copies is n.

## CircularPattern

```cpp
CircularPattern( <feature:base>, <vector:p0>, <vector:deltaphi>, <scalar:n> [, centered] [, not '<i>,<j>,...'] )
CircularPattern( <feature:base>, <feature:other_pattern> )
```

Copies the base feature into a circular pattern. The copies are rotated around the axis which goes through the point p0 and has the direction of deltaphi. The angular step between successive copies is given by the length of deltaphi and the number of copies is n. If the keyword `centered` is given, the pattern is created symmetrically in both directions of rotation (the total number of elements is kept). With `not` followed by a comma separated list of (one-based) instance numbers, single instances can be omitted. With the second form, the settings are copied from an existing CircularPattern-feature other_pattern.

## CurvePattern

```cpp
CurvePattern( <feature:base>, <feature:curve>, <scalar:delta>, <scalar:n> )
```

Copies the base feature into a linear pattern along a curve feature (curve). The distance between subsequent copies is delta and n copies are created.

## Exploded

```cpp
Exploded( <datum:refaxis>, <feature:c0> [, ..., <feature:cn> ] )
```

Creates an exploded state from the supplied list of features. The components are translated along the direction of refaxis.
