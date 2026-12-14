import textwrap
from inspect import getsource
import ast
from typing import Callable

def get_ast(func: Callable):
    if hasattr(func, "_ast"):
        return func._ast

    func_str = getsource(func)
    func_str = textwrap.dedent(func_str)
    return ast.parse(func_str)
