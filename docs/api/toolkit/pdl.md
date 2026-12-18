# Defining Parameters (PDL)

The parameters of analyses, case elements and other components are defined in the Parameter Definition Language (PDL). A PDL block is placed in a comment inside the class declaration in the header. During the build, `gen-sets.py` extracts it and the `pdl` generator turns it into a C++ struct (by default `Parameters`) with:

* a static member variable for each parameter,
* `makeDefault()`, which creates the dynamic `ParameterSet` with all default values,
* `get()` and `set()` to transfer values between the struct and a `ParameterSet`,
* `set_<name>()` functions for building parameter structs in code.

The generated header is included at the position of the block:

```cpp
class MyClass
{
public:
#include MYCLASS_PDL_MyClass
/*
PARAMETERSET>>>
...
<<<PARAMETERSET
*/
};
```

`PARAMETERSET>>>` may be followed by the name of the struct (default `Parameters`), or by the class name and the struct name. Lines starting with `//` or `#` are comments. A PDL syntax error (including text that cannot be parsed at the end of a block) stops the build.

## Parameter Definitions

Each parameter is defined by one entry:

```
name = <type> <type-specific arguments> "description" [*necessary] [*expert] [*hidden]
```

The types and their meaning are listed in the user manual under [Parameter Set](../../workflow_automation/index.md#parameter-set). Some examples:

```
L        = double 1.0 "[m] Length of the body"
n        = int 10 "Number of steps" *necessary
model    = selection (laminar kOmegaSST) kOmegaSST "Turbulence model"
dir      = vector (1 0 0) "Flow direction"
geometry = path "body.stl" "Geometry file" *necessary
tol      = double 1e-3 "Geometric tolerance" *expert

mesh = set {
  nlayer = int 3 "Number of prism layers"
  grading = double 1.2 "Layer grading" *expert
} "Mesh settings"
```

The description may span several lines. It is shown in the GUI and in the report and may contain LaTeX markup. By convention, a unit in brackets starts the description, e.g. `"[m] ..."`.

The beginning of a block may contain these statements, in this order:

| Statement | Purpose |
|---|---|
| `skipDefaultParametersMember` | (before the set) do not generate the static function `defaultParameters()` in the enclosing class |
| `inherits Base::Parameters` | include the parameters of the base struct; may be repeated for several bases. See [Inheriting Parameters](#inheriting-parameters) |
| `skipDefaultBase` | (instead of `inherits`) do not derive the struct from the default base `insight::ParametersBase` |
| `description "..."` | description of the parameter set |
| `addTo_makeDefault { ... }` | C++ code, which is executed at the end of `makeDefault()`. The created `ParameterSet` is available as `p` |

A block may end with `createGetter` (or `createGetters`). It adds the accessor `p()` (and, for a class without a base class with parameters, the member `p_` and the functions `getParameters()` and `getInput()`) to the enclosing class. It is used by case elements and other components without a supplemented input data object.

## Parameter Attributes

Each parameter carries three flags, which are set in PDL by appending them after the description. If several are used, they have to appear in the order `*necessary *expert *hidden`.

| Attribute | PDL | C++ | Effect |
|---|---|---|---|
| necessary | `*necessary` | `Parameter::isNecessary()` | The value has to be set by the user, because the default is only a placeholder (e.g. the geometry file). The parameter is highlighted in the parameter editors: yellow background in the workbench, CSS class `ip-necessary` in the web frontend. This is not checked before a run. |
| expert | `*expert` | `Parameter::isExpert()` | Setting for experienced users, which normally keeps its default (e.g. tolerances, numerical tuning). It is shown in light grey in the workbench (CSS class `ip-expert` in the web frontend). Forms based on `IQParameterChildrenForm` (e.g. the wizards) show it only if expert parameters are enabled. |
| hidden | `*hidden` or `= delete` | `Parameter::isHidden()`, `Parameter::setHidden()` | The parameter is not part of the user input. It is not presented in the parameter editors, it is skipped when the parameter set is written to or read from XML (a node in an input file is ignored), `copyMatching` (merging parameter sets) does not change it, and it is no feature in the analysis feature manifests. Its value is always the default, unless it is set programmatically (see [Removing Inherited Parameters](#removing-inherited-parameters)). |

All three flags are kept when a parameter is cloned and when a value is assigned with `Parameter::assignValueFrom()`. The analysis feature manifests record the necessary and expert flags.

Every parameter also has an `order` number (from `hierarchicalData::Element`), which is written to XML. It cannot be set in PDL and is currently used only to sort result elements in reports.

## Inheriting Parameters

With `inherits Base::Parameters`, the generated struct is derived from the base struct, and `makeDefault()` starts from the default parameter set of the base. The default parameter set of a derived struct is built in this order:

1. the default parameter sets of the bases are merged, in the order of the `inherits` statements,
2. the parameters of the block are inserted. A `set` with the name of an inherited set is merged into it: new parameters are added to the inherited set, and parameters of the same name take the new default values,
3. the `= default` and `= delete` statements are applied, in the order of their appearance,
4. the code of `addTo_makeDefault` is executed. It may override everything before.

The statements `= default` and `= delete` (described below) modify single inherited parameters. They are allowed only in a set that has `inherits`, and only for inherited parameters; using them on a parameter, which is defined in the same block, is an error. The path is relative to the set and may address parameters in inherited subsets, e.g. `mesh/nlayer`. It must not lead through arrays or selectable subsets.

## Changing Inherited Default Values

A derived parameter set can change the default value of an inherited parameter with `= default`, without writing C++ code in `addTo_makeDefault`:

```
inherits ShipBase::Parameters

run/potentialinit = default true
run/np = default 8
geometry/dir = default (0 1 0)
mesh/s = default double 0.5   // optionally with the type
```

The path is relative to the parameter set. Without a type, the value is a single word, a quoted string or a parenthesized vector. It is converted when the default parameter set is created (`Parameter::setValueFromString`): booleans (`true`/`false`, `yes`/`no`, `on`/`off`), selection keys, numbers, strings, paths and vectors. An invalid value (e.g. an unknown selection key) throws an exception with the valid alternatives. For other parameter types, give the value with its type in the regular parameter syntax; only the value is assigned, the description and attributes of the inherited parameter are kept.

The statements are applied after the parameters of the set are inserted and **before** the code of `addTo_makeDefault`, so `addTo_makeDefault` can still override them (see [Inheriting Parameters](#inheriting-parameters)).

## Removing Inherited Parameters

Sometimes a derived analysis must not expose a parameter of its base class, for example because the derived analysis computes it. In the PDL of the derived parameter set, such a parameter is removed from the user input with `= delete`:

```
inherits ShipBase::Parameters

mesh/nlayer = delete             // keeps the default value of the base class
mesh/tlayer = delete double 0.4  // set to a constant value
```

The path is relative to the parameter set. The constant uses the regular parameter syntax, and the description may be omitted. Only the value is assigned, so its type has to match the inherited parameter.

The parameter remains in the parameter set, because the base class still reads it, but it gets the *hidden* attribute (see [Parameter Attributes](#parameter-attributes)):

* it is not presented in the parameter editors (workbench, web frontend),
* it is not written to XML, and a node in an input file is ignored (older files that still contain the parameter can be loaded),
* `copyMatching` (merging parameter sets) does not change it and reports it as ignored,
* it is not a feature in the analysis feature manifests.

Unlike `*hidden` on a parameter definition, `= delete` hides a parameter only in the derived parameter set; the base class still presents it.

Its value is therefore always the base default or the constant, unless a derived class sets it. Usually the derived SID decides the value. The base SID constructor reads the parameters before the body of the derived constructor runs. So the derived SID modifies the parameters in its initializer list, while they are passed down, with `ParameterSetInput::forward<Parameters>(modify)`:

```cpp
MyShip::supplementedInputData::supplementedInputData(
    ParameterSetInput ip, const boost::filesystem::path& workDir, ActionProgress& ap )
: supplementedInputDataDerived<Parameters, ShipBase::supplementedInputData>(
    ip.forward<Parameters>(
      [](Parameters& p) { p.mesh.nlayer = 2*p.mesh.lmin; } ),
    workDir, ap )
{}
```

`forward` applies the function to the `Parameters` struct. If the source parameter set is available, it also updates a copy of the set, so that `p()` and `parameters()` stay consistent; the SID keeps this copy alive. Modifying a parameter that is not hidden issues a warning. The same works for every class that takes a `ParameterSetInput`, e.g. case elements.
