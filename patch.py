import inspect
import textwrap
from ast import Return, AST, FunctionDef
from enum import Enum
from inspect import getsource
from symtable import Function
from typing import Callable, Any
import re
import ast

patches = {}

def get_ast(func: Callable):
    if hasattr(func, "_ast"):
        return func._ast

    func_str = getsource(func)
    func_str = textwrap.dedent(func_str)
    return ast.parse(func_str)

class FunctionNameSearcher(ast.NodeVisitor):
    def __init__(self):
        self.function_names = []

    def visit_FunctionDef(self, node: FunctionDef) -> Any:
        self.function_names.append(node.name)

    def visit(self, node: AST) -> Any:
        super().visit(node)
        if len(self.function_names) == 1:
            return self.function_names[0]
        return self.function_names

class ReturnSearcher(ast.NodeVisitor):
    def __init__(self):
        self.return_count = 0

    def visit_Return(self, node: Return) -> Any:
        self.return_count += 1

    def visit(self, node):
        super().visit(node)
        return self.return_count

class Patcher(ast.NodeTransformer):
    def __init__(self, injected_nodes, position: At):
        self.injected_nodes = getattr(getattr(injected_nodes, "body")[0], "body")
        self.position: At = position

        self.current_return = 0
        self.number_of_returns = 0 # Set later in __init__()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> Any:
        self.number_of_returns = ReturnSearcher().visit(node)
        if self.position != At.HEAD:
            return super().generic_visit(node)

        node.body = self.injected_nodes + node.body
        return node

    def visit_Return(self, node: Return) -> Any:
        self.current_return += 1

        match self.position:
            case At.HEAD:
                return super().generic_visit(node)
            case At.BEFORE_RETURN:
                return self.injected_nodes + [node]
            case At.TAIL:
                if self.current_return != self.number_of_returns:
                    return super().generic_visit(node)

                return self.injected_nodes + [node]

class At(Enum):
    """
    HEAD          -> After function definition - end of function
    TAIL          -> Before last return - end of function
    BEFORE_RETURN -> Before every return
    """
    HEAD = "HEAD"
    TAIL = "TAIL"
    BEFORE_RETURN = "BEFORE_RETURN"

def inject(method: Callable, at: At):
    """
    Injects the code from this function into a selected method
    :param method: The method to inject code into
    :param at: What position should the code be injected into?
    :return:
    """
    if method is None:
        raise ValueError("method arg on @inject() cannot be None")
    if not callable(method):
        raise ValueError("method arg on @inject() must be a function")

    if at is None:
        raise ValueError("at arg on @inject() cannot be None")
    try:
        at = At(at)
    except ValueError:
        raise ValueError("at arg on @inject() is not an actual injection spot")

    def decorator(func):
        injected_code_ast = get_ast(func)
        original_code_ast = get_ast(method)

        patched_code_ast = Patcher(injected_code_ast, at).visit(original_code_ast)
        patched_code_ast = ast.fix_missing_locations(patched_code_ast)

        # https://stackoverflow.com/q/7061225
        compiled = compile(patched_code_ast, "<string>", "exec")

        local_scope = {}
        exec(compiled, globals=method.__globals__, locals=local_scope)

        function_name = FunctionNameSearcher().visit(patched_code_ast)

        new_func = local_scope[function_name]
        method.__code__ = new_func.__code__
        method._ast = patched_code_ast

    return decorator
