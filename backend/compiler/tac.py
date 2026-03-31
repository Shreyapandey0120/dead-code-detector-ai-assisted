from .ast_nodes import *

class TACGenerator:
    def __init__(self):
        self.instructions = []
        self.temp_count = 0
        self.label_count = 0

    def generate(self, ast):
        if ast:
            self.visit(ast)
        return self.instructions

    def new_temp(self):
        self.temp_count += 1
        return f"t{self.temp_count}"

    def new_label(self):
        self.label_count += 1
        return f"L{self.label_count}"

    def add_instruction(self, instr):
        self.instructions.append(instr)

    def visit(self, node):
        if not node: return None
        method_name = f'visit_{node.__class__.__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        return visitor(node)

    def generic_visit(self, node):
        pass

    def visit_Program(self, node):
        for decl in node.declarations:
            self.visit(decl)

    def visit_FunctionDecl(self, node):
        self.add_instruction(f"begin_func {node.name}")
        self.visit(node.body)
        self.add_instruction(f"end_func {node.name}")

    def visit_Block(self, node):
        for stmt in node.statements:
            self.visit(stmt)

    def visit_VarDecl(self, node):
        pass # Declarations don't necessarily generate TAC unless initialized

    def visit_InitializeStatement(self, node):
        expr_val = self.visit(node.expression)
        self.add_instruction(f"{node.identifier} = {expr_val}")

    def visit_AssignStatement(self, node):
        expr_val = self.visit(node.expression)
        self.add_instruction(f"{node.identifier} = {expr_val}")

    def visit_IfStatement(self, node):
        cond_val = self.visit(node.condition)
        label_false = self.new_label()
        label_end = self.new_label()

        self.add_instruction(f"ifFalse {cond_val} goto {label_false}")
        self.visit(node.if_body)
        
        if node.else_body:
            self.add_instruction(f"goto {label_end}")
            self.add_instruction(f"{label_false}:")
            self.visit(node.else_body)
            self.add_instruction(f"{label_end}:")
        else:
            self.add_instruction(f"{label_false}:")

    def visit_WhileStatement(self, node):
        label_start = self.new_label()
        label_end = self.new_label()

        self.add_instruction(f"{label_start}:")
        cond_val = self.visit(node.condition)
        self.add_instruction(f"ifFalse {cond_val} goto {label_end}")
        
        self.visit(node.body)
        self.add_instruction(f"goto {label_start}")
        self.add_instruction(f"{label_end}:")

    def visit_ReturnStatement(self, node):
        if node.value:
            val = self.visit(node.value)
            self.add_instruction(f"return {val}")
        else:
            self.add_instruction("return")

    def visit_PrintStatement(self, node):
        for expr in node.expressions:
            val = self.visit(expr)
            self.add_instruction(f"param {val}")
        
        args_count = len(node.expressions)
        if node.string_literal:
            self.add_instruction(f"param {node.string_literal}")
            args_count += 1
            
        self.add_instruction(f"call printf, {args_count}")

    def visit_BinaryOp(self, node):
        left_val = self.visit(node.left)
        right_val = self.visit(node.right)
        
        temp = self.new_temp()
        self.add_instruction(f"{temp} = {left_val} {node.op} {right_val}")
        return temp

    def visit_UnaryOp(self, node):
        val = self.visit(node.expr)
        temp = self.new_temp()
        self.add_instruction(f"{temp} = {node.op}{val}")
        return temp

    def visit_IdentifierExpr(self, node):
        return node.name

    def visit_NumberExpr(self, node):
        return str(node.value)
