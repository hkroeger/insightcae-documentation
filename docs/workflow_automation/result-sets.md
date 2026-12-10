# Working with Result Sets

Every analysis produces a result set: a hierarchical collection of result elements, for example

- plain values (scalars or vectors),
- matrices,
- charts,
- images,
- files,
- tables.

Result sets can be

1. saved to a file (extension `*.isr`),
2. viewed: a viewer is embedded in the workbench (**Output** tab), and a standalone viewer is the program `isResultTool`,
3. rendered into a PDF report,
4. compared with each other, or partially extracted, using `isResultTool` on the command line.

## Rendering a Result Set

### From the Workbench

The Output tab of the workbench shows the result set of the current analysis. Select *Results → Create report...* to render it into a PDF, or *Results → Save results as...* to save it. Whether a PDF report or an ISR file is written depends on the extension entered in the file dialog.

### With isResultTool

A report can also be rendered from an ISR file on disk with `isResultTool`. Start the program, select *Results → Load...* and choose the ISR file. The result elements are then shown in the tree view on the upper left of the window (b in the figure below). To render them into a PDF, select *Results → Render...* and enter the path of the output PDF file. *Results → Render only selected elements...* renders only the elements selected in the tree. Some elements can be left out of the report by [applying filters](#applying-filters-during-rendering).

![Main window of `isResultTool`: a) bottom left: filters applied to the loaded result set, b) top left: contents of the loaded result set (with the filters applied), c) right: details of the result element selected in the tree view.](InsightCAE_Result_Set_Viewer.png){ width="100%" }

Without the GUI, a saved result set is rendered with

```bash
isResultTool --render savedResultset.isr
```

## Applying Filters During Rendering

Filters render a report with some result elements left out. A filter is a path-like text giving the location of a result element in the result set hierarchy, similar to [parameter paths](index.md#parameter-paths). Every result element whose path matches one of the filter expressions is excluded.

The current filter expressions are listed under "Excluded Result Elements" in the bottom left of the result viewer (a in the figure above). The contents tree above it (b) shows the result set with all filters applied.

To add filter expressions, click "Add...". Type the paths of the result elements to exclude into the text field, one per line, or click "..." to pick them from the full contents of the result set.

By default, the text must match the path of the result element exactly. To use a regular expression instead (see the [Python `re` syntax](https://docs.python.org/3/library/re.html#regular-expression-syntax) for an introduction), change the selection below the input field to "regular expression".

A set of filter expressions can be saved to a file with *Results → Save filter...* and loaded again with *Results → Load filter...*. In the workbench, *Results → Predefined filter* offers filters that are supplied with the analysis.

When a report is rendered or an ISR file is saved, the file dialog has a "Save filtered result set" switch at the bottom. It is checked by default. If it is unchecked, the filters are ignored, and the full result set is rendered or saved.

## Comparing and Extracting Results

`isResultTool` can also process one or more result sets on the command line. The main options are:

| Option | Description |
|---|---|
| `-l`, `--list` | list the contents of the result file |
| `-d`, `--display` | open each result file in its own viewer window |
| `--saveAs FILE` | save the loaded result set to `FILE` |
| `--render` | render into a PDF |
| `--renderchart PATH` | render a chart into a bitmap file; `PATH` is a path or a regular expression |
| `--comparescalar PATHS` | compare scalar values across the loaded result sets |
| `--compareplot PATH:CURVE` | compare a curve of a chart across the loaded result sets |
| `--compose FILE:ELEMENTS` | create a new result set from selected elements of the loaded ones |
| `--add-curve ...` | add a curve from a text file (e.g. reference data) to a chart |

Run `isResultTool --help` for the full list and the exact syntax of each option.
