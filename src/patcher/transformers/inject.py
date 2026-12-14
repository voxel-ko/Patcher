from ast import NodeTransformer, Expr, Return, FunctionDef, Call, fix_missing_locations
from typing import Callable, ParamSpec, TypeVar, Any
from ..at import At
from ..visitors import ReturnSearcher, FunctionNameSearcher
from ..helpers import get_ast

class Injector(NodeTransformer):
    def __init__(self, injected_nodes, position: At):
        self.injected_nodes = getattr(getattr(injected_nodes, "body")[0], "body")
        self.position: At = position

        self.current_return = 0
        self.number_of_returns = 0 # Set later in __init__()

        self.current_ordinal = -1 # -1 Because it increments before checking

    def visit_FunctionDef(self, node: FunctionDef) -> Any:
        self.number_of_returns = ReturnSearcher().visit(node)
        if self.position.value != At.Value.HEAD:
            return super().generic_visit(node)

        node.body = self.injected_nodes + node.body
        return node

    def visit_Expr(self, node: Expr) -> Any:
        if self.position.value != At.Value.INVOKE or not isinstance(node.value, Call):
            return super().generic_visit(node)

        func_name = getattr(node.value.func, "id")

        if func_name != self.position.target.__name__:
            return super().generic_visit(node)

        self.current_ordinal += 1

        if self.current_ordinal == self.position.ordinal:
            if self.position.shift == At.Shift.BEFORE:
                return self.injected_nodes + [node]
            else:
                return [node] + self.injected_nodes

        return super().generic_visit(node)

    def visit_Return(self, node: Return) -> Any:
        self.current_return += 1

        match self.position.value:
            case At.Value.BEFORE_RETURN:
                return self.injected_nodes + [node]
            case At.Value.TAIL:
                if self.current_return != self.number_of_returns:
                    return super().generic_visit(node)

                return self.injected_nodes + [node]
            case _:
                return super().generic_visit(node)

P = ParamSpec("P")
R = TypeVar("R")
def inject(method: Callable[P, R], at: At) -> Callable[[Callable[P, R]], None]:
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
    if not isinstance(at, At):
        raise ValueError("at arg on @inject() is not an actual injection spot")

    def decorator(func):
        injected_code_ast = get_ast(func)
        original_code_ast = get_ast(method)

        patched_code_ast = Injector(injected_code_ast, at).visit(original_code_ast)
        patched_code_ast = fix_missing_locations(patched_code_ast)

        # https://stackoverflow.com/q/7061225
        compiled = compile(patched_code_ast, "<string>", "exec")

        global_scope = getattr(method, "__globals__")
        local_scope = {}
        exec(compiled, globals=global_scope, locals=local_scope)

        function_name = FunctionNameSearcher().visit(patched_code_ast)

        new_func = local_scope[function_name]
        method.__code__ = new_func.__code__
        method._ast = patched_code_ast

    return decorator
