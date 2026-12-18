# InsightCAD — Script-Based CAD

## Introduction

InsightCAD is a script-based tool for creating three-dimensional geometry models. All geometric operations are based on the OpenCASCADE geometry kernel. It uses the boundary representation approach (BREP) for treating the geometry. Thus it is possible to import and export the common exchange formats IGES and STEP.

Although the primary intention of InsightCAD is creation of fully parameterized CAD models for systematic numerical simulations, it can also be used for mechanical design purposes. It therefore provides the possibility to export projections and sections of the created models in DXF format for use in drawings. Additionally, there is support for a library of parametric standard parts.

This page describes the script language and the graphical editor. The complete list of feature commands and postprocessing actions is given in the [command reference](reference/index.md).

## Basic Concept

The basic entity in InsightCAD is a "model". A model is described by a script and stored in an ASCII script file (extension ".iscad"). Inside a model script, symbols are defined, which can represent the following data types:

-   Scalars

-   Vectors

-   Datum objects (points, axes, planes)

-   3D geometry objects (features)

-   Selections of vertices, edges, faces or solids of 3D geometry objects

There is no explicit type declaration: the data type of each symbol is deduced from the defining expression.

Beyond their geometry representation, geometry feature objects are containers for scalar, vector, datum and feature objects. These symbols can be accessed in the model script but are read-only (see [Accessing feature properties](symbols/features.md#accessing-feature-properties)).

In a model script, postprocessing actions can be used in addition to the symbol definitions. These can be e.g. file export, drawing export or others.

#### General CAD Model Script Syntax

A model script is a sequence of symbol definitions and postprocessing actions, which may be mixed in any order. Each symbol has to be defined before it is used.

```cpp
[cost <number>;]

<identifier> [ = | ?= | : ] <expression> [ '<description>' ];
...
<feature identifier> -> <property> = <value>;
...
@description '<text>' [ ( '<text>' ) ];
...
<postprocessing action>;
...

[@doc
  <documentation statement or postprocessing action>;
  ...
]
```

-   The optional `cost` statement at the very beginning assigns a cost value to the model. The total cost is reported after the model has been built.
-   Feature definitions can be followed by a description string in single quotes, e.g. `plate: Box(O, 100*EX, 50*EY, 5*EZ) 'base plate';`. The description is a comment only; it is currently not evaluated.
-   `@description` sets a description of the whole model, which is used e.g. when the model is loaded as a part into an assembly and a bill of materials is created. The optional second text in parentheses can hold additional details. A description text can contain printf-style placeholders, which are filled with scalar values listed after it, separated by `%`: `@description 'Screw M%g x %g' % d % L;`
-   Property assignments with `->` are described in [Feature properties](symbols/features.md#feature-properties).
-   After the keyword `@doc`, [documentation statements](reference/doc-statements.md#documentation-statements) can follow. It has to be the last section of the script.

Former versions required the postprocessing actions to be placed in a section at the end of the script, started by the keyword "@post". This keyword is deprecated: it is still accepted, but ignored and a warning is issued.

Comments are lines starting with "#" or text regions enclosed by "/\*" and "\*/" (C-style).

Command names (feature commands, functions, postprocessing actions) are reserved and cannot be used as symbol names.
