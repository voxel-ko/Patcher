# overwrite is where you delete the entire function code and replace it with another function
# this would add in a slice option to At() which would allow you to only work with specific parts of a function
# From() and To() would be the start and ends of the slice and would use normal At() variables
from ast import NodeTransformer, fix_missing_locations, AST, FunctionDef, arguments, Module
from types import NoneType
from typing import ParamSpec, TypeVar, Callable, Any, Sequence

from patcher.at import At
from patcher.slice import Slice
from patcher.helpers import get_ast, compile_ast


class Overwriter(NodeTransformer):
    def __init__(self, overwritten_nodes, slice: Slice | None = None):
        self.overwritten_nodes: Module = overwritten_nodes
        self.slice = slice or Slice(At(At.Value.HEAD), At(At.Value.TAIL))

        self.within_slice = False

    def visit_Module(self, node: Module) -> Any:
        if self.slice.start.value == At.Value.HEAD:
            self.within_slice = True

        function_node: FunctionDef = node.body[0]
        function_body = function_node.body

        overwritten_func: FunctionDef = self.overwritten_nodes.body[0]
        overwritten_body = overwritten_func.body

        test = self.generic_visit(node)

        # End of function
        if test is None:
            function_node.body = overwritten_body

        return node

    def generic_visit(self, node: AST) -> AST | None:
        if self.within_slice:
            return None

        return self.generic_visit(node)

P = ParamSpec("P")
R = TypeVar("R")
def overwrite(method: Callable[P, R], slice: Slice | None = None) -> Callable[[Callable[P, R]], None]:
    if method is None:
        raise ValueError("method arg on @overwrite() cannot be None")
    if not callable(method):
        raise ValueError("method arg on @overwrite() must be a function")

    if not isinstance(slice, (Slice, NoneType)):
        raise ValueError("slice arg on @overwrite() is not an actual injection spot")
    
    def decorator(func):
        overwritten_func_ast = get_ast(func)
        original_func_ast = get_ast(method)

        patched_func_ast = Overwriter(overwritten_func_ast, slice).visit(original_func_ast)
        patched_func_ast = fix_missing_locations(patched_func_ast)

        new_func = compile_ast(patched_func_ast, method)

        method.__code__ = new_func.__code__
        method._ast = patched_func_ast

    return decorator