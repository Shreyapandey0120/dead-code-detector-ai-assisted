from .ast_nodes import *

class CodeAnalyzer:
    def __init__(self):
        self.issues = []

    def analyze(self, ast):
        if ast:
            self.visit(ast)
        return self.issues

    def visit(self, node):
        if not node: return
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        pass

    def visit_Program(self, node):
        for decl in node.declarations:
            self.visit(decl)

    def visit_FunctionDecl(self, node):
        self.visit(node.body)

    def visit_Block(self, node):
        has_returned = False
        for stmt in node.statements:
            if has_returned:
                line = getattr(stmt, 'line', -1)
                self.issues.append({
                    "type": "warning",
                    "message": "Unreachable code: statements after return.",
                    "line": line
                })
                # Once we flag the first unreachable statement, we can optionally stop
                break
            
            self.visit(stmt)
            if isinstance(stmt, ReturnStatement):
                has_returned = True

    def visit_IfStatement(self, node):
        self.visit(node.condition)
        self.visit(node.if_body)
        if node.else_body:
            self.visit(node.else_body)

    def visit_WhileStatement(self, node):
        self.visit(node.condition)
        self.visit(node.body)

    def visit_AssignStatement(self, node):
        # Check for redundant assignment like x = x
        if isinstance(node.expression, IdentifierExpr):
            if node.expression.name == node.identifier:
                self.issues.append({
                    "type": "warning",
                    "message": f"Redundant assignment: '{node.identifier}' is assigned to itself.",
                    "line": node.line
                })
        self.visit(node.expression)

    # Note: Many other optimizations could be checked here.
