# Graphical Editor ISCAD

ISCAD is a graphical editor for InsightCAD scripts. It consists of a text editor for editing the script contents and a 3D view and some other elements for inspecting the resulting model. A screenshot is shown in the figure below.

The model script is entered into the text editor widget right of the 3D display. Once a script shall be evaluated, it can be parsed by clicking in the button "Rebuild" or pressing Ctrl+Return. With Ctrl+Shift+Return, the model is rebuilt only up to the cursor position.

After parsing the model, the following results are displayed:

-   A list of all created feature symbols in the "Model Steps" list box. If the check box is checked, the 3D geometry is displayed in the 3D view.

-   The values of all scalars and vectors in the "Variables" list box.

    For each vector variable, a check box is displayed. If it is checked, the vector is interpreted as a point location and the point is shown in the 3D display window.

-   All defined datums are listed in the "Datums" list box. Again, the check box controls, whether the datum is displayed in the 3D view.

![image](screenshot_iscad.png){width="100%"}

The editor contains a chat assistant, which creates and changes the script on request using a language model. It is described in [Chat Assistant](iscad-assistant.md).

## Menu Functions and Shortcuts

| Menu entry | Shortcut | Function |
|---|---|---|
| Model → Rebuild model | Ctrl+Return | parse and rebuild the whole model |
| Model → Rebuild model up to cursor | Ctrl+Shift+Return | rebuild only the script part before the cursor |
| Model → Insert feature... | Ctrl+F | dialog with all feature commands and their documentation; inserts the selected command |
| Model → Insert imported STEP, IGES, BREP... | Ctrl+M | inserts an `import` command for a selected file |
| Model → Insert model from library... | Ctrl+L | inserts a `loadmodel` command for a model from the library |
| Model → Inspect model symbols... | Ctrl+I | shows the properties (values, points, datums, subshapes) of the features |
| Model → Insert comment: new section... | Alt+S | inserts a section comment |
| Model → Insert drawing... | Alt+D | creates a `DXF` drawing export with interactively defined views |
| Model → Clear cache | | discards cached geometry |
| View → Fit all | Ctrl+A | fit the model into the 3D view |
| View → Standard views | Ctrl+X/Y/Z, Ctrl+Shift+X/Y/Z | view along +X/+Y/+Z or −X/−Y/−Z |
| View → Clip at datum plane | | clip the display at a datum plane |
| Measure → Measure point coordinates | Ctrl+P | pick a point and show its coordinates |
| Measure → Distance between points | Ctrl+D | pick two points and insert a `Distance` measurement |
| Measure → Curve diameter and center point | | pick a circular edge and measure it |
| Selection → Select vertices/edges/faces/solids | | interactively pick entities in the 3D view and create a selection |
| Editor → Increase/Decrease font size | Ctrl+Plus, Ctrl+Minus | change editor font size |

## 3D Graphics Display

### View Manipulation

-   Dragging: Shift + mouse move

-   Scaling: Ctrl + horizontal mouse move

-   Rotating: Alt + mouse move

### Model Navigation

When hoovering the mouse pointer over a displayed feature in the 3D geometry window, it is highlighted. The highlighted feature is the one, which would be selected during subsequent mouse clicks.

When the left mouse button is pressed, the highlighted feature is selected and all its contained reference points are displayed.

When the right mouse button is pressed, a context menu for the selected feature is displayed.

![image](screen_iscad_contextmenu_3d.png){width="33%"}

The context menu provides these functions:

-   The first entry is the feature name. When it is selected, the definition in the script editor is highlighted and the cursor jumps to it.

-   "Insert name": inserts the name of the feature symbol at the cursor location

-   "Export\...": Export the feature geometry to a file (BREP, STP, IGES, STL)

-   "Move/rotate\...": moves a named feature interactively. A triad appears at the centre of the feature's bounding box:
    drag an arrow to translate along its axis, drag a circle to rotate about the circle's axis.
    The feature follows the drag as a preview.
    The rotation angle of a drag snaps to multiples of 15° and 22.5° (i.e. 15, 22.5, 30, 45, 60, 67.5, 90, ... deg) within ±2°; the current angle is shown in the status line.
    Hold Shift while dragging for free rotation.
    Press Enter to accept, or Esc / right mouse button to cancel.
    On acceptance, the feature definition in the script is wrapped into `Transform(<expression>, <translation>, <rotation>)`,
    e.g. `b: Transform(Box(O, EX, EY, EZ), [1, 0, 0], [0, 0, 1]*30*deg);`.
    If the definition already is such a `Transform(...)` call without scaling, its translation and rotation are updated instead of adding another one.
    This is only possible for features, which are defined in the edited script itself (not in included files or submodels).

### Picking Vertices, Edges, Faces and Solids

With "Selection → Select vertices/edges/faces/solids", entities of one feature are picked with the left mouse button. The right mouse button finishes the selection and opens a list of selection expressions, which select exactly the picked entities. Each expression has been parsed and checked against the current model.

The expressions are sorted by their robustness against changes of the model: the first ones use rule terms, which stay valid when the topology changes (e.g. when other features are added), such as

-   named subshape sets of the feature: `E?faces frontFace`
-   surface or curve type and orientation: `B?faces(normal.z > 0.999)`, `B?edges(isLine && angleMag(end-start, [0, 0, 1]) < 0.001)`
-   extremal values: `B?faces(maximal(CoG.z))`, `B?faces(isCylinder)?faces(minimal(CoG.x))`
-   script variables: `B?faces(cylRadius ~ r2 {1e-05})`
-   faces of edges: `B?edges(isPartOfFace(B?faces(normal.z > 0.999)))`
-   subshapes of the features, from which the feature was built: `B?faces(isCylinder && isCoincident(H1?allfaces))`

Thresholds (`CoG.z > 0.8`) and point locations (`dist(CoG, [1, 0, 1]) < 0.5`) are used only, if nothing better is found. The last entry selects by subshape IDs (`B?fid=(7)`), which change with every topological change of the model.

The chosen expression is inserted into the notepad.

## Text Editor

When script code is entered into the text editor window, it is parsed in the background. Once this has been done successfully, some extensions of the context menu is available:

-   Context menu on "Sketch" command:

    ![image](screenshot_iscad_context_sketch.png){width="33%"}

    When selecting the "Edit Sketch\..." entry, FreeCAD is launched and the sketch editor opened. If the FreeCAD-file or sketch inside it is not yet existing, they are created.

-   Context menu on "loadmodel" command:

    ![image](screenshot_iscad_context_loadmodel.png){width="33%"}

    When selecting the "Edit Model\..." entry, another instance of iscad is launched with the specified model script loaded.
