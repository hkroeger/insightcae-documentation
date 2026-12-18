# Computing Supplemented Input Data (SID)

A *supplemented input data* (SID) object holds the quantities that an analysis derives from its parameters before the actual run, e.g. geometry bounding boxes, domain sizes, cell counts or CAD features. It is a class named `supplementedInputData` inside the analysis class, derived from `supplementedInputDataDerived<Parameters>` (`base/supplementedinputdata.h`).

The derived quantities are not computed eagerly in the SID constructor. Instead, each one is declared as a deferred computation. This has three advantages:

* **Parallelism:** expensive, independent steps (loading several geometry files, building CAD features) run concurrently.
* **Error isolation:** an error affects only the failing quantity and the quantities depending on it. All other quantities remain available, e.g. for the parameter visualization in the GUI.
* **Non-blocking access:** a consumer (like the GUI visualizer) waits only for the quantities it actually needs.

The building blocks are `Supplemented<T>` and `deferred()`.

## Overview of the Types

| Type / function | Meaning |
|---|---|
| `deferred(name, f)` | called in the SID constructor; registers the function `f` as a deferred computation and returns a `Supplemented<T>` handle. `T` is the return type of `f`. |
| `Supplemented<T>` | handle to a deferred quantity of type `T`. Used as SID member in place of a plain `T` member. |
| `SupplementedQuantity<T>` | the computation itself (state, stored value or error). Normally not used directly. |
| `SupplementedQuantityError` | thrown on access to a quantity whose computation failed. Refers to the quantity in which the error originally occurred. |

The headers are `base/supplementedinputdata.h` and `base/supplementedquantity.h`.

## Defining Deferred Quantities

The members are declared as `Supplemented<T>` and assigned in the constructor using `deferred()`. The constructor only defines *how* each value is computed; nothing is computed there. Example from `src/modules/generic/internalpressureloss_supplementedinputdata.cpp`:

```cpp
// header: members of InternalPressureLossBase::supplementedInputData
Supplemented<BoundingBox> bb_;
Supplemented<arma::mat> L_;
Supplemented<int> nx_, ny_, nz_;
```

```cpp
// constructor
std::vector<Supplemented<arma::mat> > geomBBs;  // one per geometry file
for (auto &w: p().geometry)
{
    const auto label=w.first;
    geomBBs.push_back(deferred("geometry/"+label, [this,label]() -> arma::mat
    {
        auto file = p().geometry.at(label).file;
        if (file->isValid())
            return file->geometry()->modelBndBox();
        return arma::mat();
    }));
}

bb_ = deferred("bounding box", [geomBBs]()   // waits for all geometry files
{
    BoundingBox bb;
    for (const auto& tbb: geomBBs)
        if (tbb->n_elem>0) bb.extend(tbb);
    return bb;
});

L_ = deferred("model size", [this]() -> arma::mat
{
    arma::mat L=bb_->col(1)-bb_->col(0);
    if (L(0)<1e-12)
        throw insight::Exception("model size in x direction is zero!");
    // ...
    return L;
});

nx_=deferred("nx", [this]() { return std::max(1, int(ceil(L_(0)/p().mesh.size))); });
```

Here, the bounding boxes of the geometry files are computed in parallel. `bb_` captures the vector of handles by value (handles are cheap shared-pointer copies). `nx_`, `ny_` and `nz_` are independent of each other and all depend on `L_`.

Notes on `deferred()`:

* The function takes either no arguments or an `ActionProgress&`, if it wants to report progress:
  ```cpp
  geometry_ = deferred("geometry", [this](ActionProgress& ap) { ...; return g; } );
  ```
* The type of the quantity is the return type of the function and has to match the type of the `Supplemented<T>` member exactly. Specify the return type explicitly (e.g. `-> arma::mat`) if the expression would otherwise yield an expression template or a different type.
* The name labels the progress output, the warnings and the error messages of the quantity.
* Values which are known immediately can be assigned directly: `Supplemented<T>` is constructible from a plain `T`.

## Accessing Values

Accessing a value means: compute it now, or wait for it. If the quantity is still pending, the accessing thread computes it itself. If another thread is computing it, the accessing thread blocks until that computation has finished. Each computation is executed at most once.

Dependencies therefore resolve themselves and are never declared explicitly: deferred functions simply read other `Supplemented` members.

`Supplemented<T>` is designed such that existing code that read plain members keeps compiling:

* implicit conversion to `const T&` (e.g. arithmetic: `2.*sp().L_`), and `get()`
* `operator*` and `operator->`: the value itself or, if `T` is a `std::shared_ptr`, the pointee (so `*sp().blocking` or `sp().feature_->...` keep their meaning)
* forwarded `operator()`, e.g. element access of matrices: `sp().L_(0)`
* `begin()`/`end()` for range-based for loops over containers

The state can be queried without throwing:

| Function | Behaviour |
|---|---|
| `ok()` | computes if necessary (blocking); true, if a value is available |
| `status()` | non-blocking; `Pending`, `Running`, `Done` or `Failed` |
| `error()` | non-blocking; the stored exception, if failed, null otherwise |
| `isDefined()` | true, if a computation or a value has been assigned |

## Building Up a Value in Several Steps

A computed value cannot be modified afterwards. A quantity that is built up in several steps, e.g. a list that is appended to in the base class constructor and again in the constructors of derived classes, is therefore expressed as a chain of quantities: each step reassigns the member with a new quantity, which reads the previous one and extends a copy of it.

```cpp
// base class
Supplemented<std::vector<Item> > items_;

Base::Base(...)
{
    items_ = deferred("items", [this]()
    {
        std::vector<Item> v;
        // ... base entries
        return v;
    });
}

// derived class
Derived::Derived(...)
    : Base(...)
{
    items_ = deferred("items (Derived)", [this, prev=items_]()
    {
        auto v = prev.get();   // copy of the previous stage
        v.push_back(...);      // may use derived members and other deferred quantities
        return v;
    });
}
```

Notes:

* Capture the previous handle by value (`prev=items_`). Reading `items_` through `this` inside the lambda would access the new quantity itself and fail with a "cyclic dependency detected" error.
* Give each step its own name. Then progress output and error messages identify the step. If a step fails, all later steps fail as dependency failures, and `rootQuantity()` names the step in which the error occurred.
* All intermediate stages remain registered: `launchAll()` computes them, and each one keeps its own copy of the list. For large lists, use cheap-to-copy elements such as `std::shared_ptr<const Item>`.
* The previous stage is only accessible as `const T&`, so its elements are copied. Move-only element types cannot be used in such a chain.
* The steps are computed one after the other, but in parallel to all quantities not depending on the list.
* All steps have to be set up in the constructors. A virtual "add entries" hook cannot be used, since virtual functions are not dispatched to derived classes during construction.

If the number of entries contributed by each class is known in the constructor, a plain `std::vector<Supplemented<Item> >` member, to which each constructor appends `deferred()` handles, is an alternative: all entries are computed in parallel, nothing is copied, and a failure affects only the single entry (see the `geomBBs` example above).

## Driving the Computation

The `supplementedInputDataBase` provides these functions to run all registered computations:

| Function | Behaviour |
|---|---|
| `launchAll(progress)` | starts up to `hardware_concurrency` worker threads and returns immediately. Each worker walks through all pending quantities and computes whatever is not yet claimed by another thread. |
| `computeAll(progress)` | `launchAll()`, then waits until all quantities (including those registered after the launch) are finished. Does not throw on failures. |
| `throwIfIncomplete(progress)` | `computeAll()`, then throws an exception listing all errors, if any computation failed. |
| `cancelDeferredComputations()` | interrupts all background computations and waits for the threads to end. Unfinished quantities are marked as failed ("computation was cancelled"). |
| `complete()` | non-blocking; true, if all quantities have been computed successfully. |

After `launchAll()`, the caller has to ensure that either `computeAll()` or `cancelDeferredComputations()` is called before the SID object is destroyed.

`Analysis::resetParameters()` calls `throwIfIncomplete()`, so an analysis run still requires a complete and valid SID.

The GUI parameter visualizer (`src/toolkit_gui/cadparametersetvisualizer.cpp`) uses the deferred computation as follows:

1. `launchAll()`, then the partially filled SID is displayed immediately.
2. The visualization is built. Each visualization element waits only for the quantities it needs. Elements whose quantities failed are skipped.
3. `computeAll()` completes the remaining quantities. Then the table of reported quantities and the error list are updated.

## Error Handling

If a deferred function throws, the exception is stored and rethrown (wrapped in a `SupplementedQuantityError`) on every access. Only the failing quantity and the quantities depending on it fail; all independent quantities remain available. The error of a dependent quantity refers to the original cause, e.g.:

```
supplemented quantity "nx" is unavailable, since "model size" could not be computed: model size in x direction is zero!
```

`SupplementedQuantityError` provides `quantity()`, `rootQuantity()`, `rootMessage()`, `rootCause()` and `isDependencyFailure()`.

On the SID level:

* `errors()` lists all failed quantities, including those which failed because of failed dependencies,
* `rootErrors()` lists only the quantities in which the errors originally occurred,
* `issues()` returns the recorded warnings together with the root errors, for display. Warnings issued during a deferred computation are recorded automatically and attributed to that quantity. Further warnings can be added with `recordWarning()`.

## Constraints of the Input Data

Combinations of parameters, which the analysis cannot handle, are checked in the SID constructor with named constraints instead of exceptions somewhere in the case setup:

```cpp
require(
    !( boost::get<Parameters::selsubset_two_type>(&p().selsubset) && p().anArray.empty() ),
    "dummy.twoNeedsArray",                                  // stable id
    "selsubset \"two\" needs at least one element in anArray", // message
    {"selsubset", "anArray"} );                             // parameter paths ("blame")
```

* `require` records a violation as an error issue and does not throw, so all violations are collected. The workbench lists them with their id (tooltip: the blamed paths). An analysis does not start, if a constraint is violated (`Analysis` checks `throwIfConstraintsViolated()` before the deferred quantities).
* Constraints, which need deferred quantities (e.g. the geometry), throw a `ConstraintViolation(id, message, blame)` inside the deferred function.
* The id is stable: the tests refer to it. A derived analysis lifts a constraint of its base class with `waive("<id>")` (effective when the violations are queried, so it may be called after the base constructor).
* `require(..., ConstraintViolation::Semantic)` marks a constraint, which guards a combination that could be set up technically, but makes no sense (see the counter-check in the tests).
* The blame paths are optional. They help the test generator to find the forbidden combination; without them, it finds it by trying.
* `INSIGHT_SKIP_INPUT_VALIDATION=1` makes analyses ignore the violations of `require` (used by the tests).

## Reporting Deferred Quantities

`reportSupplementQuantity()` has an overload taking a `Supplemented<T>`:

```cpp
reportSupplementQuantity("Lref", Lref_, "reference length", "m");
```

It stores a reporter instead of a value. When the table of reported quantities is requested (`reportedSupplementQuantities()`), the value is inserted if it is available, the error message if the computation failed, or "(computing...)" otherwise. Reporting never waits for a computation.

## Rules for Writing a SID Constructor

* Declare derived quantities as `Supplemented<T>` and assign them with `deferred()`. Compute values eagerly in the constructor only if they are cheap and cannot fail.
* Capture `this` or copies of handles in the lambdas, never local variables by reference: the function runs later, possibly in another thread, after the constructor has returned.
* Deferred functions run concurrently and must be thread-safe. Reading `p()` and other `Supplemented` members is fine; modifying shared state requires explicit locking.
* Signal failures by throwing an exception, not by returning sentinel values. The exception is what drives the error isolation.
* To change parameters before the base SID reads them (e.g. parameters removed by `= delete`), use `ip.forward<Parameters>(modify)` in the initializer list, see [Removing Inherited Parameters](pdl.md#removing-inherited-parameters).
* Keep the dependency graph acyclic. A quantity that depends on itself within one thread is detected and fails with a "cyclic dependency detected" error. A cycle spanning two threads, each waiting for the quantity the other one computes, is not detected and blocks.
