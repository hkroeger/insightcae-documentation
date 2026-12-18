# Mesh Manipulation

## correctAxisPoints

Moves all mesh points within a radial tolerance of an axis exactly onto that axis. This repairs axisymmetric meshes with points that are almost on the axis.

```bash
correctAxisPoints '(0 0 0)' '(1 0 0)' <tolerance>
```

## flattenWedges

Projects the points of the two wedge patches of an axisymmetric mesh exactly onto planes through a point, so that they are perfectly flat. The average correction is printed.

```bash
flattenWedges '(0 0 0)' <wedgePatch1> <wedgePatch2>
```

Used by the toolkit.

## refineWallLayerDist

Splits the cells next to a patch in wall-normal direction at given absolute distances from the wall, one after the other.

```bash
refineWallLayerDist <patch> '(0.001 0.002)' [-overwrite] [-useSet <cellSet>]
```

## reorderPatches

**Versions:** OpenFOAM 2.3.x, OpenFOAM+, ESI v1806 and newer

Moves patches to new positions in the boundary list. Patches not listed keep their relative order.

```bash
reorderPatches '(inlet 0 outlet 1)' [-overwrite]
```

## setupRigidBodyMotion

**Versions:** OpenFOAM+, ESI v1806 and newer

Sets the mesh to the current position of the bodies of an [extendedRigidBodyMotion](../fvoptions.md#extendedrigidbodymotion) solver, e.g. after an initial displacement was set in `dynamicMeshDict`, and writes the mesh. Overset meshes with several motion solvers are supported.

```bash
setupRigidBodyMotion [-region <name>]
```

## unstretchMesh

Applies the inverse of the stretching done by [surfaceStretch](surface-tools.md#surfacestretch) and [featureStretch](surface-tools.md#featurestretch) to the mesh points, runs a mesh check and writes the mesh. Together, they allow meshing a geometry that is compressed in vertical direction around a waterline, which gives anisotropic cells near the free surface.

```bash
unstretchMesh <compression> <heightOfCompressedRegion> <heightOfTransitionEnd> [-zw <waterline z>]
```
