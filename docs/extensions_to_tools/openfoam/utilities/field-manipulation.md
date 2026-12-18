# Field Manipulation and Mapping

## convertPressure

Converts a pressure field between kinematic and static pressure, depending on the dimensions of the source field: kinematic = (p − p0)/ρ, static = p·ρ + p0 (optionally clipped). Both fields must exist; the target is overwritten.

```bash
convertPressure <fromField> <toField> <p0> <rho> [-pclip <min>] [-pclip_upper <max>] [-from_dim '<dimensions>']
```

## expandBoundaryData

**Versions:** ESI v1806 and newer

Interpolates the data in `constant/boundaryData/<patch>/` (points and time directories, as used by `timeVaryingMappedFixedValue`) onto the faces of the patch at a given time, and writes it as the patch values of the field in the current time directory.

```bash
expandBoundaryData <field> <patch> <time>
```

## fixInvalidValues

Repairs cells in which mapping failed. Cells whose indicator field is below a threshold are filled with the average of their valid neighbours, repeatedly until all are filled. This is applied to the indicator and to all listed fields. Optionally, the fields are smoothed afterwards.

```bash
fixInvalidValues <indicatorField> '(U p k)' [-threshold <value>] [-smooth <nIter>]
```

## mapFieldsVTK

Maps data from a legacy VTK file onto the mesh: every field in the current time directory for which the VTK file contains a point array of the same name and size is overwritten where the cell centres lie inside the VTK dataset.

```bash
mapFieldsVTK <file.vtk> [-fieldMatching '((U velocity) (p pressure))'] [-createScalarFields '(T)']
```

`-fieldMatching` maps target fields to differently named VTK arrays; `-createScalarFields` creates empty scalar fields first, so that they can be filled.

## rotateFields

Rotates all volume and surface fields of the current time directory. The mesh is not changed.

```bash
rotateFields -rotate '((1 0 0) (0 1 0))'
rotateFields -rollPitchYaw '(0 0 90)'
```

## scaleField

Modifies a field in place: scale, add a constant, then clip from below and above.

```bash
scaleField <field> [-scale <factor>] [-add <value>] [-enforceLowerBound <value>] [-enforceUpperBound <value>]
```

## smoothPressureField

Writes a copy `<p>_smooth` of the pressure field, whose values on the selected patches are smoothed by area-weighted averaging over neighbouring faces. The resulting patch force is printed after each iteration.

```bash
smoothPressureField '(hull.*)' [-pName p] [-nIter 10]
```

## stripFieldValues

**Versions:** ESI v1806 and newer

Replaces the internal field and all patch values in the field files of a time directory by their arithmetic mean (`uniform`). This makes huge field files small, e.g. to keep a template case.

```bash
stripFieldValues <time> [-fields '(U p)']
```
