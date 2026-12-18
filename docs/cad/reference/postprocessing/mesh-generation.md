# Mesh Generation

## gmsh

```cpp
gmsh( <path:outputfile> ) << <feature>
  L = ( <scalar:Lmax> <scalar:Lmin> )
  [linear]
  [vertexGroups( <name> = <vertexSelection> [@ <scalar:size>] ... )]
  [edgeGroups( <name> = <edgeSelection> [@ <scalar:size>] ... )]
  [faceGroups( <name> = <faceSelection> [@ <scalar:size>] ... )]
  [volumeGroups( <name> = <solidSelection> [@ <scalar:size>] ... )]
  [vertices( <name> = <vector:location> ... )]
  [meshSizes( <vector:center>, <scalar:radius>, <scalar:size> ... )]
  [screwHeads( <name> = <feature> [sub <identifier>] [@ <scalar:size>] ... )]
  [screwBases( <name> = <feature> [sub <identifier>] [@ <scalar:size>] ... )]
  [screws( <name> = <feature> [sub <identifier>] ... )]
  [keepTmpDir]
;
```

Generates a (triangular or tetrahedral) mesh of the feature using Gmsh, e.g. for an FEA analysis. The mesh format is determined by the output file extension (e.g. `.med`). Group names may be identifiers or strings.

- `L`: maximum and minimum element size.
- `linear`: switches from quadratic to linear elements.
- `vertexGroups`, `edgeGroups`, `faceGroups`, `volumeGroups`: named groups (see the [language guide](../../shape-selection.md#lower-dimensional-shape-selection) for selection sets). An optional local mesh size is appended after `@`.
- `vertices`: creates additional named nodes at the given locations.
- `meshSizes`: local refinement inside spheres, given by center, radius and element size.
- `screwHeads`, `screwBases`, `screws`: define screw connections for structural analysis. The geometry is taken from the given feature (or from its subshape after `sub`).
- `keepTmpDir`: keeps the temporary Gmsh working directory for inspection.

```cpp
c:
Cylinder(O, 100*EX, 25)
 |
Cylinder(100*EX, ax 100*EX, 50)
;

gmsh("c.med") << c
     L = (10 0.1)
     linear
     faceGroups(
      lo_f = c?faces('isPlane&&minimal(CoG.x)')
      up_f = c?faces('isPlane&&maximal(CoG.x)')
     )
;
```

## gmshExtrusion

```cpp
gmshExtrusion( <path:outputfile> ) << <feature>
  L = ( <scalar:Lmax> <scalar:Lmin> ) h = <scalar:h> nLayers = <scalar:n>
  [linear]
  [grading = <scalar:g>]
  [noRecombine]
  [vertexGroups( ... )]
  [edgeGroups( ... )]
  [baseFaceGroups( ... )]
  [topFaceGroups( ... )]
  [volumeGroups( ... )]
  [vertices( ... )]
  [keepTmpDir]
;
```

Creates a 2D mesh of a planar (sheet) feature using Gmsh and extrudes it in normal direction by the height h with nLayers element layers. Faces on the base and top side of the extrusion are named with `baseFaceGroups` and `topFaceGroups`; edge groups name the lateral faces generated from the edges. `grading` is the ratio of the last to the first layer height in extrusion direction (default 1, i.e. uniform layers). By default, the triangles of the base mesh are recombined into quads, which gives hexahedra; `noRecombine` keeps the triangles, which gives prisms. A group in `baseFaceGroups` can be followed by the keyword `transfinite` (`baseFaceGroups( name = <faces> [@ <size>] transfinite )`); its faces are then meshed as transfinite (structured) surfaces. Gmsh requires each such face to have 3 or 4 corners and matching numbers of nodes on opposite edges. The other options are as for `gmsh`.

## frame

```cpp
frame( <path:outputfile> ) << L = <scalar:L> <feature:bar1> [, <feature:bar2>, ...];
```

Creates a beam (frame) mesh in MED format from the given bar features (e.g. created by `Bar`). Each feature has to provide the reference points `p0` and `p1`, between which a beam is created. Crossing beams are split at their intersections. L is the element length. Requires InsightCAE to be compiled with MED support.
