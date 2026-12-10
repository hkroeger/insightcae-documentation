# Writing Analyses

An analysis contains the complete procedure of one type of simulation. You can think of it as an app for that simulation type. Engineers often write scripts or macros to speed up their simulation workflows. InsightCAE analyses serve the same purpose, but are meant to cover the whole simulation, including all pre- and post-processing steps.

InsightCAE itself is written in C++. Python wrappers for the relevant classes and functions are generated with SWIG, so analyses can be written in either C++ or Python.

A new analysis reuses the whole infrastructure for parameter editing and result viewing. It only has to:

1. define the layout of its parameter set by returning the default parameter set (a parameter set filled with suitable default values),
2. provide a function that executes the analysis,
3. return a result set from that function.

Analyses can be put into categories. These are used to group the analyses in the "new analysis" dialog of the [workbench](workbench.md#creating-a-new-analysis).

Optionally, an analysis can create a 3D preview of its geometry and other displayable elements. The workbench shows this preview next to the parameter editor. Not every analysis provides one.

## Python Analyses

A Python analysis consists of a single Python script. The InsightCAE functions are imported with:

```python
from Insight.toolkit import *
```

The script defines three functions:

`category()`
:   Returns the category of the analysis as a plain string. Hierarchy levels are separated by slashes.

`defaultParameters()`
:   Returns a `ParameterSet` with the default values of all parameters. Users cannot add or remove parameters, only change their values, so this function defines the layout of the parameter set.

`executeAnalysis(parameters, workdir)`
:   Runs the simulation. It receives the `ParameterSet` with all input parameters and the execution directory as the string `workdir`.

On startup, InsightCAE looks for files named `*.py` in

- `$INSIGHT_GLOBALSHAREDDIRS/python_modules` and
- `$INSIGHT_USERSHAREDDIRS/python_modules`.

Each file found is loaded. Its analysis then becomes available in the workbench and in all other InsightCAE tools.

## C++ Analyses

In C++, a new analysis is derived from the common base class `Analysis` and overrides its virtual functions. It should be put into a dedicated shared library.

On startup, InsightCAE looks for files named `*.module` in

- `$INSIGHT_GLOBALSHAREDDIRS/modules.d` and
- `$INSIGHT_USERSHAREDDIRS/modules.d`.

Each file contains a line `library <FILENAME>`, where `<FILENAME>` is the name of the shared library. All these libraries are loaded, and their analyses become available in the workbench and in all other InsightCAE tools. Use `analyze --list-libraries` to check which libraries were found and loaded.

Parameter sets of C++ analyses are usually written in the Parameter Definition Language (PDL) inside the analysis header. For a guide to building your own add-on library, see the [Developer Guide](../api/insightcae-api.md).
