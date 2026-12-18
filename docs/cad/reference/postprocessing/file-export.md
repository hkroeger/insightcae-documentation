# File Export

## saveAs

```cpp
saveAs( <path:file> ) << <feature> [ <identifier:name> = <faceSelection> ... ];
```

Exports the feature geometry to a file. The format is determined by the extension:

| Extension | Format |
|---|---|
| `.brep` | OpenCASCADE BREP |
| `.stp`, `.step` | STEP |
| `.igs`, `.iges` | IGES |
| `.stl` / `.stlb` | STL (ASCII / binary) |
| `.emesh` | OpenFOAM edge mesh of all edges |
| `.dot` | Graphviz graph of the feature dependencies |

The syntax accepts a list of named face groups after the feature, but they are currently not written to the file.

## exportSTL

```cpp
exportSTL( <path:file> [, <scalar:accuracy>] [, ascii] ) << <feature>;
```

Exports a triangulation of the feature to an STL file. Optionally, the triangulation accuracy can be specified. By default, a binary STL file is written; the keyword `ascii` selects ASCII format.

## exportEMesh

```cpp
exportEMesh( <path:file>, <scalar:accuracy>, <scalar:maxlen> ) << <edgeSelection>;
```

Exports the selected edges as a discretized edge mesh (OpenFOAM eMesh format, e.g. for snappyHexMesh feature edge snapping). Accuracy and maximum segment length control the discretization.
