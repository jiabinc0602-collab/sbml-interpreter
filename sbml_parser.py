# Jia Bin Chen 116181048
# CSE 307 hw5
# sbml_parser.py

import ply.lex as lex
import ply.yacc as yacc
from sbml_ast import *

tokens = (
    'INTEGER', 'REAL', 'STRING', 'BOOLEAN',
    'NAME',
    'PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'EXPONENT', 'DIV', 'MOD',
    'CONS', 'HASH',
    'NOT', 'ANDALSO', 'ORELSE',
    'IN',
    'LT', 'GT', 'GTE', 'LTE', 'NEQ', 'EQ',
    'LPAREN', 'RPAREN', 'LBRACKET', 'RBRACKET', 'COMMA',
    'LBRACE', 'RBRACE', 'SEMICOLON', 'ASSIGN',
    'IF', 'ELSE', 'WHILE', 'PRINT',
    'FUN'
)

reserved = {
    'True'   : 'BOOLEAN',
    'False'  : 'BOOLEAN',
    'not'    : 'NOT',
    'andalso': 'ANDALSO',
    'orelse' : 'ORELSE',
    'in'     : 'IN',
    'div'    : 'DIV',
    'mod'    : 'MOD',
    'if'     : 'IF',
    'else'   : 'ELSE',
    'while'  : 'WHILE',
    'print'  : 'PRINT',
    'fun'    : 'FUN'
}

t_HASH = r'\#'
t_PLUS = r'\+'
t_MINUS = r'-'
t_TIMES = r'\*'
t_CONS = r'::'
t_DIVIDE = r'/'
t_EXPONENT = r'\*\*'
t_LT = r'<'
t_GT = r'>'
t_LTE = r'<='
t_GTE = r'>='
t_EQ = r'=='
t_NEQ = r'<>'
t_ASSIGN = r'='
t_LPAREN = r'\('
t_RPAREN = r'\)'
t_LBRACKET = r'\['
t_RBRACKET = r'\]'
t_LBRACE = r'\{'
t_RBRACE = r'\}'
t_COMMA = r','
t_SEMICOLON = r';'
t_ignore = ' \t'

def t_NAME(t):
    r'[a-zA-Z][a-zA-Z0-9_]*'
    t.type = reserved.get(t.value, 'NAME')
    if t.type == 'BOOLEAN':
        t.value = (t.value == 'True')
    return t

def t_REAL(t):
    r'((\d+\.\d*|\.\d+)([eE][+-]?\d+)?|\d+[eE][+-]?\d+)'
    t.value = float(t.value)
    return t

def t_INTEGER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_STRING(t):
    r'\"[^\"]*\"|\'[^\']*\''
    t.value = str(t.value[1:-1])
    return t

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

def t_error(t):
    print("SYNTAX ERROR")
    t.lexer.skip(1)
    raise SyntaxError("Illegal character")

lexer = lex.lex()

precedence = (
    ('nonassoc', 'LOWER_THAN_ELSE'),
    ('nonassoc', 'ELSE'),
    ('left', 'ORELSE'),
    ('left', 'ANDALSO'),
    ('right', 'NOT'),
    ('left', 'EQ', 'NEQ', 'LT', 'LTE', 'GT', 'GTE'),
    ('right', 'CONS'),
    ('left', 'IN'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'TIMES', 'DIVIDE', 'DIV', 'MOD'),
    ('right', 'EXPONENT'),
    ('right', 'UMINUS'),
    ('left', 'LBRACKET'),
    ('left', 'HASH'),
)

def p_program(p):
    'program : functions block'
    p[0] = ProgramNode(p[1], p[2])

def p_function_definition(p):
    'function_definition : FUN NAME LPAREN parameters RPAREN ASSIGN block expression SEMICOLON'
    p[0] = FunctionDefinitionNode(p[2], p[4], p[7], p[8])

def p_functions_list(p):
    '''functions : functions function_definition
                 | '''
    if len(p) == 3:
        p[0] = p[1] + [p[2]]
    else:
        p[0] = []

def p_parameters_empty(p):
    'parameters : '
    p[0] = []

def p_parameters_single(p):
    'parameters : NAME'
    p[0] = [p[1]]

def p_parameters_multi(p):
    'parameters : parameters COMMA NAME'
    p[0] = p[1] + [p[3]]

def p_arguments_empty(p):
    'arguments : '
    p[0] = []

def p_arguments_single(p):
    'arguments : expression'
    p[0] = [p[1]]

def p_arguments_multi(p):
    'arguments : arguments COMMA expression'
    p[0] = p[1] + [p[3]]

def p_block(p):
    'block : LBRACE statements RBRACE'
    p[0] = BlockNode(p[2])

def p_statements_multiple(p):
    'statements : statements statement'
    p[0] = p[1] + [p[2]]

def p_statements_single(p):
    'statements : statement'
    p[0] = [p[1]]

def p_statements_empty(p):
    'statements : '
    p[0] = []

def p_statement_block(p):
    'statement : block'
    p[0] = p[1]

def p_statement_assignment_var(p):
    'statement : NAME ASSIGN expression SEMICOLON'
    p[0] = AssignmentNode(VariableNode(p[1]), p[3])

def p_statement_assignment_index(p):
    'statement : expression LBRACKET expression RBRACKET ASSIGN expression SEMICOLON'
    p[0] = AssignmentNode(Indexing(p[1], p[3]), p[6])

def p_statement_print(p):
    'statement : PRINT LPAREN expression RPAREN SEMICOLON'
    p[0] = PrintNode(p[3])

def p_statement_if(p):
    'statement : IF LPAREN expression RPAREN block %prec LOWER_THAN_ELSE'
    p[0] = IfNode(p[3], p[5], None)

def p_statement_if_else(p):
    'statement : IF LPAREN expression RPAREN block ELSE block'
    p[0] = IfNode(p[3], p[5], p[7])

def p_statement_while(p):
    'statement : WHILE LPAREN expression RPAREN block'
    p[0] = WhileNode(p[3], p[5])

def p_expression_literal(p):
    '''expression : INTEGER
                  | REAL
                  | STRING
                  | BOOLEAN'''
    if isinstance(p[1], (int, float)):
        p[0] = NumberNode(p[1])
    elif isinstance(p[1], str):
        p[0] = StringNode(p[1])
    elif isinstance(p[1], bool):
        p[0] = BooleanNode(p[1])

def p_expression_variable(p):
    'expression : NAME'
    p[0] = VariableNode(p[1])

def p_expression_function_call(p):
    'expression : NAME LPAREN arguments RPAREN'
    p[0] = FunctionCallNode(p[1], p[3])


def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression TIMES expression
                  | expression DIVIDE expression
                  | expression EXPONENT expression
                  | expression DIV expression
                  | expression MOD expression
                  | expression CONS expression
                  | expression IN expression
                  | expression ANDALSO expression
                  | expression ORELSE expression
                  | expression LT expression
                  | expression GT expression
                  | expression LTE expression
                  | expression GTE expression
                  | expression EQ expression
                  | expression NEQ expression'''
    if p[2] == '+':
        p[0] = Addition(p[1], p[3])
    elif p[2] == '-':
        p[0] = Subtraction(p[1], p[3])
    elif p[2] == '*':
        p[0] = Multiplication(p[1], p[3])
    elif p[2] == '/':
        p[0] = Division(p[1], p[3])
    elif p[2] == '**':
        p[0] = Exponentiation(p[1], p[3])
    elif p[2] == 'div':
        p[0] = IntegerDivision(p[1], p[3])
    elif p[2] == 'mod':
        p[0] = Modulus(p[1], p[3])
    elif p[2] == '::':
        p[0] = Cons(p[1], p[3])
    elif p[2] == 'in':
        p[0] = Membership(p[1], p[3])
    elif p[2] == 'andalso':
        p[0] = AndAlso(p[1], p[3])
    elif p[2] == 'orelse':
        p[0] = OrElse(p[1], p[3])
    elif p[2] == '<':
        p[0] = LessThan(p[1], p[3])
    elif p[2] == '>':
        p[0] = GreaterThan(p[1], p[3])
    elif p[2] == '<=':
        p[0] = LessThanOrEqualTo(p[1], p[3])
    elif p[2] == '>=':
        p[0] = GreaterThanOrEqualTo(p[1], p[3])
    elif p[2] == '==':
        p[0] = EqualTo(p[1], p[3])
    elif p[2] == '<>':
        p[0] = NotEqualTo(p[1], p[3])

def p_expression_not(p):
    'expression : NOT expression'
    p[0] = Negation(p[2])

def p_expression_list(p):
    'expression : LBRACKET expr_list RBRACKET'
    p[0] = ListNode(p[2])

def p_expression_uminus(p):
    'expression : MINUS expression %prec UMINUS'
    p[0] = UnaryMinus(p[2])

def p_expr_list_empty(p):
    'expr_list : '
    p[0] = []

def p_expr_list_single(p):
    'expr_list : expression'
    p[0] = [p[1]]

def p_expr_list_multiple(p):
    'expr_list : expr_list COMMA expression'
    p[0] = p[1] + [p[3]]

def p_expression_paren(p):
    'expression : LPAREN paren_contents RPAREN'
    p[0] = p[2] 
def p_paren_contents_group(p):
    'paren_contents : expression'
    p[0] = p[1]

def p_paren_contents_tuple(p):
    'paren_contents : expression COMMA expr_list'
    p[0] = TupleNode([p[1]] + p[3])

def p_expression_indexing(p):
    'expression : expression LBRACKET expression RBRACKET'
    p[0] = Indexing(p[1], p[3])

def p_expression_tuple_indexing(p):
    'expression : HASH INTEGER LPAREN paren_contents RPAREN'
    p[0] = Tuple_Indexing(p[4], NumberNode(p[2]))

def p_error(p):
    if p:
        print(f"SYNTAX ERROR at '{p.value}' (line {p.lineno})")
    else:
        print("SYNTAX ERROR at EOF")
    raise SyntaxError("Parser error")

parser = yacc.yacc()