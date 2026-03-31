from .lexer import Lexer
from .parser import Parser
from .semantic import SemanticAnalyzer
from .tac import TACGenerator
from .analyzer import CodeAnalyzer
import traceback

class CompilerPipeline:
    @staticmethod
    def compile(code_string):
        result = {
            "tokens": [],
            "lexical_errors": [],
            "syntax_errors": [],
            "semantic_issues": [],
            "analyzer_issues": [],
            "tac": [],
            "ast_generated": False,
            "metrics": {
                "num_tokens": 0,
                "num_syntax_errors": 0,
                "num_semantic_issues": 0,
                "num_dead_code": 0,
                "num_operations": 0
            }
        }

        try:
            # 1. Lexical Analysis
            lexer = Lexer(code_string)
            result["tokens"] = [t.to_dict() for t in lexer.get_tokens()]
            result["lexical_errors"] = lexer.get_errors()
            result["metrics"]["num_tokens"] = len(result["tokens"])

            # Count operations for metrics based on tokens (basic approximation)
            ops_count = sum(1 for t in lexer.get_tokens() if t.type == 'OPERATOR')
            result["metrics"]["num_operations"] = ops_count

            # 2. Syntax Analysis
            parser = Parser(lexer.get_tokens())
            ast = parser.parse()
            result["syntax_errors"] = parser.get_errors()
            result["metrics"]["num_syntax_errors"] += len(result["syntax_errors"])
            result["metrics"]["num_syntax_errors"] += len(result["lexical_errors"])

            if ast and not result["syntax_errors"]:
                result["ast_generated"] = True

                # 3. Semantic Analysis
                semantic = SemanticAnalyzer()
                sem_issues = semantic.analyze(ast)
                result["semantic_issues"] = sem_issues
                result["metrics"]["num_semantic_issues"] = len([i for i in sem_issues if i['type'] == 'error' or 'undeclared' in i['message']])

                # 4. TAC Generation
                tac_gen = TACGenerator()
                tac_instructions = tac_gen.generate(ast)
                result["tac"] = tac_instructions

                # 5. Optimization & Dead Code Analysis
                analyzer = CodeAnalyzer()
                analyzer_issues = analyzer.analyze(ast)
                result["analyzer_issues"] = analyzer_issues
                
                # Combine all semantic and analyzer issues for the front-end display
                result["issues"] = result["semantic_issues"] + result["analyzer_issues"]
                result["metrics"]["num_dead_code"] = sum(1 for i in analyzer_issues if "Unreachable" in i['message'] or "Redundant" in i['message'])
                
            else:
                result["issues"] = result["semantic_issues"] = []
                # Don't try semantic analysis if parser failed critically

        except Exception as e:
            result["system_error"] = str(e)
            result["trace"] = traceback.format_exc()
            
        return result
