from typing import Any, List
from ast import NodeVisitor, FunctionDef, AST, Return, arg, arguments


class FunctionNameSearcher(NodeVisitor):
    """
    Returns either [through visit(node)]:
        - A list of every function name if there's multiple functions defined in the AST tree
        - A single function name if there's only one
    """
    def __init__(self):
        self.function_names = []

    def visit_FunctionDef(self, node: FunctionDef) -> Any:
        self.function_names.append(node.name)

    def visit(self, node: AST) -> str | List[str]:
        super().visit(node)
        if len(self.function_names) == 1:
            return self.function_names[0]
        return self.function_names

class ReturnSearcher(NodeVisitor):
    """
    Returns the number of 'Return' nodes in an AST tree [through visit(node)]
    """
    def __init__(self):
        self.return_count = 0

    def visit_Return(self, node: Return) -> Any:
        self.return_count += 1

    def visit(self, node) -> int:
        super().visit(node)
        return self.return_count

class BodyLengthChecker(NodeVisitor):
    def __init__(self):
        self.body_length = 0

    def visit_FunctionDef(self, node: FunctionDef) -> Any:
        self.body_length += len(node.body)

    def visit(self, node) -> int:
        super().visit(node)
        return self.body_length