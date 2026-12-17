# redirect is where you replace all or one function call in a function with another function
#
# def original(test):
#   print(test)
#
# original("testing")
#>testing
#
# @redirect(original, At(target=print)
# def patch(*values, sep, end, file, flush) it would require the args to be the same as the function being replaced or at least the same as the ones being used in the origianl
#   print(values, " 123")
#
# original("testing")
#>testing 123
import ast
from ast import NodeTransformer, Call, Name, fix_missing_locations, Load
from typing import ParamSpec, TypeVar, Callable, Any
from ..at import At
from ..helpers import get_ast, compile_ast
from ..visitors import FunctionNameSearcher


class Redirector(NodeTransformer):
    PATCH_PREFIX = "__redirected_patch__"
    """Used to ensure that redirected functions patched onto a function don't overwrite any pre-existing functions."""

    def __init__(self, redirected_nodes, position: At):
        self.redirected_nodes = redirected_nodes
        self.position = position

        self.target_func_name = position.target.__name__
        self.redirected_func_name = FunctionNameSearcher().visit(redirected_nodes)
        self.redirected_func_name = f"{Redirector.PATCH_PREFIX}.{self.redirected_func_name}"

        self.current_ordinal = -1
        """Ordinal is increased before being checked, requiring it to start at -1"""

    def visit_Call(self, node: Call) -> Any:
        node_function = node.func
        node_function_name = getattr(node_function, "id", None)

        self.current_ordinal += 1

        if node_function_name != self.target_func_name:
            return node

        if self.current_ordinal != self.position.ordinal and self.position.ordinal is not None:
            return node

        setattr(node_function, "id", self.redirected_func_name)

        return node

P = ParamSpec("P")
R = TypeVar("R")
def redirect(method: Callable[P, R], at: At):
    if method is None:
        raise ValueError("method arg on @redirect() cannot be None")
    if not callable(method):
        raise ValueError("method arg on @redirect() must be a function")

    if at is None:
        raise ValueError("at arg on @redirect() cannot be None")
    if not isinstance(at, At):
        raise ValueError("at arg on @redirect() is not an actual injection spot")

    def decorator(func):
        redirected_func_ast = get_ast(func)
        original_func_ast = get_ast(method)

        patched_func_ast = Redirector(redirected_func_ast, at).visit(original_func_ast)
        patched_func_ast = fix_missing_locations(patched_func_ast)

        new_func = compile_ast(patched_func_ast, method)
        method.__globals__[f"{Redirector.PATCH_PREFIX}.{func.__name__}"] = func
        # Function object is required to be added to methods scope
        # Redirector.PATCH_PREFIX is used to avoid overwriting any pre-existing functions

        method.__code__ = new_func.__code__
        method._ast = patched_func_ast

    return decorator