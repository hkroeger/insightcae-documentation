# Features

A very simple example is given below. It consists of two primitive features (cylinder) and a boolean operation (subtraction).

```cpp
tool = Cylinder(-10*EY, 10*EY, 3);

pierced_cylinder:
Cylinder(O, 20*EX, 10, centered)
-
tool;
```

Geometry symbols can be defined by a "=" or a ":" operator. The difference comes from a possible use of the model as a subassembly later on. Since usually not all defined features in a model are assembly components but some are only intermediate modeling steps, there are these two syntaxes for defining a feature with a subtle difference: "<identifier> = <expression>;" defines an intermediate feature while "<identifier>: <expression>;" does the same geometry operation but marks the result as being an assembly component. In the above example, only the feature "pierced_cylinder" is marked as a component. Thus if the above example would be loaded as a subassembly, only the "pierced_cylinder" will be shown and included in e.g. mass calculations.

| InsightCAD script | Description |
|---|---|
| `<feature:a> - <feature:b>` | Boolean subtract of feature b from feature a |
| `<feature:a> \| <feature:b>` | Boolean unite of feature a and feature b |
| `<feature:a> & <feature:b>` | Boolean intersection of feature a and feature b |
| `<feature> & <datum:plane>` | Section of feature with a datum plane |
| `<feature> << <vector:delta>` | Copy of feature, translated by vector delta |
| `<feature> * <scalar:s>` | Copy of feature, scaled by s (relative to global origin O) |
| `<feature>.<identifier:subfeatname>` | Access of subfeature |
| `*<selection>` | New feature from a vertex, edge, face or solid selection (same as `asModel`) |
| `{ <model script> }` | In-situ submodel (see [Submodels](../submodels.md#submodels-and-subassemblies)) |

**Table:** Feature operations in ISCAD scripts
{#tab:iscad_featureOps}

The binding of the operators is (from strong to weak): subfeature access `.`, translation `<<`, scaling `*`, then union `|` and intersection `&`, and finally subtraction `-`. Use parentheses to enforce a different order.

## Accessing Feature Properties

Features provide named values, which can be accessed with the following operators:

| Operator | Result | Example |
|---|---|---|
| `<feature>$<identifier>` | scalar value | `b$L1` |
| `<feature>@<identifier>` | point | `c@p1` |
| `<feature>!<identifier>` | vector (direction) | `c!axis` |
| `<feature>%<identifier>` | datum | `sub%midplane` |
| `<feature>.<identifier>` | subfeature (subshape) | `bar.xsec` |
| `<feature>?<entity> <identifier>` | named selection, e.g. `res?faces inlet` | |

The properties which are available depend on the feature command. For example, a `Cylinder` provides the points `p0`, `p1`, the vector `axis` and the value `Da`. For loaded and in-situ submodels, all symbols defined in the submodel are available. The properties of a feature can be inspected in the ISCAD editor (*Model → Inspect model symbols...*, Ctrl+I).

## Feature Properties

Some properties of a feature can be set after its definition by the `->` operator:

```cpp
<feature identifier> -> density = <scalar>;
<feature identifier> -> areaWeight = <scalar>;
<feature identifier> -> visresolution = <scalar>;
<feature identifier> -> BOMDescription = '<text>' [ ( '<text>' ) ];
```

| Property | Description |
|---|---|
| `density` | density of the material, used for mass and center of gravity computations |
| `areaWeight` | weight per unit area, for surface features (e.g. sheets) |
| `visresolution` | absolute resolution of the tessellation for display |
| `BOMDescription` | description of the part in a bill of materials (see [BOM](../reference/postprocessing/measurements.md#bom)) |

Example:

```cpp
plate: Box(O, 100*EX, 50*EY, 5*EZ);
plate -> density = 7.85e-6; # kg/mm^3
```
