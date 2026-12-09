# Parameter passing modes

## Pass by value
The argument is evaluated and a copy of its value is given to the parameter. Changes to the parameter do not affect the caller. C passes everything by value (pointers included).

## Pass by reference
The parameter becomes an alias for the caller's variable, so assigning to the parameter changes the caller's variable. C++ reference parameters (int &x) and Pascal var parameters work this way.

## Pass by value-result (copy-in, copy-out)
The value is copied in at the call and copied back to the caller's variable when the procedure returns. It differs from pass by reference when the same variable is passed twice or when the procedure also touches the variable through a global name. Ada in out parameters may be implemented this way.

## Pass by sharing (object reference)
Python, Java (for objects) and JavaScript pass a copy of a reference. Mutating the object is visible to the caller, but rebinding the parameter to a new object is not. People often mislabel this as pass by reference.

## Pass by name
The argument expression is substituted, unevaluated, for the parameter and re-evaluated every time the parameter is used, in the caller's environment (a thunk). Algol 60 used pass by name. The classic course example is Jensen's device: sum(i, 1, 10, a[i]) re-evaluates a[i] each time i changes, so a single procedure can compute the sum of any expression in i. Another classic is swap(i, a[i]), which fails under pass by name because a[i] is re-evaluated after i has already changed.

## Pass by need (lazy evaluation)
Like pass by name, but the argument is evaluated at most once and the result is cached (memoized). Haskell uses call by need.

## Practice exercise PP-3
    procedure p(x, y) { x = x + 1; y = y * 2 }
    i = 1; a = [10, 20, 30]      (arrays are 1-indexed)
    call p(i, a[i])
Pass by value: nothing changes, so i = 1 and a = [10, 20, 30].
Pass by reference: x aliases i and y aliases a[1], fixed at the call. i becomes 2 and a[1] becomes 20, so a = [20, 20, 30].
Pass by name: x is replaced by i and y by a[i], re-evaluated on every use. i becomes 2 first, so y = y * 2 updates a[2], giving a = [10, 40, 30].
The difference comes from when a[i] is evaluated: once at the call (reference) or at each use (name).
