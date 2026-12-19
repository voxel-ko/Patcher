from ast import NodeTransformer, Expr, Return, FunctionDef, Call, fix_missing_locations
from typing import Callable, ParamSpec, TypeVar, Any
from ..at import At
from ..visitors import ReturnSearcher, FunctionNameSearcher
from ..helpers import get_ast, compile_ast

class Injector(NodeTransformer):
    def __init__(self, injected_nodes, position: At):
        self.injected_nodes = getattr(getattr(injected_nodes, "body")[0], "body")
        self.position: At = position

        self.current_return = 0
        self.number_of_returns = 0 # Set later in __init__()

        self.current_ordinal = -1 # -1 Because it increments before checking

    def visit_FunctionDef(self, node: FunctionDef) -> Any:
        self.number_of_returns = ReturnSearcher().visit(node)

        if (self.position.value == At.Value.TAIL and
            self.number_of_returns == 0):
            node.body = node.body + self.injected_nodes
            return node

        if self.position.value != At.Value.HEAD:
            return super().generic_visit(node)

        node.body = self.injected_nodes + node.body
        return node

    def visit_Expr(self, node: Expr) -> Any:
        if (self.position.value != At.Value.INVOKE or
                not isinstance(node.value, Call)):
            return super().generic_visit(node)

        func_name = getattr(node.value.func, "id", None)

        if func_name != self.position.target.__name__:
            return super().generic_visit(node)

        self.current_ordinal += 1

        if (self.position.ordinal is not None and
            self.current_ordinal != self.position.ordinal):
            return super().generic_visit(node)

        match self.position.shift:
            case At.Shift.BEFORE:
                return self.injected_nodes + [node]
            case At.Shift.AFTER:
                return [node] + self.injected_nodes

    def visit_Return(self, node: Return) -> Any:
        self.current_return += 1

        match self.position.value:
            case At.Value.BEFORE_RETURN:
                self.current_ordinal += 1
                if self.position.ordinal == self.current_ordinal:
                    if isinstance(self.injected_nodes[-1], Return):
                        # If the last statement in the injected nodes is a return statement,
                        # don't add the original one as it will never run and will mess up
                        # future ordinal injects

                        return self.injected_nodes

                    return self.injected_nodes + [node]

                return super().generic_visit(node)
            case At.Value.TAIL:
                if self.current_return != self.number_of_returns:
                    return super().generic_visit(node)

                if isinstance(self.injected_nodes[-1], Return):
                    # If the last statement in the injected nodes is a return statement,
                    # don't add the original one as it will never run and will mess up
                    # future ordinal injects
                    return self.injected_nodes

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

        patched_func_ast = Injector(injected_code_ast, at).visit(original_code_ast)
        patched_func_ast = fix_missing_locations(patched_func_ast)

        new_func = compile_ast(patched_func_ast, method)

        method.__code__ = new_func.__code__
        method._ast = patched_func_ast

    return decorator
