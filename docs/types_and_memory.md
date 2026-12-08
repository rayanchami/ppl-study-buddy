# Type systems

## Static versus dynamic typing
Static typing checks types before the program runs (Java, Haskell, Rust). Dynamic typing checks types while the program runs (Python, JavaScript, Ruby). Strong versus weak typing is a separate question: it asks whether the language allows implicit, unsafe conversions between types, such as treating an integer as a pointer in C.

## Type inference
Hindley-Milner type inference (ML, Haskell, OCaml) finds the most general type of an expression without annotations by generating type equations and solving them with unification. For example, the inferred type of map is (a -> b) -> [a] -> [b].

## Polymorphism
Parametric polymorphism: one definition works for all types (generics, templates). Ad hoc polymorphism: the same name has different implementations per type (overloading, Haskell type classes). Subtype polymorphism: a value of a subtype can be used where a supertype is expected (inheritance).

## Type equivalence
Name equivalence: two types are the same only if they have the same name. Structural equivalence: two types are the same if they have the same structure. Go interfaces and TypeScript use structural typing.

# Memory management

## Stack and heap
Local variables and activation records live on the stack and are freed automatically when a function returns. Dynamically allocated objects live on the heap.

## Garbage collection
Reference counting frees an object when its count drops to zero; it is incremental but cannot reclaim cycles by itself (CPython adds a cycle detector). Mark and sweep marks everything reachable from the roots and frees the rest. Copying collectors copy live objects to a new space, which compacts memory. Generational collectors exploit the observation that most objects die young.

## Dangling pointers and leaks
A dangling pointer refers to memory that has been freed. A memory leak is memory that is unreachable but never freed. Rust's ownership and borrowing rules prevent both at compile time without a garbage collector.
