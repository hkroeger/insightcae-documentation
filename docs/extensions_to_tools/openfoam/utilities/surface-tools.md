# Surface and Feature Edge Tools

## eMesh2VTK

Converts an OpenFOAM feature edge file (`.eMesh`) into a legacy VTK file, e.g. for viewing in ParaView.

```bash
eMesh2VTK <file.eMesh> <file.vtk>
```

## eMeshTransformPoints

Translates, rotates and/or scales the points of an `.eMesh` file.

```bash
eMeshTransformPoints <in.eMesh> <out.eMesh> [-translate '(x y z)'] [-rotate '(<from> <to>)'] [-scale '(sx sy sz)'] [-rollPitchYaw '(r p y)'] [-yawPitchRoll '(y p r)']
```

Used by the toolkit to transform feature edge files together with their geometry.

## featureStretch

Applies the vertical stretching around a waterline (see [unstretchMesh](mesh-manipulation.md#unstretchmesh)) to an `.eMesh` file.

```bash
featureStretch <in.eMesh> <out.eMesh> <compression> <heightOfCompressedRegion> <heightOfTransitionEnd> [-zw <waterline z>]
```

## generateEMesh

Imports a CAD file (e.g. STEP or IGES) with InsightCAD, discretizes its edges and writes them as an `.eMesh` file for `snappyHexMesh`.

```bash
generateEMesh <geometryFile> <out.eMesh> [-tolerance 1e-3]
```

## surfaceBB

Prints the statistics of a surface file, including its bounding box.

```bash
surfaceBB <surfaceFile>
```

## surfaceProjectLine

Projects equally spaced points of a line onto a surface along a direction and prints the hit points as pairs of axial coordinate and radial distance. Used to extract contours of bodies, e.g. hull outlines.

```bash
surfaceProjectLine <surfaceFile> '<start>' '<end>' <nPoints> '<projectionDirection>'
```

Used by the toolkit for geometry evaluation.

## surfaceStretch

Applies the vertical stretching around a waterline (see [unstretchMesh](mesh-manipulation.md#unstretchmesh)) to a surface file.

```bash
surfaceStretch <in.stl> <out.stl> <compression> <heightOfCompressedRegion> <heightOfTransitionEnd> [-zw <waterline z>]
```
