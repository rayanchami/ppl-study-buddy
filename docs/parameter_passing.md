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
