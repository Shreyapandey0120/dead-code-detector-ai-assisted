from .ast_nodes import *

class SymbolTable:
    def __init__(self):
        self.symbols = {}

    def declare(self, name, var_type, line):
        if name in self.symbols:
            return False
        self.symbols[name] = {"type": var_type, "line": line, "used": 0, "initialized": False}
        return True

    def lookup(self, name):
        return self.symbols.get(name, None)

    def mark_used(self, name):
        if name in self.symbols:
            self.symbols[name]["used"] += 1

    def mark_initialized(self, name):
        if name in self.symbols:
            self.symbols[name]["initialized"] = True

class SemanticAnalyzer:
    def __init__(self):
        self.symbol_table = SymbolTable()
        self.issues = []

    def analyze(self, ast):
        if ast:
            self.visit(ast)
        self.check_unused_variables()
        return self.issues

    def check_unused_variables(self):
        for name, info in self.symbol_table.symbols.items():
            if info["used"] == 0:
                self.issues.append({
                    "type": "warning",
                    "message": f"Variable '{name}' declared but never used.",
                    "line": info["line"]
                })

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
        for stmt in node.statements:
            self.visit(stmt)

    def visit_VarDecl(self, node):
        success = self.symbol_table.declare(node.identifier, node.var_type, node.line)
        if not success:
            self.issues.append({
                "type": "error",
                "message": f"Variable '{node.identifier}' is already declared.",
                "line": node.line
            })

    def visit_InitializeStatement(self, node):
        success = self.symbol_table.declare(node.identifier, node.var_type, node.line)
        if not success:
            self.issues.append({
                "type": "error",
                "message": f"Variable '{node.identifier}' is already declared.",
                "line": node.line
            })
        self.symbol_table.mark_initialized(node.identifier)
        self.visit(node.expression)

    def visit_AssignStatement(self, node):
        var_info = self.symbol_table.lookup(node.identifier)
        if not var_info:
            self.issues.append({
                "type": "error",
                "message": f"Variable '{node.identifier}' undeclared.",
                "line": node.line
            })
        else:
            self.symbol_table.mark_initialized(node.identifier)
        self.visit(node.expression)

    def visit_IfStatement(self, node):
        self.visit(node.condition)
        self.visit(node.if_body)
        if node.else_body:
            self.visit(node.else_body)

    def visit_WhileStatement(self, node):
        self.visit(node.condition)
        self.visit(node.body)

    def visit_ReturnStatement(self, node):
        if node.value:
            self.visit(node.value)

    def visit_PrintStatement(self, node):
        for expr in node.expressions:
            self.visit(expr)

    def visit_BinaryOp(self, node):
        self.visit(node.left)
        self.visit(node.right)

    def visit_UnaryOp(self, node):
        self.visit(node.expr)

    def visit_IdentifierExpr(self, node):
        var_info = self.symbol_table.lookup(node.name)
        if not var_info:
            self.issues.append({
                "type": "error",
                "message": f"Variable '{node.name}' undeclared.",
                "line": node.line
            })
        else:
            if not var_info.get("initialized"):
                self.issues.append({
                    "type": "warning",
                    "message": f"Variable '{node.name}' might be used uninitialized.",
                    "line": node.line
                })
            self.symbol_table.mark_used(node.name)

    def visit_NumberExpr(self, node):
        pass
