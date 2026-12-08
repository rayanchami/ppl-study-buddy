# Names, binding and scope

## Binding time
A binding is an association between a name and the thing it names (a variable, a function, a type). Binding time is when that association is made: language design time, compile time, link time, load time or run time. Static binding happens before run time and does not change; dynamic binding happens or changes during execution.

## Static (lexical) scoping
With static scoping, a free name in a function refers to the binding in the textually enclosing block where the function was written. The compiler can resolve every name by reading the program text. Python, C, Java, Scheme and most modern languages use static scoping. Python resolves names with the LEGB rule: Local, Enclosing function, Global, Built-in.

## Dynamic scoping
With dynamic scoping, a free name refers to the most recent binding on the call stack at run time, so the same function can see different variables depending on who called it. Early Lisp, Emacs Lisp (by default), and Bash local variables behave dynamically. Dynamic scoping makes programs harder to reason about because the meaning of a name depends on the call history.

## Course example: scope quiz
    x = 1
    def f(): return x
    def g():
        x = 2
        return f()
Under static scoping g() returns 1, because f sees the global x where f was defined. Under dynamic scoping g() returns 2, because the most recent x on the call stack belongs to g.

## Closures
A closure is a function value packaged with the environment in which it was created. Closures are what make static scoping work for first-class functions: an inner function can keep using variables of an outer function after the outer function has returned.
