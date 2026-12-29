# Submodels and Subassemblies

It is possible to load another model into the current one by the "loadmodel" command (see the [command reference](reference/import.md#loadmodel)). In this case, the loaded model represents a subassembly, i.e. a compound of features. Since not all defined geometry objects in the submodel may represent assembly components, marking of components is supported by the feature definition syntax and needs to be utilized properly in the definition script of the submodel. Also, when loading models (subassemblies), parameters can be passed to the submodel. These can be scalars, vectors, datums or features.

Instead of loading a model from a separate file, a submodel can also be written directly inside the script, enclosed in curly braces ("in-situ submodel"):

```cpp
L = 100;

part: {
  w ?= 10;
  b: Box(O, L*EX, w*EY, w*EZ);
};
```

All symbols of the enclosing model are visible inside the submodel. As for a loaded model, only the features defined with ":" become components of the resulting compound, and all symbols defined inside are accessible from the result (e.g. `part.b`, `part$w`). In-situ submodels are also used as loop bodies in the [`for`](reference/import.md#for) command.

## Interfaces

Parts, which are meant to be exchangeable (e.g. screws of different standards), should provide the same symbols, so that a model using them does not need to be changed when another part is loaded. Such a set of symbols can be declared as an *interface*:

```cpp
@interface Fastener 'a screw or bolt'
{
  D: parameter scalar 'nominal diameter';
  mount: frame 'head contact, normal along the screw axis';
  body: component;
  throughhole: tool 'cutting tool for a clearance hole';
  headhole: tool optional;
}
```

A model declares, that it provides the items of an interface, by `@implements`:

```cpp
@implements Fastener;

D ?= 8;
mount = SPlane(O, EX, EY);
body: Cylinder(O, ax 20*EX, D);
throughhole = Cylinder(O, ax 20*EX, 1.1*D);
```

After the script has been parsed, it is checked, that every item of the interface is defined with the required kind. The reference types of datums (`frame`, `datum axis` etc.) are checked, when the model is built as part of another model (by `loadmodel` or as in-situ submodel). Otherwise, the parser reports an error at the `@implements` statement and lists all missing or mismatching items. Several interfaces can be given at once (`@implements Fastener, Labelled;`). Since the check is performed whenever the script is parsed, a model loaded with `loadmodel` is checked as well.

The item kinds are:

| Kind | Required definition |
|---|---|
| `scalar` | scalar symbol |
| `vector` | point or direction symbol |
| `function` | 1D function |
| `datum` [`point`\|`axis`\|`plane`] | datum, optionally providing the given reference type |
| `frame` | datum, which defines a coordinate system (a datum plane, e.g. `SPlane(origin, normal, up direction)`) |
| `component` | feature defined with ":" (part of the compound of the model) |
| `tool` | feature defined with "=" (hidden geometry, e.g. for cutting a matching hole) |
| `feature` | any feature |
| `vertices`, `edges`, `faces`, `solids` | selection of the respective type |

Modifiers:

* `parameter`: the symbol has to be defined with "?=", so that its value can be set from outside (as argument of `loadmodel`).
* `optional`: the symbol need not be defined. If it is, it has to be of the given kind.

An optional string at the end of an item describes its purpose. It is included in the error messages.

An interface can extend other interfaces and then comprises all their items:

```cpp
@interface Screw extends Fastener { P: scalar 'thread pitch'; }
```

Interfaces are looked up first among the definitions in the script (including the enclosing script of an in-situ submodel) and then in the file `<name>.iscadif`, which is searched in the same locations as model files of `loadmodel`. Such a file contains only `@interface` definitions and can refer to interfaces in other files.

In-situ submodels may implement interfaces, too. The symbols of the enclosing model, which are visible inside the submodel, do not count as items of the submodel.

### Requiring an interface

A model, which uses a part, can require that the part implements an interface by appending `implements <name>` to the feature expression:

```cpp
s = loadmodel(ScrewDINHexa, Dn=8) implements Screw;
plate: Box(O, 50*EX, 50*EY, -10*EZ) - s.throughhole;
```

When `s` is built, it is checked that the loaded model declares `@implements Screw` (or an interface, which extends `Screw`). Otherwise, an error is raised. The feature itself is passed on unchanged, so all its subshapes and datums remain accessible (`s.throughhole`, `s%mount`).

A part is positioned by its frames with [`Mount`](reference/transformations.md#mount), e.g. `Mount(s, s%mount, top)`. Transformations (`Mount`, `Place`, `<<` etc.) and other features, which take over all subshapes and datums of a feature, also take over its interfaces, so that e.g. `Place(s, p0, ex, ez) implements Screw` is valid.

### Interfaces of the model library

The models of the ISCAD library implement the following interfaces (files `<name>.iscadif` in the library directory):

| Interface | Items | Implemented by |
|---|---|---|
| `Mountable` | `mount` (frame) | all of the following |
| `Screw` | `Dn`, `L` (parameters), `axis`, `screw` (component), tools `throughhole`, `blindhole` (tapped hole), `headhole` (counterbore/countersink) | `ScrewDINHexa`, `ScrewDINImbus`, `ScrewDINImbus_LowHead`, `ScrewDINCountersunk`, `ScrewDIN464Knurled`, `ScrewDIN7972Sheetmetal`, `ScrewDIN7981Sheetmetal` |
| `Nut` | `Dn` (parameter), `axis`, `nut` (component), tools `headhole`, `embedhole` | `NutDINHexa` |
| `Washer` | `Dn` (parameter), `axis`, `top` (frame), `washer` (component) | `washer` |
| `CableTerminal` | `A` (parameter, conductor cross section), `wire_attach` (frame), `body` (component) | |
| `CableLug` (extends `CableTerminal`) | `screw_mount` (frame), tool `bolthole` | `CableLugDIN46235` |

All mounting frames follow the same convention: the origin lies in the contact face and the normal is the outward normal of the surface, onto which the part is mounted. A part is therefore placed onto a frame `f` on the surface of another part, whose normal points out of that part, simply by `Mount(p, p%mount, f)`. Frames of the parts themselves follow this convention, too (e.g. `top` of a washer, `screw_mount` of a cable lug), so that parts can be stacked:

```cpp
top = SPlane([20,20,0], EZ, EY);          # top face of the plate
bottom = SPlane([20,20,-10], -EZ, EY);    # bottom face of the plate

w0 = loadmodel(washer, Dn=8) implements Washer;
w = Mount(w0, w0%mount, top);
s0 = loadmodel(ScrewDINHexa, Dn=8, L=30) implements Screw;
s = Mount(s0, s0%mount, w%top);
n0 = loadmodel(NutDINHexa, Dn=8) implements Nut;
n = Mount(n0, n0%mount, bottom);

plate: Box(O, 60*EX, 40*EY, -10*EZ) - s.throughhole;
screw: s.screw;
washer: w.washer;
nut: n.nut;
```

The previous names of the tools of the sheet metal screws (`through_hole`, `tap_hole`, `head_hole`) are still available.
