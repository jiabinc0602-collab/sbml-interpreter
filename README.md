# SBML Interpreter — CSE 307: Principles of Programming Languages

A lexer, parser, and tree-walk interpreter for **SBML** (Simple Basic Mini Language), built with Python and PLY (Python Lex-Yacc).

## Files

| File | Description |
|------|-------------|
| `sbml_lexer/parser.py` | Tokenizer and grammar rules (PLY) |
| `sbml_ast.py` | AST node classes and evaluation logic |
| `sbml_main.py` | Entry point — parses flags and runs the interpreter |

## Usage

```bash
python3 sbml_main.py [-P | -E] <input_file>
```

- `-P` — Parse the input and print the AST
- `-E` — Execute the input file

**Example:**
```bash
python3 sbml_main.py -E test.txt
```

## Language Features

- **Types:** integers, floats, booleans, strings, lists, tuples
- **Operators:** arithmetic (`+`, `-`, `*`, `/`, `**`, `div`, `mod`), comparison, logical (`andalso`, `orelse`, `not`), membership (`in`), cons (`::`)
- **Control flow:** `if / else`, `while`
- **Functions:** user-defined functions with parameters and a return expression
- **Collections:** list indexing, tuple indexing (`#n(tuple)`), list element assignment
- **Scoping:** lexical scope with a runtime scope stack; functions get their own scope

## Example Program

```
fun factorial(n) = {
    if (n < 1) {
        output = 1;
    } else {
        output = n * factorial(n - 1);
    }
} output;

{
    print(factorial(5));   // 120
}
```

## Requirements

```bash
pip install ply
```

## Error Handling

- **Syntax errors** print `SYNTAX ERROR` and exit
- **Semantic errors** (type mismatches, undefined variables, division by zero, index out of bounds) print `SEMANTIC ERROR` and exit
