# Scalars

Example:

```cpp
D ?= 123.5;
L = 2.*D;
```

The "?=" operator assigns a default value. This needs to be used for symbols which are intended to be used as parameters in the "loadmodel" feature command. Symbols defined by the equal sign operator ("=") cannot be overridden during the loadmodel command.

Supported operations are listed in the [table below](#tab:iscad_algebra).

| InsightCAD script | Description |
|---|---|
| `+ - * /` | basic algebra |
| `mag(<vector>)` | magnitude of vector |
| `sqrt(<scalar>)` | square root |
| `sin(<scalar>)` | sin(x) |
| `cos(<scalar>)` | cos(x) |
| `tan(<scalar>)` | tan(x) |
| `asin(<scalar>)` | arcsin(x) |
| `acos(<scalar>)` | arccos(x) |
| `atan(<scalar>)` | arctan(x) |
| `atan2(<scalar:y>, <scalar:x>)` | arctan(y/x) |
| `ceil(<scalar>)` | smallest following integer |
| `floor(<scalar>)` | largest previous integer |
| `round(<scalar>)` | round to next integer |
| `pow(<scalar:a>, <scalar:n>)` | a^n |
| `min(<scalar:a>, <scalar:b>)` | minimum of a and b |
| `max(<scalar:a>, <scalar:b>)` | maximum of a and b |
| `sgn(<scalar>)` | sign: -1 if x<0, else 1 |
| `pos(<scalar>)` | step function: 1 if x>=0, else 0 |
| `neg(<scalar>)` | step function: 1 if x<0, else 0 |
| `volume(<feature>)` | volume of feature |
| `surfacearea(<feature>)` | surface area of feature |
| `projectedarea(<feature>, <vector:dir> [, accuracy <scalar>])` | projected (shadow) area of feature in direction dir; overlapping parts are counted once, works also for STL and OpenFOAM patches; accuracy: relative strip width (default 1e-3) |
| `cumedgelen(<feature>)` | sum of all edges lengths |
| `circdiameter(<edge selection>)` | diameter of a circular edge |
| `cyldiameter(<face selection>)` | diameter of a cylindrical face |
| `TableLookup(<table>, <keycol>, <scalar:key>, <col> [, nearest])` | value from a table, see below |
| `<vector>.x` | x component of vector |
| `<vector>.y` | y component of vector |
| `<vector>.z` | z component of vector |
| `<vector> & <vector>` | Scalar product |
| `<feature>$<identifier>` | scalar property of feature |

**Table:** Algebraic operations in ISCAD scripts
{#tab:iscad_algebra}

`TableLookup` reads the table `<table>.csv` from the model search path (see [loadmodel](../reference/import.md#loadmodel)). The first line which does not start with "#" contains the column names; columns are separated by "," or ";". The function searches the row in which column `<keycol>` equals the key value and returns the value of column `<col>`. If the keyword `nearest` is given, the row with the closest key value is used instead of requiring an exact match. Table and column names are given as identifiers:

```cpp
# reads screws.csv with columns d, k, s
head_height = TableLookup(screws, d, 8, k);
```

There are scalars predefined in each model. They are included in the [table of predefined symbols](datums.md#tab:iscad_datums).
