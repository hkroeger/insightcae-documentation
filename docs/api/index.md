# Developer Guide

## Structure of the InsightCAE Project

The core of InsightCAE consists of a number of libraries. There is a core library (libtoolkit) which contains the basic functions. Other, optional features are found in a number of other libraries which differ in their build dependencies.

Overview over the component libraries:

-   `toolkit` (depends on VTK, Boost, Armadillo, GSL)

    i.e. depends only on the basic dependencies (including VTK)

    -   `insightcad` (depends on toolkit, OpenCASCADE, DXFlib)

        i.e. depends on the basic features plus CAD kernel

        Provides all the CAD functions but excluding CAD-related GUI classes.

    -   `tookit_remote` (depends on toolkit, Wt)

        Contains classes for remote execution client that require Wt

    -   `tookit_cad` (depends on toolkit, insightcad)

        Contains extensions to basic classes that require CAD (e.g. visualization of block mesh templates) but not GUI-related classes.

    -   `toolkit_gui` (depends on toolkit, toolkit_cad, insightcad, toolkit_remote, Qt)

        Extends all the above with Qt-GUI support.

Since InsightCAE is a toolbox for the creation of custom workflows, it is therefore very natural to use its API in own extensions.

There are different developer perspectives:

1.  Creating extensions (own workflow modules).

    To write own workflow modules, just a plain binary installation of InsightCAE is required. It brings header files for its libraries and a CMake configuration which enables the developer to build his own extensions. It is recommended to create a custom library containing the additions (plug-in). See section [1](#sec:plugins) for a guide.

2.  Modifying and extending the InsightCAE base project itself.

    Since InsightCAE is free and open software, it is perfectly possible to take it and apply extensions or corrections or any other modification or improvement. Please note that silentdynamics GmbH develops InsightCAE primarily with its own applications in mind so there are almost certainly features missing in the API which third party users might need. If you implement something which might be of public interest, please think about sharing it with us and the rest of the community. We are very open to integrate foreign contributions into the project.

    Now, modifying the InsightCAE project requires to build the project from its sources. Please see section [2](#sec:insightcae_dev) for a guide to set up a self-built working copy of the sources.

## Plug-In Development {#sec:plugins}

## InsightCAE Development {#sec:insightcae_dev}

### Dependencies

The InsightCAE toolkit requires a number of dependencies. Not all versions have been tested, of course. The following list contains the major dependencies along with the versions, which are currently utilized in binary packages:

-   boost, <http://www.boost.org>, 1.65.0

-   python, 3.6

-   gsl

-   armadillo

-   OpenCASCADE

-   dxflib

-   Gmsh

-   Qt, 5.

-   Wt

-   OpenFOAM

-   Code_Aster
