# Import and Submodels

## import

```cpp
import( <path> )
```

Imports a feature from a file. The format is recognized from the filename extension. Supported formats are IGS, STP, BREP.

## STL

```cpp
STL( <path:filename> [, <feature:other transform feature> ] )
```

Imports a triangulated surface for display. The result can only be used for display, no operations can be performed on it. Transformations can be reused from other transform features: the name of another transformed feature can be provided optionally.

## OpenFOAMPatches

```cpp
OpenFOAMPatches( <path:case or polyMesh directory> [, <string:patch name regex>, ... ] [, region <string:region name>] [, time <string:time directory>] [, <feature:other transform feature> ] )
```

Reads boundary patches directly from an OpenFOAM polyMesh (ascii or binary, optionally gzipped; no OpenFOAM installation required) and provides them as a triangulated surface. It can be used wherever an `STL` feature is accepted (e.g. as hull in `Hydrostatics`). All patches whose names match any of the given regular expressions are read; without an expression, all patches are read. The path is either the case directory (the mesh is then read from `<time>[/<region>]/polyMesh`, time defaults to `constant`) or a polyMesh directory. Each selected patch is also available separately as a subshape named like the patch, itself an `OpenFOAMPatches` feature (e.g. `hull.deck`; patch names which are no valid ISCAD identifiers can't be accessed this way). The result is cached; the cache entry is invalidated when the mesh files change.

```cpp
hull = OpenFOAMPatches("/path/to/case", 'hull.*', 'deck');
```

## FreeCADModel

```cpp
FreeCADModel( <path:filename>, <string:solidname> [, <identifier>[.<identifier>] = <scalar:value>, ... ] )
```

Rebuilds a model in FreeCAD and imports the result. An arbitrary number of parameter/value pairs can be passed into FreeCAD.

## SailCut3D

```cpp
SailCut3D( <path> )
```

Imports a SailCut `*.panel3d` XML file and returns a compound containing one face per sail panel. Each panel face is constructed from the four boundary curves (left/luff, right/leech, top/head, bottom/foot) stored in the file.

## loadmodel

```cpp
loadmodel( <identifier:modelname> | <path:file> [, <identifier> = <value>, ... ] )
```

Imports a submodel. Either a model name is given, which is read from the file `<modelname>.iscad`, or an explicit file path. The model file is searched in the following locations:

1.  the directories listed in the environment variable `ISCAD_MODEL_PATH` (separated by ":")
2.  the subdirectory `iscad-library` in the shared file directories of InsightCAE
3.  the current directory

Only the features which were marked as components in the submodel (defined with ":" instead of "=") are included in the resulting compound. An arbitrary number of parameters are passed from the current model into the submodel and override symbols defined there with `?=`. The type of each value is deduced from the expression:

| Value syntax | Type |
|---|---|
| `<vector>` | point |
| `!<vector>` | direction |
| `<scalar>` | scalar |
| `<feature>` | feature |
| `%<datum>` | datum |

All symbols of the submodel can be accessed from the resulting feature, e.g. `sub$L`, `sub@p0`, `sub%plane`, `sub.part`.

## for

```cpp
for( <identifier:var>, <scalar:start>, <scalar:end>, [inc <scalar:increment>,] <submodel> )
```

Creates multiple instances of a submodel in a loop. The loop variable var runs from start while it is smaller than end, incremented by increment (default 1). The submodel is either an in-situ submodel `{ ... }` or a model name/path with optional parameters like in `loadmodel`. In each instance, the loop variable is set to its current value. Inside the loop body, the feature symbol `PREV` is replaced by the previous instance, which allows chained constructions. The instances are accessible as `instance0`, `instance1`, ..., the last one as `instanceFinal`.

```cpp
row = for(i, 0, 5, { c: Cylinder(i*20*EX, ax 10*EZ, 5); });
```

## asModel

```cpp
asModel( <verticesSelection>|<edgesSelection>|<facesSelection>|<solidSelection> )
```

Creates a new feature from selected entities of an existing feature. The short form is `*<selection>`.
