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
