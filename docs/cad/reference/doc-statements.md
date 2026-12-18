# Documentation Statements

After the keyword `@doc` at the end of a script, statements which add dimensions to the model documentation can be given (postprocessing actions are also allowed there):

```cpp
@doc
diameter( '<label>', <identifier>, <vector:p1>, <vector:p2>, inside|outside );
length( '<label>', <identifier>, <vector:p1>, <vector:p2> );
```
