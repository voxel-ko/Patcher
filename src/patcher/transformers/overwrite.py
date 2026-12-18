# overwrite is where you delete the entire function code and replace it with another function
# this would add in a slice option to At() which would allow you to only work with specific parts of a function
# From() and To() would be the start and ends of the slice and would use normal At() variables
from ast import NodeTransformer, fix_missing_locations, AST, FunctionDef, arguments, Module
from types import NoneType
from typing import ParamSpec, TypeVar, Callable, Any, Sequence

from patcher.at import At
from patcher.helpers import get_ast, compile_ast
from patcher.visitors import BodyLengthChecker


class Overwriter(NodeTransformer):
    def __init__(self, overwritten_nodes, position: At | None = None, slice = None):
        self.overwritten_nodes: Module = overwritten_nodes
        self.position = position or At()
        self.slice = slice #TODO: Add slice

        self.inside_function = False
        self.within_slice = True
        self.body_length = None # Set later
        self.current_body_index = -1 # Increased before checking, requiring -1

        if slice is not None:
            self.within_slice = False

    def visit(self, node: AST) -> Any:
        if self.body_length is None:
            self.body_length = BodyLengthChecker().visit(node)

        return self.generic_visit(node)

    def generic_visit(self, node: AST):
        if isinstance(node, FunctionDef):
            self.inside_function = True
            return super().generic_visit(node)

        if not self.inside_function:
            return super().generic_visit(node)

        if isinstance(node, arguments):
            # Skip arguments as those shouldn't be overwritten as it would just break functions
            return node

        # Works by deleting everything within slice
        # At end of slice, replace with overwritten nodes
        if not self.within_slice:
            return super().generic_visit(node)

        self.current_body_index += 1

        # Check if at end of function
        if self.current_body_index + 1 == self.body_length:
            overwritten_func_def_node: FunctionDef = self.overwritten_nodes.body[0]
            overwritten_func_body: Sequence[AST] = overwritten_func_def_node.body
            return overwritten_func_body

        return None

P = ParamSpec("P")
R = TypeVar("R")
def overwrite(method: Callable[P, R], at: At | None = None) -> Callable[[Callable[P, R]], None]:
    if method is None:
        raise ValueError("method arg on @overwrite() cannot be None")
    if not callable(method):
        raise ValueError("method arg on @overwrite() must be a function")

    if not isinstance(at, (At, NoneType)):
        raise ValueError("at arg on @overwrite() is not an actual injection spot")
    
    def decorator(func):
        overwritten_func_ast = get_ast(func)
        original_func_ast = get_ast(method)

        patched_func_ast = Overwriter(overwritten_func_ast, at).visit(original_func_ast)
        patched_func_ast = fix_missing_locations(patched_func_ast)

        new_func = compile_ast(patched_func_ast, method)

        method.__code__ = new_func.__code__
        method._ast = patched_func_ast

    return decorator