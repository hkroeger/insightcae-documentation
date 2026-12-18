# Postprocessing Actions

Postprocessing actions export the model or derive information from it. A complete description is given in the [command reference](reference/postprocessing/index.md#postprocessing-actions). The following actions are available:

| Action | Purpose |
|---|---|
| [saveAs](reference/postprocessing/file-export.md#saveas) | export geometry (BREP, STEP, IGES, STL, eMesh) |
| [exportSTL](reference/postprocessing/file-export.md#exportstl) | export triangulated surface with given accuracy |
| [exportEMesh](reference/postprocessing/file-export.md#exportemesh) | export edges as OpenFOAM edge mesh |
| [DXF](reference/postprocessing/drawing-export.md#dxf) | drawing views and sections in DXF format |
| [gmsh](reference/postprocessing/mesh-generation.md#gmsh) | FE mesh generation with Gmsh |
| [gmshExtrusion](reference/postprocessing/mesh-generation.md#gmshextrusion) | extruded mesh from a planar sheet |
| [frame](reference/postprocessing/mesh-generation.md#frame) | beam mesh from bar features |
| [Distance](reference/postprocessing/measurements.md#distance), [Angle](reference/postprocessing/measurements.md#angle), [Diameter](reference/postprocessing/measurements.md#diameter) | measurements |
| [SolidProperties](reference/postprocessing/measurements.md#solidproperties) | mass, CoG, inertia, bounding box |
| [Hydrostatics](reference/postprocessing/measurements.md#hydrostatics) | hydrostatic properties of a floating body |
| [BOM](reference/postprocessing/measurements.md#bom) | bill of materials |
| [CuttingStock](reference/postprocessing/measurements.md#cuttingstock) | optimal cutting of bars from stock lengths |

## Drawing Export

`DXF(<path:outputfile>) << <feature:f> <view_definition> [ <view_definition> ... ];`

The DXF postprocessing action creates a DXF file for further use in drawings. Several views are derived from the feature f. A <view_definition> takes the following form:

```cpp
<identifier:viewname> (
 <vector:p_0>, <vector:n> [, up <vector:e_up>]
  [, section]
  [, poly]
  [, skiphl]
  [, add [l] [r] [t] [b] [k] ]
  )
```

It defines a view on the point vector p_0 with normal direction vector n of the view plane. The upward direction (Y-direction) is aligned with vector e_up.

The keyword "section" toggles whether only the outline is projected or if the view plane creates a section through the geometry.

If keyword "poly" is given, the DXF geometry will be discretized. This is more robust but creates much larger DXF files.

Keyword "skiphl" toggles whether hidden lines are output.

The keyword "add" followed by the key letters l, r, t, b and/or k enables creation of additional projections from the left, right, top, bottom and/or back, respectively.

An example is given below:

```cpp
c: Cylinder(O, 100*EX, 20);

DXF("c.dxf") << c
     top ( O, EX, up EY )
     front ( O, EZ, up EY )
;
```

## Mesh Creation

`gmsh(<path:outputfile>) << <feature:f> <mesh_parameters>;`

Generates a (triangular or tetrahedral) mesh for an FEA analysis of the feature f. Gmsh is used as a meshing backend. The mesh format is determined by the outputfile extension (.med = MED format).

The syntax of the <mesh_parameters> are as follows:

```cpp
L = ( <scalar:Lmax> <scalar:Lmin> )
 [linear]
 [vertexGroups( [ <identifier:group name> = <vertex set> [ @ <scalar:size> ] ... ] )]
 [edgeGroups( [ <identifier:group name> = <edge set> [ @ <scalar:size> ] ... ] )]
 [faceGroups( [ <identifier:group name> = <face set> [ @ <scalar:size> ] ... ] )]
 [volumeGroups( [ <identifier:group name> = <solid set> [ @ <scalar:size> ] ... ] )]
 [vertices( [ <identifier:vertex name> = <vector:location> ... ] )]
 [meshSizes( [ <vector:center>, <scalar:radius>, <scalar:size> ... ] )]
 [screwHeads( ... ) screwBases( ... ) screws( ... )]
 [keepTmpDir]
```

The general mesh size is set by Lmax and Lmin. The optional keyword "linear" switch from quadratic to linear elements. Named groups of vertices, edges, faces and volumes can be created using the keywords "vertexGroups", "edgeGroups", "faceGroups" and "volumeGroups" respectively. Each group definition takes the form "groupname" = "selection set" (see section [Lower dimensional shape selection](shape-selection.md#lower-dimensional-shape-selection) for definition of selection sets). Optionally, a mesh size can be assigned to each defined group by appending an @ sign followed by a scalar value. Local refinement regions are defined by "meshSizes". The remaining options are explained in the [command reference](reference/postprocessing/mesh-generation.md#gmsh).

An example is given below:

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

Result: ISCAD model (left) and resulting mesh (right):

![image](gmsh_example_iscad.png){width="45%"}
![image](gmsh_example_mesh.png){width="45%"}
