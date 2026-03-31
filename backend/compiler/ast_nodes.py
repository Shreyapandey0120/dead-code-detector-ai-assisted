class ASTNode:
    def accept(self, visitor):
        method_name = f'visit_{self.__class__.__name__}'
        visitor_method = getattr(visitor, method_name, self.generic_visit)
        return visitor_method(self)

    def generic_visit(self, visitor):
        raise Exception(f'No visit_{self.__class__.__name__} method')

class Program(ASTNode):
    def __init__(self, declarations):
        self.declarations = declarations

class FunctionDecl(ASTNode):
    def __init__(self, return_type, name, body):
        self.return_type = return_type
        self.name = name
        self.body = body

class VarDecl(ASTNode):
    def __init__(self, var_type, identifier, line):
        self.var_type = var_type
        self.identifier = identifier
        self.line = line

class AssignStatement(ASTNode):
    def __init__(self, identifier, expression, line):
        self.identifier = identifier
        self.expression = expression
        self.line = line

class InitializeStatement(ASTNode):
    def __init__(self, var_type, identifier, expression, line):
        self.var_type = var_type
        self.identifier = identifier
        self.expression = expression
        self.line = line

class IfStatement(ASTNode):
    def __init__(self, condition, if_body, else_body, line):
        self.condition = condition
        self.if_body = if_body
        self.else_body = else_body
        self.line = line

class WhileStatement(ASTNode):
    def __init__(self, condition, body, line):
        self.condition = condition
        self.body = body
        self.line = line

class ReturnStatement(ASTNode):
    def __init__(self, value, line):
        self.value = value
        self.line = line

class PrintStatement(ASTNode):
    def __init__(self, string_literal, expressions, line):
        self.string_literal = string_literal
        self.expressions = expressions
        self.line = line

class BinaryOp(ASTNode):
    def __init__(self, left, op, right, line):
        self.left = left
        self.op = op
        self.right = right
        self.line = line

class UnaryOp(ASTNode):
    def __init__(self, op, expr, line):
        self.op = op
        self.expr = expr
        self.line = line

class IdentifierExpr(ASTNode):
    def __init__(self, name, line):
        self.name = name
        self.line = line

class NumberExpr(ASTNode):
    def __init__(self, value, line):
        self.value = value
        self.line = line

class ArrayAccessExpr(ASTNode):
    def __init__(self, array_name, index_expr, line):
        self.array_name = array_name
        self.index_expr = index_expr
        self.line = line

class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements
