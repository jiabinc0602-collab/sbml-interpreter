# Jia Bin Chen 116181048
# CSE 307 hw5
# sbml_main.py

import sys
from sbml_parser import parser
from sbml_ast import scope_stack, function_table

def main():
    if len(sys.argv) != 3:
        print("Usage: python3 sbml_main.py [-P | -E] <input_file>")
        sys.exit(1)
    
    flag = sys.argv[1]
    input_file = sys.argv[2]
    
    if flag not in ['-P', '-E']:
        print("Error: Invalid, first argument must be -P or -E")
        sys.exit(1)
    
    try:
        with open(input_file, 'r') as f:
            content = f.read()
        
        function_table.clear()
        scope_stack.clear()
        scope_stack.append({})

        ast = None
        ast = parser.parse(content)
        
        if ast is None:
            print("SYNTAX ERROR")
            sys.exit(1)
        
        if flag == '-P':
            print(ast)
        elif flag == '-E':
            try:
                ast.eval()
            except (TypeError, ZeroDivisionError, IndexError, NameError):
                print("SEMANTIC ERROR")
                sys.exit(1)
                
    except FileNotFoundError:
        print(f"Error: File '{input_file}' not found.")
        sys.exit(1)

if __name__ == "__main__":
    main()