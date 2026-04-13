# Jia Bin Chen 116181048
# CSE 307 hw5
# sbml_ast.py


scope_stack = [{}]

function_table = {}

def push_scope():
    scope_stack.append({})

def pop_scope():
    scope_stack.pop()

def get_variable(name):
    for top_dict in reversed(scope_stack):
        if name in top_dict:
            return top_dict[name]
    raise NameError(f"Semantic Error: Variable '{name}' is not defined")

def set_variable(name, value):
    scope_stack[-1][name] = value

class Node():
    def __init__(self):
        pass

def is_number(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool)

class ProgramNode(Node):
    def __init__(self, function, main_block):
        super().__init__()
        self.function = function 
        self.main_block = main_block

    def eval(self):
        for func in self.function:
            func.eval()
        self.main_block.eval()
    
    def __str__(self):
        res = "ProgramNode"
        for func in self.function:
            res += "\n " + str(func)
        res += "\n" + str(self.main_block)
        return res

class FunctionDefinitionNode(Node):
    def __init__(self, func, param, body, return_expr):
        super().__init__()
        self.func = func
        self.param = param
        self.body = body
        self.return_expr = return_expr
        
    def eval(self):
        function_table[self.func] = self
        
    def __str__(self):
        return f"FunctionDefinition({self.func})"

class FunctionCallNode(Node):
    def __init__(self, func, arg_expr):
        super().__init__()
        self.func = func
        self.arg_expr = arg_expr
        
    def eval(self):
        if self.func not in function_table:
            raise NameError(f"Semantic Error: Function Name {self.func} is not defined")
        
        func_def = function_table[self.func]

        if len(self.arg_expr) != len(func_def.param):
            raise TypeError(f"Semantic Error: Argument count mismatch for '{self.func}'")
        
        arg_values = [arg.eval() for arg in self.arg_expr]

        push_scope()

        try:
            for param_name, value in zip(func_def.param, arg_values):
                set_variable(param_name, value)
            
            func_def.body.eval() 
            
            result = func_def.return_expr.eval()
            return result
            
        finally:
            pop_scope()

    def __str__(self):
        return f"FunctionCall({self.func})"
        

class BlockNode(Node):
    def __init__(self, statements):
        super().__init__()
        self.statements = statements
    
    def eval(self):
        for stmt in self.statements:
            stmt.eval()
    
    def __str__(self):
        res = "BlockNode"
        for stmt in self.statements:
            res += "\n  " + str(stmt)
        return res

class AssignmentNode(Node):
    def __init__(self, lhs, rhs):
        super().__init__()
        self.lhs = lhs
        self.rhs = rhs
    
    def eval(self):
        rhs_value = self.rhs.eval()
        
        if isinstance(self.lhs, VariableNode):
            set_variable(self.lhs.name, rhs_value)
        
        elif isinstance(self.lhs, Indexing):
            collection = self.lhs.collection.eval()
            index = self.lhs.index.eval()
            
            if not isinstance(collection, (list, str)):
                raise TypeError("Semantic Error: Can only index list or string")
            
            if isinstance(collection, str):
                raise TypeError("Semantic Error: Cannot assign to string (immutable)")
            
            if not isinstance(index, int) or isinstance(index, bool):
                raise TypeError("Semantic Error: Index must be an integer")
            try:
                collection[index] = rhs_value
            except IndexError:
                raise IndexError("Semantic Error: Index out of range")
            
            collection[index] = rhs_value
        else:
            raise TypeError("Invalid assignment target")
    
    def __str__(self):
        res = "AssignmentNode"
        res += "\n  LHS: " + str(self.lhs)
        res += "\n  RHS: " + str(self.rhs)
        return res

class PrintNode(Node):
    def __init__(self, expression):
        super().__init__()
        self.expression = expression
    
    def eval(self):
        value = self.expression.eval()
        print(value)
    
    def __str__(self):
        return f"PrintNode\n  {self.expression}"

class IfNode(Node):
    def __init__(self, condition, if_block, else_block=None):
        super().__init__()
        self.condition = condition
        self.if_block = if_block
        self.else_block = else_block
    
    def eval(self):
        condition_value = self.condition.eval()
        
        if not isinstance(condition_value, bool):
            raise TypeError("Condition must be a boolean")
        
        if condition_value:
            self.if_block.eval()
        elif self.else_block:
            self.else_block.eval()
    
    def __str__(self):
        res = "IfNode"
        res += "\n  Condition: " + str(self.condition)
        res += "\n  IfBlock: " + str(self.if_block)
        if self.else_block:
            res += "\n  ElseBlock: " + str(self.else_block)
        return res

class WhileNode(Node):
    def __init__(self, condition, body):
        super().__init__()
        self.condition = condition
        self.body = body
    
    def eval(self):
        while True:
            condition_value = self.condition.eval()
            
            if not isinstance(condition_value, bool):
                raise TypeError("Condition must be a boolean")
            
            if not condition_value:
                break
            
            self.body.eval()
    
    def __str__(self):
        res = "WhileNode"
        res += "\n  Condition: " + str(self.condition)
        res += "\n  Body: " + str(self.body)
        return res

class VariableNode(Node):
    def __init__(self, name):
        super().__init__()
        self.name = name
    
    def eval(self):
        return get_variable(self.name)
    
    def __str__(self):
        return f"VariableNode({self.name})"

class NumberNode(Node):
    def __init__(self, value):
        super().__init__()
        self.value = value

    def eval(self):
        return self.value
    
    def __str__(self):
        return f"NumberNode({self.value})"

class StringNode(Node):
    def __init__(self, value):
        super().__init__()
        self.value = value
    def eval(self):
        return self.value
    def __str__(self):
        return f"StringNode({self.value})"

class BooleanNode(Node):
    def __init__(self, value):
        super().__init__()
        self.value = value
    def eval(self):
        return self.value
    def __str__(self):
        return f"BooleanNode({self.value})"

class ListNode(Node):
    def __init__(self, elements):
        super().__init__()
        self.elements = elements
    def eval(self):
        return [elem.eval() for elem in self.elements]
    def __str__(self):
        elem_strs = ', '.join(str(elem) for elem in self.elements)
        return f"ListNode({self.elements})"

class TupleNode(Node):
    def __init__(self, elements):
        super().__init__()
        self.elements = elements
    def eval(self):
        return tuple(elem.eval() for elem in self.elements)
    def __str__(self):
        elem_strs = ', '.join(str(elem) for elem in self.elements)
        return f"TupleNode({self.elements})"

class Addition(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()

        if is_number(left_value) and is_number(right_value):
            return left_value + right_value
        elif isinstance(left_value, str) and isinstance(right_value, str):
            return left_value + right_value
        elif isinstance(left_value, list) and isinstance(right_value, list):
            return left_value + right_value
        else:
            raise TypeError("Unsupported operand types for addition")

    def __str__(self):
        res = "AdditionNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Subtraction(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        
        if is_number(left_value) and is_number(right_value):
            return left_value - right_value
        else:
            raise TypeError("Unsupported operand types for subtraction")

    def __str__(self):
        res = "SubtractionNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res
    
class UnaryMinus(Node):
    def __init__(self, operand):
        super().__init__()
        self.operand = operand
    
    def eval(self):
        operand_value = self.operand.eval()
        if is_number(operand_value):
            return -operand_value
        else:
            raise TypeError("Unsupported operand type for unary minus")

    def __str__(self):
        return f"UnaryMinusNode({self.operand})"
    
class Multiplication(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right

    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        
        if is_number(left_value) and is_number(right_value):
            return left_value * right_value
        else:
            raise TypeError("Unsupported operand types for multiplication")

    def __str__(self):
        res = "MultiplicationNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Cons(Node):
    def __init__(self, head, tail):
        super().__init__()
        self.head = head
        self.tail = tail

    def eval(self):
        head_value = self.head.eval()
        tail_value = self.tail.eval()
        
        if isinstance(tail_value, list):
            return [head_value] + tail_value
        else:
            raise TypeError("Tail must evaluate to a list")

    def __str__(self):
        res = "ConsNode"
        res += "\n" + str(self.head)
        res += "\n" + str(self.tail)
        return res

class AndAlso(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
        
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        if isinstance(left_value, bool) and isinstance(right_value, bool):
            return left_value and right_value
        else:
            raise TypeError("Unsupported operand types for AndAlso")

    def __str__(self):
        res = "AndAlsoNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res
    
class OrElse(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        if isinstance(left_value, bool) and isinstance(right_value, bool):
            return left_value or right_value
        else:
            raise TypeError("Unsupported operand types for OrElse")
    def __str__(self):
        res ="OrElseNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Division(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right

    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        
        if not(is_number(left_value) and is_number(right_value)):
            raise TypeError("Unsupported operand types for division")
        elif right_value == 0:
            raise ZeroDivisionError("Division by zero is not allowed")
        return left_value / right_value
    
    def __str__(self):
        res = "DivisionNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class IntegerDivision(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right

    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()

        if not (isinstance(left_value, int) and not isinstance(left_value, bool) and
                isinstance(right_value, int) and not isinstance(right_value, bool)):
            raise TypeError("Unsupported operand types for Integer Division")
        elif right_value == 0:
            raise ZeroDivisionError("Division by zero is not allowed")
        return left_value // right_value

    def __str__(self):
        res = "IntegerDivisionNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Modulus(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right

    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()

        if not (isinstance(left_value, int) and not isinstance(left_value, bool) and
                isinstance(right_value, int) and not isinstance(right_value, bool)):
            raise TypeError("Unsupported operand types for Modulus")
        elif right_value == 0:
            raise ZeroDivisionError("Modulus by zero is not allowed")
        return left_value % right_value
    
    def __str__(self):
        res = "ModulusNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Exponentiation(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right

    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        if not(is_number(left_value) and is_number(right_value)):
            raise TypeError("Unsupported operand types for Exponentiation")
        return left_value ** right_value

    def __str__(self):
        res = "ExponentiationNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Membership(Node):
    def __init__(self, element, collection):
        super().__init__()
        self.element = element
        self.collection = collection
    def eval(self):
        element_value = self.element.eval()
        collection_value = self.collection.eval()
        if isinstance(collection_value, (list, str, tuple)):
            return element_value in collection_value
        else:
            raise TypeError("Unsupported operand types for Membership")
    def __str__(self):
        res = "MembershipNode"
        res += "\n" + str(self.element)
        res += "\n" + str(self.collection)
        return res

class Negation(Node):
    def __init__(self, operand):
        super().__init__()
        self.operand = operand
    def eval(self):
        operand_value = self.operand.eval()
        if isinstance(operand_value, bool):
            return not operand_value
        else:
            raise TypeError("Unsupported operand type for Negation")
    def __str__(self):
        res = "NegationNode"
        res += "\n" + str(self.operand)
        return res

class LessThan(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right

    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        
        if (is_number(left_value) and is_number(right_value)) or \
           (isinstance(left_value, str) and isinstance(right_value, str)):
            return left_value < right_value
        else:
            raise TypeError("Unsupported operand types for LessThan")
    
    def __str__(self):
        res = "LessThanNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class GreaterThan(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()

        if (is_number(left_value) and is_number(right_value)) or \
           (isinstance(left_value, str) and isinstance(right_value, str)):
            return left_value > right_value
        else:
            raise TypeError("Unsupported operand types for GreaterThan")
            
    def __str__(self):
        res = "GreaterThanNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class EqualTo(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()

        if is_number(left_value) and is_number(right_value):
            return left_value == right_value
        elif isinstance(left_value, str) and isinstance(right_value, str):
            return left_value == right_value
        elif isinstance(left_value, bool) and isinstance(right_value, bool):
            return left_value == right_value
        elif isinstance(left_value, list) and isinstance(right_value, list):
            return left_value == right_value
        elif isinstance(left_value, tuple) and isinstance(right_value, tuple):
            return left_value == right_value
        else:
            raise TypeError("Unsupported operand types for EqualTo")
    def __str__(self):
        res = "EqualToNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class LessThanOrEqualTo(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        
        if (is_number(left_value) and is_number(right_value)) or \
           (isinstance(left_value, str) and isinstance(right_value, str)):
            return left_value <= right_value
        else:
            raise TypeError("Unsupported operand types for LessThanOrEqualTo")
            
    def __str__(self):
        res = "LessThanOrEqualToNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class GreaterThanOrEqualTo(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()
        
        if (is_number(left_value) and is_number(right_value)) or \
           (isinstance(left_value, str) and isinstance(right_value, str)):
            return left_value >= right_value
        else:
            raise TypeError("Unsupported operand types for GreaterThanOrEqualTo")

    def __str__(self):
        res = "GreaterThanOrEqualToNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class NotEqualTo(Node):
    def __init__(self, left, right):
        super().__init__()
        self.left = left
        self.right = right
    def eval(self):
        left_value = self.left.eval()
        right_value = self.right.eval()

        if is_number(left_value) and is_number(right_value):
            return left_value != right_value
        elif isinstance(left_value, str) and isinstance(right_value, str):
            return left_value != right_value
        elif isinstance(left_value, bool) and isinstance(right_value, bool):
            return left_value != right_value
        elif isinstance(left_value, list) and isinstance(right_value, list):
            return left_value != right_value
        elif isinstance(left_value, tuple) and isinstance(right_value, tuple):
            return left_value != right_value
        else:
            raise TypeError("Unsupported operand types for NotEqualTo")
        
    def __str__(self):
        res = "NotEqualToNode"
        res += "\n" + str(self.left)
        res += "\n" + str(self.right)
        return res

class Indexing(Node):
    def __init__(self, collection, index):
        super().__init__()
        self.collection = collection
        self.index = index
    def eval(self):
        collection_value = self.collection.eval()
        index_value = self.index.eval()
        
        if isinstance(collection_value, (list, str, tuple)) and \
           isinstance(index_value, int) and not isinstance(index_value, bool):
            try: 
                return collection_value[index_value]
            except IndexError:
                raise IndexError("Semantic Error: Index out of range")
        else:
            raise TypeError("Unsupported operand types for Indexing")
    def __str__(self):
        res = "IndexingNode"
        res += "\n" + str(self.collection)
        res += "\n" + str(self.index)
        return res

class Tuple_Indexing(Node):
    def __init__(self, collection, index):
        super().__init__()
        self.collection = collection
        self.index = index
    def eval(self):
        collection_value = self.collection.eval()
        index_value = self.index.eval()

        if not (isinstance(collection_value, tuple) and 
                isinstance(index_value, int) and not isinstance(index_value, bool)):
            raise TypeError("Unsupported operand types for Tuple Indexing")
            
        if index_value <= 0:
            raise IndexError("Semantic Error: Tuple index out of range")
        try:
            return collection_value[index_value - 1]
        except IndexError:
            raise IndexError("Semantic Error: Tuple index out of range")
            
    def __str__(self):
        res = "TupleIndexingNode"
        res += "\n" + str(self.collection)
        res += "\n" + str(self.index)
        return res