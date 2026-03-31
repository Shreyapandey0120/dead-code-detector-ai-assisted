import re

# Define token types
TOKEN_TYPES = {
    'KEYWORD': r'\b(int|float|char|double|if|else|while|return|void|printf)\b',
    'NUMBER': r'\b\d+(\.\d+)?\b',
    'STRING': r'"[^"]*"',
    'IDENTIFIER': r'\b[a-zA-Z_][a-zA-Z0-9_]*\b',
    'OPERATOR': r'(==|!=|<=|>=|<|>|\+|-|\*|/|%|=)',
    'DELIMITER': r'(\(|\)|\{|\}|\[|\]|;|,)',
    'WHITESPACE': r'\s+',
    'COMMENT_SINGLE': r'//.*',
    'COMMENT_MULTI': r'/\*[\s\S]*?\*/',
    'MISMATCH': r'.'
}

class Token:
    def __init__(self, type_, value, line, column):
        self.type = type_
        self.value = value
        self.line = line
        self.column = column

    def __repr__(self):
        return f"Token({self.type}, '{self.value}', Line: {self.line}, Col: {self.column})"

    def to_dict(self):
        return {
            "type": self.type,
            "value": self.value,
            "line": self.line,
            "column": self.column
        }


class Lexer:
    def __init__(self, code):
        self.code = code
        self.tokens = []
        self.errors = []
        self._tokenize()

    def _tokenize(self):
        # Combine regex patterns
        regex_parts = [f"(?P<{name}>{pattern})" for name, pattern in TOKEN_TYPES.items()]
        combined_regex = "|".join(regex_parts)
        token_regex = re.compile(combined_regex)

        line_num = 1
        line_start = 0

        for match in token_regex.finditer(self.code):
            kind = match.lastgroup
            value = match.group()
            column = match.start() - line_start + 1

            if kind in ('WHITESPACE', 'COMMENT_SINGLE', 'COMMENT_MULTI'):
                if kind == 'COMMENT_MULTI':
                    lines = value.split('\n')
                    line_num += len(lines) - 1
                    if len(lines) > 1:
                        line_start = match.end() - len(lines[-1])
                elif kind == 'WHITESPACE':
                    lines = value.split('\n')
                    line_num += len(lines) - 1
                    if len(lines) > 1:
                        line_start = match.end() - len(lines[-1])
                continue
            elif kind == 'MISMATCH':
                self.errors.append({
                    "message": f"Illegal character '{value}'",
                    "line": line_num,
                    "column": column
                })
                continue
            else:
                self.tokens.append(Token(kind, value, line_num, column))

    def get_tokens(self):
        return self.tokens

    def get_errors(self):
        return self.errors
