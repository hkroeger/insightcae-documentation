# Boolean Operations and Modification

Boolean operations are usually written using the operators `|`, `-` and `&` (see the [language guide](../symbols/features.md#features)).

## MergeSolids

```cpp
MergeSolids( <feature> )
```

Creates a boolean union of all (possibly intersecting) volumes of the given feature.

## Compound

```cpp
Compound( <feature:c0> [, <feature:c1>, ..., <feature:cn> ] )
```

Creates a compound (assembly) of multiple features c0 to cn.

## Fillet

```cpp
Fillet( <edgesSelection:edges>, <scalar:r> )
```

Creates fillets at selected edges of a solid. All edges in the selection set edges are rounded with radius r.

## Chamfer

```cpp
Chamfer( <edgeSelection:edges>, <scalar:l> )
```

Creates chamfers at selected edges of a solid. All edges in the selection set edges are chamfered with width l.

## Cutaway

```cpp
Cutaway( <feature:base>, <vector:p0>, <vector:n> )
Cutaway( <feature:base>, <datum:plane> [, inverted] )
```

Removes a halfspace from a feature. The halfspace is either specified by a point p0 and the normal vector n (first form) or by a datum plane (second form). In the latter case, the removal side of plane can be toggled by giving the option `inverted`.

## CutUp

```cpp
CutUp( <feature:base>, <vector:n>, <scalar:t>, <vector:p0> [, ..., <vector:pn>] )
```

Cuts up the base feature into several pieces with planar cuts at p0 to pn with normal n and cut thickness t. The result pieces are stored in subshapes of name `cut_<i>`.

## Split

```cpp
Split( <feature:source>, <feature:tool> )
```

Splits the source feature by the tool feature. The result contains all pieces.

## Partition

```cpp
Partition( <feature:base>, <feature:tool> )
```

Partitions the base feature by the tool feature.

## SplitSurface

```cpp
SplitSurface( <feature:base>, <feature:tool1> : <identifier:name1> [, <feature:tool2> : <identifier:name2>, ...] )
```

Splits the outer surface of the (single) solid base by the given tool features and rebuilds the solid. For each tool, the faces of the result which are part of the tool solid are provided as a named face selection and as a subshape, e.g. `res?faces inlet` or `res.inlet`. This is useful for defining boundary patches for meshing.

## GlueFaces

```cpp
GlueFaces( <feature> [, <scalar:tol>] )
```

Glues coincident faces of the solids in the feature, so that adjacent solids share common faces (tolerance tol, default 1e-3).

## StitchedShell, StitchedCompound

```cpp
StitchedShell( <faceSelection> [ <scalar:tol> ] )
StitchedCompound( <faceSelection> [ <scalar:tol> ] )
```

Create a stitched shell from selected faces. The default tolerance is 0.001.

## StitchedSolid

```cpp
StitchedSolid( <feature:f1> [, <feature:f2> [, ...] ] [, <scalar:tol>] )
```

Creates a stitched solid from all faces of the provided features. The default tolerance is 0.001.

## FixShape

```cpp
FixShape( <feature:in> )
```

Runs some repair operations on the output shape of feature in.

## Projected

```cpp
Projected( <feature:base>, <feature:target>, <vector:dir> )
```

Projects the feature base onto the feature target. The direction has to be prescribed by vector dir.

## ProjectedOutline

```cpp
ProjectedOutline( <feature:base>, <datum:plane> )
```

Projects the outline (silhouette) of the base feature onto the datum plane. If the base feature consists only of edges, the edges are projected.
