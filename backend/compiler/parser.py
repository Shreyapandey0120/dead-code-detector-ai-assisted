from .ast_nodes import *

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[self.pos] if self.tokens else None
        self.errors = []

    def error(self, expected, found_token=None):
        if found_token is None:
            found_token = self.current_token
        
        found_val = found_token.value if found_token else "EOF"
        line = found_token.line if found_token else -1
        col = found_token.column if found_token else -1
        
        self.errors.append({
            "message": f"Syntax Error: Expected {expected}, found '{found_val}'",
            "line": line,
            "column": col
        })

    def advance(self):
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
        else:
            self.current_token = None

    def match(self, token_type, value=None):
        if self.current_token and self.current_token.type == token_type:
            if value is None or self.current_token.value == value:
                token = self.current_token
                self.advance()
                return token
        return None

    def expect(self, token_type, value=None):
        token = self.match(token_type, value)
        if not token:
            expected = f"{token_type}" + (f" ('{value}')" if value else "")
            self.error(expected)
            # Try to recover by ignoring current token
            if self.current_token:
                self.advance()
        return token

    def parse(self):
        declarations = []
        while self.current_token is not None:
            # We assume global variables or functions
            if self.current_token.value in ['int', 'float', 'char', 'double', 'void']:
                decl = self.parse_global_decl_or_func()
                if decl:
                    declarations.append(decl)
            else:
                self.error("Type specifier (int, float, void...)")
                self.advance()
        return Program(declarations)

    def parse_global_decl_or_func(self):
        # type ident
        type_tok = self.expect('KEYWORD')
        if not type_tok: return None
        
        id_tok = self.expect('IDENTIFIER')
        if not id_tok: return None

        if self.match('DELIMITER', '('):
            # Function declaration
            self.expect('DELIMITER', ')') # Simplified: skip params
            
            body = self.parse_block()
            return FunctionDecl(type_tok.value, id_tok.value, body)
        else:
            # Global Var (Simplified)
            self.expect('DELIMITER', ';')
            return VarDecl(type_tok.value, id_tok.value, id_tok.line)

    def parse_block(self):
        self.expect('DELIMITER', '{')
        statements = []
        while self.current_token and not (self.current_token.type == 'DELIMITER' and self.current_token.value == '}'):
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
            else:
                # If failed to parse statement, try to advance to prevent infinite loop
                self.advance()
        self.expect('DELIMITER', '}')
        return Block(statements)

    def parse_statement(self):
        if not self.current_token:
            return None
            
        if self.current_token.value in ['int', 'float', 'char', 'double']:
            return self.parse_declaration()
        elif self.current_token.type == 'IDENTIFIER':
            return self.parse_assignment()
        elif self.current_token.value == 'if':
            return self.parse_if()
        elif self.current_token.value == 'while':
            return self.parse_while()
        elif self.current_token.value == 'return':
            return self.parse_return()
        elif self.current_token.value == 'printf':
            return self.parse_printf()
        elif self.current_token.value == '{':
            return self.parse_block()
        else:
            self.error("Statement")
            self.advance()
            return None

    def parse_declaration(self):
        type_tok = self.expect('KEYWORD')
        id_tok = self.expect('IDENTIFIER')
        
        if self.match('OPERATOR', '='):
            expr = self.parse_expression()
            self.expect('DELIMITER', ';')
            return InitializeStatement(type_tok.value, id_tok.value, expr, id_tok.line)
            
        self.expect('DELIMITER', ';')
        return VarDecl(type_tok.value, id_tok.value, id_tok.line)

    def parse_assignment(self):
        id_tok = self.expect('IDENTIFIER')
        self.expect('OPERATOR', '=')
        expr = self.parse_expression()
        self.expect('DELIMITER', ';')
        return AssignStatement(id_tok.value, expr, id_tok.line)

    def parse_if(self):
        line = self.current_token.line
        self.expect('KEYWORD', 'if')
        self.expect('DELIMITER', '(')
        cond = self.parse_expression()
        self.expect('DELIMITER', ')')
        
        if_body = self.parse_statement()
        else_body = None
        
        if self.match('KEYWORD', 'else'):
            else_body = self.parse_statement()
            
        return IfStatement(cond, if_body, else_body, line)

    def parse_while(self):
        line = self.current_token.line
        self.expect('KEYWORD', 'while')
        self.expect('DELIMITER', '(')
        cond = self.parse_expression()
        self.expect('DELIMITER', ')')
        body = self.parse_statement()
        return WhileStatement(cond, body, line)

    def parse_return(self):
        line = self.current_token.line
        self.expect('KEYWORD', 'return')
        expr = None
        if not (self.current_token.type == 'DELIMITER' and self.current_token.value == ';'):
            expr = self.parse_expression()
        self.expect('DELIMITER', ';')
        return ReturnStatement(expr, line)

    def parse_printf(self):
        line = self.current_token.line
        self.expect('KEYWORD', 'printf')
        self.expect('DELIMITER', '(')
        
        str_val = None
        if self.current_token and self.current_token.type == 'STRING':
            str_val = self.current_token.value
            self.advance()
            
        args = []
        while self.match('DELIMITER', ','):
            args.append(self.parse_expression())
            
        self.expect('DELIMITER', ')')
        self.expect('DELIMITER', ';')
        return PrintStatement(str_val, args, line)

    def parse_expression(self):
        return self.parse_equality()

    def parse_equality(self):
        node = self.parse_relational()
        while self.current_token and self.current_token.value in ['==', '!=']:
            op = self.current_token.value
            self.advance()
            right = self.parse_relational()
            node = BinaryOp(node, op, right, node.line if hasattr(node, 'line') else 0)
        return node

    def parse_relational(self):
        node = self.parse_additive()
        while self.current_token and self.current_token.value in ['<', '<=', '>', '>=']:
            op = self.current_token.value
            self.advance()
            right = self.parse_additive()
            node = BinaryOp(node, op, right, node.line if hasattr(node, 'line') else 0)
        return node

    def parse_additive(self):
        node = self.parse_multiplicative()
        while self.current_token and self.current_token.value in ['+', '-']:
            op = self.current_token.value
            self.advance()
            right = self.parse_multiplicative()
            node = BinaryOp(node, op, right, node.line if hasattr(node, 'line') else 0)
        return node

    def parse_multiplicative(self):
        node = self.parse_primary()
        while self.current_token and self.current_token.value in ['*', '/', '%']:
            op = self.current_token.value
            self.advance()
            right = self.parse_primary()
            node = BinaryOp(node, op, right, node.line if hasattr(node, 'line') else 0)
        return node

    def parse_primary(self):
        tok = self.current_token
        if not tok: return None
        
        if tok.type == 'NUMBER':
            self.advance()
            return NumberExpr(tok.value, tok.line)
        elif tok.type == 'IDENTIFIER':
            self.advance()
            return IdentifierExpr(tok.value, tok.line)
        elif tok.value == '(':
            self.advance()
            expr = self.parse_expression()
            self.expect('DELIMITER', ')')
            return expr
        else:
            self.error("Expression")
            self.advance()
            return None

    def get_errors(self):
        return self.errors
