# Lambda calculus and functional programming

## Syntax
A lambda term is a variable x, an abstraction (λx. M) or an application (M N). Application associates to the left and the body of an abstraction extends as far right as possible.

## Reductions
Alpha conversion renames a bound variable: λx. x is the same as λy. y.
Beta reduction applies a function: (λx. M) N reduces to M with N substituted for x, renaming bound variables when needed to avoid variable capture.
A term with no beta redex is in normal form.

## Evaluation strategies
Normal order reduces the leftmost outermost redex first; if a normal form exists, normal order will find it. Applicative order reduces arguments first (like call by value) and can loop forever on terms such as (λx. y) ((λz. z z)(λz. z z)), where normal order returns y.

## Church encodings
true = λt. λf. t and false = λt. λf. f.
Church numerals: 0 = λf. λx. x, 1 = λf. λx. f x, 2 = λf. λx. f (f x).
succ = λn. λf. λx. f (n f x).

## Recursion with the Y combinator
Y = λf. (λx. f (x x)) (λx. f (x x)). For any function g, Y g reduces to g (Y g), which lets an anonymous function call itself. Under call by value, the Z combinator is used instead because Y loops.

## Higher-order functions
map, filter and fold (reduce) take functions as arguments. foldr f z [a, b, c] computes f a (f b (f c z)).
