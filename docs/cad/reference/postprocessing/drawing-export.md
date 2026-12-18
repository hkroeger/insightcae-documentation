# Drawing Export

## DXF

```cpp
DXF( <path:outputfile> ) << <feature:f1> <view_definition> [ <view_definition> ... ]
                         [, <feature:f2> <view_definition> ... ];
```

Creates a DXF file for further use in drawings. Several views can be derived from one or more features. A view definition takes the following form:

```cpp
<identifier:viewname> (
 <vector:p_0>, <vector:n> [, up <vector:e_up>]
  [, section]
  [, poly]
  [, skiphl]
  [, add [l] [r] [t] [b] [k] ]
  )
```

It defines a view on the point vector p_0 with normal direction vector n of the view plane. The upward direction (Y-direction) is aligned with vector e_up.

The keyword `section` toggles whether only the outline is projected or if the view plane creates a section through the geometry. If keyword `poly` is given, the DXF geometry will be discretized. This is more robust but creates much larger DXF files. Keyword `skiphl` toggles whether hidden lines are output. The keyword `add` followed by the key letters l, r, t, b and/or k enables creation of additional projections from the left, right, top, bottom and/or back, respectively.

```cpp
c: Cylinder(O, 100*EX, 20);

DXF("c.dxf") << c
     top ( O, EX, up EY )
     front ( O, EZ, up EY )
;
```

A view definition can also be created interactively with *Insert drawing...* (Alt+D) in the ISCAD editor.
