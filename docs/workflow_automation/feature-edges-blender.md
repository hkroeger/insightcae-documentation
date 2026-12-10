# Extracting Feature Edges with Blender

Feature edges can be extracted automatically from STL geometries, usually by checking the angle between neighbouring triangles. `snappyHexMesh` and InsightCAE's workflows normally do this automatically. It works well for edges between planar surfaces, but fails for rounded edges, such as the leading and trailing edges of propellers and foils. In such cases, the feature edges have to be extracted manually and fed into the meshing process.

This page describes how to extract feature curves with the open-source software [Blender](https://www.blender.org/). The screenshots and menu names are from Blender 2.8x–3.x; newer versions may differ slightly.

1. **Import the geometry.** Select *File → Import → Stl (.stl)*.

    ![Importing an STL file](01_import_stl_1.png){ width="75%" }

2. Select the STL file.

    ![Selecting the STL file](02_import_stl_2.png){ width="75%" }

3. Make sure the object is selected: an orange outline is displayed around it. Objects are selected with a left click.

    ![The imported STL geometry](03_stl_imported.png){ width="75%" }

4. **Switch to Edit Mode**, either with the Tab key or with the mode selector in the upper left corner. Then switch to edge selection mode (the second button to the right of the mode selector).

    ![Edit mode with edge selection](04_edit_mode.png){ width="75%" }

    In this example, a line (a chain of edges) along the left roof rail is selected.

5. <a id="select-first-edge"></a>Zoom to the beginning of the line and select the first edge with a left click.

    ![Selecting the first edge](05_select_first_edge.png){ width="75%" }

6. Zoom to the next location on the feature line and select another edge with Ctrl + left click. The shortest path from the last selected edge to the clicked edge is added to the selection. To follow the edge as precisely as possible, click several intermediate locations. To undo a mistake, press Ctrl+Z.

    ![Selecting the next edge](06_select_second_edge.png){ width="75%" }

7. Repeat the previous step until the end of the feature line is reached.

    ![The complete edge chain](07_select_last_edge.png){ width="75%" }

8. **Create a new object from the selected edges.** Press P (*Mesh → Separate*) and choose "Selection".

    To extract another chain of edges, repeat from [step 5](#select-first-edge).

    ![Separating the selection](08_export_selection.png){ width="75%" }

9. **Switch back to Object Mode**, either with the Tab key or with the mode selector in the upper left corner.

    If several lines were split off into separate objects, join them into one: select them in the outliner (upper right) and press Ctrl+J. The mouse pointer has to be over the 3D viewport for Blender to accept the shortcut.

    ![The extracted edges](09_view_result.png){ width="75%" }

10. **Export the edges into an OBJ file.** Select the object in the outliner with a left click, then open *File → Export → Wavefront (.obj)*.

    ![Exporting to OBJ](10_export_obj.png){ width="75%" }

11. Check the export settings:

    - "Selection Only" is checked; otherwise the surface is exported as well.
    - Under "Transform", "Forward" is set to "Y Forward"; otherwise the geometry is wrongly oriented after export.

    ![OBJ export settings](11_export_setup.png){ width="75%" }

12. The resulting OBJ files can be loaded into ParaView for checking.

    ![The exported edges in ParaView](12_view_paraview.png){ width="75%" }

13. **Convert to eMesh.** The OBJ file is converted into OpenFOAM's eMesh format with the OpenFOAM tool `surfaceFeatureConvert`, which recognizes the file types from their extensions. Load the OpenFOAM environment first if needed (here with the alias `of1806`):

    ```bash
    of1806
    surfaceFeatureConvert roof_rail_feat.obj roof_rail_feat.eMesh
    ```
