import ast
import textwrap
from inspect import getsource
from typing import Callable, Any

from patcher.visitors import FunctionNameSearcher


def get_ast(func: Callable):
    if hasattr(func, "_ast"):
        return func._ast

    func_str = getsource(func)
    func_str = textwrap.dedent(func_str)
    return ast.parse(func_str)

def compile_ast(ast: Any, original_method) -> Callable:
    # https://stackoverflow.com/q/7061225
    compiled = compile(ast, "<string>", "exec")

    global_scope = getattr(original_method, "__globals__")
    local_scope = {}
    exec(compiled, globals=global_scope, locals=local_scope)

    function_name = FunctionNameSearcher().visit(ast)

    new_func = local_scope[function_name]
    return new_func