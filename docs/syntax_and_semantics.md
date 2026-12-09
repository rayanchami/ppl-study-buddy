# Syntax and semantics

## Grammars and BNF
A context-free grammar describes a language's syntax with terminals, nonterminals, productions and a start symbol. BNF writes productions as <expr> ::= <expr> + <term> | <term>. EBNF adds { } for repetition and [ ] for optional parts.

## Parse trees and ambiguity
A grammar is ambiguous if some sentence has two different parse trees. The grammar E ::= E - E | id is ambiguous: a - b - c can be grouped as (a - b) - c or a - (b - c), which give different values.

## Course example G2: removing ambiguity
Grammar G2 fixes the problem above with left recursion and one nonterminal per precedence level:
    E ::= E - T | T
    T ::= T * F | F
    F ::= ( E ) | id
Left recursion makes - left-associative, so a - b - c means (a - b) - c. Putting * one level lower (in T) gives it higher precedence than -, so a - b * c means a - (b * c).

## Static semantics
Attribute grammars attach attributes to grammar symbols to check rules that a context-free grammar cannot express, such as "a variable must be declared before it is used" or type compatibility in assignments. Synthesized attributes flow up the parse tree; inherited attributes flow down.

## Dynamic semantics
Operational semantics describes meaning by how a program changes the state of a machine. Denotational semantics maps each construct to a mathematical object (a function). Axiomatic semantics uses preconditions and postconditions, as in Hoare triples {P} S {Q}, and is used to prove programs correct.
