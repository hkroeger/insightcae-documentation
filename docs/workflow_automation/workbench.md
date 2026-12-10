# The Workbench GUI

The `workbench` is the GUI for editing analysis parameters, running analyses, monitoring their progress and reviewing the result sets. Start it from the application menu or from the command line:

```bash
workbench
```

The workbench can have several analyses open at a time. Each one gets its own sub-window, the *analysis form*. The analysis form has three tabs, from left to right: **Input** (parameter editor), **Execution** (progress and log) and **Output** (result viewer). The menus *Parameters*, *Actions*, *Results* and *Tools* always refer to the currently active analysis form.

## Creating a New Analysis

Select *Analysis → New...*. A dialog lists the available analyses, grouped by category. Select the analysis you need and confirm with "Ok".

![Dialog for selecting the type of a new analysis](workbench_new_analysis.png){ width="50%" }

To continue with an existing parameter set instead, select *Analysis → Open...* (or one of the recently opened files listed below it) and choose the `*.ist` file.

## Editing the Input Parameters

On the left of the **Input** tab, a tree view shows all parameters of the analysis. Select a parameter with a mouse click to edit it. The display style of a parameter shows its importance:

- **yellow background**: the parameter has no reasonable default and must be set for every case. The displayed default only shows some functional value, e.g. for speeds or rpms. For parameters like file names, there is no reasonable default at all.
- **normal black text**: the parameter has a reasonable default, with which an analysis can be started. It is still normal to adapt it from case to case.
- **dimmed grey text**: the parameter should normally be left at its default. Only rare special cases need a different value.

Parameter changes can be undone and redone with *Parameters → Undo parameter change* and *Parameters → Redo parameter change*. *Parameters → Merge other parameter set into current...* reads the values of another parameter file into the current set, and *Parameters → Show in XML format...* displays the current set as XML. The *Parameters → Filter* submenu limits the tree to predefined groups of parameters.

![Parameter editing tab of the workbench](workbench_airfoil_parameters.png){ width="100%" }

## 3D Visualization

Many analyses show a 3D preview of the configured case: the geometry, positioned and scaled as set in the parameters, plus other displayable elements such as the computational domain, refinement zones or the background mesh. Which elements are shown depends on the analysis; not every analysis has a preview.

For these analyses, the Input tab has a 3D view to the right of the parameter editor. A **model tree** is docked on the right side of the 3D view, in the tab "Model structure".

The preview is rebuilt automatically after every parameter change. For large geometries this may take a moment; the view is updated when the rebuild is finished.

### Layout

The parameter editor and the 3D view are arranged in a horizontal splitter; drag the handle between them to change their width. A view can be hidden by collapsing its width to zero, which may also happen by accident. To undo this, find the handle of the collapsed view and drag it back to a non-zero width. The splitter layout is saved on exit and restored on the next start.

When a parameter set is saved, the camera position and any background images are saved with it and restored when the file is opened again.

### Navigating the 3D View

The navigation style is set under *Settings → 3D viewer settings...*:

| Action | "Inventor" style | "Touchpad" style |
|---|---|---|
| rotate | drag with the left mouse button | hold Alt and move the mouse |
| pan | drag with the middle mouse button | hold Shift and move the mouse |
| zoom | mouse wheel | mouse wheel, or Page Up / Page Down |

The toolbar above the view offers:

- **Fit all**: zoom to show the whole model,
- **+X, −X, +Y, −Y, +Z, −Z**: look along a coordinate axis,
- **Center rotation on view**: rotate around the centre of the current view,
- **Add Background Image**: place an image (e.g. a drawing or photo) behind the model. The slider next to it fades the background images. The button's menu lets you reorient, show/hide or remove each image,
- **PP/CP**: switch between parallel and perspective projection.

### Selecting Elements

Elements under the mouse pointer are highlighted when you move over them.

- **Left click** selects the element under the pointer. **Shift + left click** adds it to the selection.
- If several elements lie under the pointer, keep the mouse still and press **Space** or **Tab** to cycle through them. The status line shows how many there are and which one is current.
- **Right click** opens the context menu of the selected or highlighted element. It is the same as the menu of that element in the model tree (see below).

The selection in the 3D view and in the model tree is kept in sync: selecting an element in one also selects it in the other.

## Model Tree

The model tree lists everything shown in the 3D view, grouped into sections:

| Section | Content |
|---|---|
| Scalars, Points, Vectors | named values of the model, e.g. reference points or directions |
| Datums | reference geometry such as planes and axes |
| Features | geometric shapes: the imported geometry and the shapes built from the parameters |
| Post Proc | post-processing actions defined by the model |
| Datasets | mesh-like data, e.g. a background mesh or field data |

Entries whose names contain a slash (`/`) are grouped into sub-folders, so larger models stay readable.

The checkbox in front of each entry shows or hides it in the 3D view. Further columns show the colour, opacity and display mode of features, and the displayed field, value range and representation of datasets.

### Context Menu

Right-click an entry (or select several and right-click) to open its context menu. Which commands appear depends on the type of entry.

Every entry:

- *Show* / *Hide*: switch the visibility of the selected entries,
- *Fit all* and *Standard views* (+X ... −Z): the same as in the toolbar,
- *Toggle clip plane (XY)*, *(YZ)*, *(XZ)*: cut the view with a coordinate plane through the origin to look inside the model,
- *Measure*: measure the *Distance between points*, or select vertices, edges or faces,
- *Change background color...*,
- *Show only this*: hide all other entries; *Only this shaded*: draw the others as wireframe; *Reset shading*: undo both.

Features:

- *Shaded* / *Wireframe*: display mode,
- *Set opacity...* and *Set color...*,
- *Export...*: save the shape as a STEP, IGES, BREP or STL file,
- a list of the **parameters** that define this feature. Selecting one opens a small dialog to edit that parameter directly, without looking for it in the parameter tree.

Datums that are planes:

- *Create sketch on this plane...* / *Import sketch on this plane...*

Datasets:

- *Set representation...*: points, wireframe or surface,
- *Auto scale set data range*, or *Manual set data range minimum* / *maximum*: the colour scale of the displayed field.

### Picking Values in the 3D View

Vector parameters that are marked as a point or a direction (see [Parameter Set](index.md#parameter-set)) can be picked in the 3D view. Select the parameter in the parameter tree; its editor then shows a "..." button next to the value. For a point, click it and then click the location on the model. For a direction, it shows an arrow in the 3D view that can be rotated with the mouse. Similarly, `cadsketch` parameters open a sketch editor in the 3D view when they are double-clicked.

## Saving Parameters

Once the parameters are set, save the parameter set with *Parameters → Save parameter set* (Ctrl+S) or *Parameters → Save parameter set as...*.

Parameter sets often reference external files, and they often need to be moved between directories or computers. Two features make this easier:

**File paths are stored relative to the parameter file.**
Even if the editor displays an absolute path, it is made relative to the location of the saved parameter file. Absolute paths can still be entered into a parameter file by hand, but they are made relative when the file is loaded and saved again. If a parameter file is moved together with the files it references, they are found as long as they keep the same relative location, e.g. next to the parameter file or in a subdirectory.

**External files can be embedded into the parameter file.**
This is the preferred option when parameter files are moved to other computers, e.g. for [remote execution](remote-execution.md). On saving, the files are base64-encoded (not compressed) and stored in the XML file. When the analysis runs, they are extracted to a temporary location, by default the system temporary directory. Files with the same name from different directories are extracted to different locations. When the application that triggered the extraction exits, the extracted files are deleted again. This may not happen if the application crashes.

Embedding is switched on with *Parameters → Pack external files into parameter file* or with the corresponding option in the save dialog. Once a parameter file has been saved packed or unpacked, this choice is kept for all following saves.

**Only modified parameters can be saved.**
With *Parameters → Save only modified parameters (differing from defaults)*, the file contains only the parameters that differ from the defaults of the analysis. This keeps parameter files short and readable.

## Running the Analysis

Start the analysis with the "Run" button on the right side of the analysis form or with *Actions → Run Analysis*. Where the analysis runs is set with "Setup..." in the "Execution" area: in a local working directory (a temporary directory if none is selected) or on a remote host (see [Remote Execution](remote-execution.md)).

The form switches to the **Execution** tab. The lower half shows the log messages. Errors in external programs are not always reported correctly, so it is good practice to watch the log for errors and warnings.

While the solver runs, the progress variables are plotted above the log. Their number and meaning depend on the analysis. For OpenFOAM-based analyses, these quantities are taken from the solver output:

- continuity errors
- equation residuals
- forces
- moments
- execution time per time step

![Execution tab of the workbench](workbench_airfoil_run.png){ width="100%" }

## Cancelling a Simulation

To cancel a run, click "Kill" on the right side of the analysis form or select *Actions → Stop Analysis*.

## Viewing the Results

When the run is finished, i.e. the solver has ended and all post-processing steps are done, a result set is created and shown in the **Output** tab.

![Result viewer tab of the workbench](workbench_airfoil_result.png)

Results that were saved earlier can be loaded into the form with *Results → Load results...*.

## Creating a Report

To render the result set into a PDF report, select *Results → Create report...* and enter the name of the PDF file. *Results → Save results as...* saves the result set instead; whether a PDF report or an ISR file is written depends on the extension entered in the file dialog. Report layouts can be managed in *Settings → Manage report templates...*.

Result elements can be left out of the report by applying filters (*Results → Load filter...*, *Results → Save filter...* and *Results → Predefined filter*). See [Applying Filters](result-sets.md#applying-filters-during-rendering).

## Modifying a Parameter and Re-running

To run a variant of an analysis, change the parameter in the **Input** tab, save the parameter set (preferably under a new name and in a new working directory) and start the run again. If the run uses the same working directory as before, OpenFOAM-based analyses may restart from the existing data instead of starting from scratch; see [Restart Behaviour](openfoam-apps.md#restart-behaviour).

## OpenFOAM-based Analyses

For analyses based on OpenFOAM, the analysis form offers extra buttons on its right side:

- "Write now" and "Write+Stop" trigger immediate output of the running solver, optionally followed by a clean stop (see [Controlling Running Cases](openfoam-apps.md#controlling-running-cases)),
- "Clean" removes OpenFOAM case data from the working directory (also *Tools → OpenFOAM → Clean OpenFOAM case...*),
- "ParaView" launches ParaView in the working directory (also *Tools → OpenFOAM → Start ParaView in execution directory*),
- "Shell..." opens a terminal in the working directory, on the remote host if remote execution is selected.

See [OpenFOAM-based Simulation Apps](openfoam-apps.md) for details.
