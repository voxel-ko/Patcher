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
from typing import ParamSpec, TypeVar, Callable
from ..at import At
from ..helpers import get_ast
from ..visitors import FunctionNameSearcher


class Redirector(NodeTransformer):
    pass

P = ParamSpec("P")
R = TypeVar("R")
def redirect(method: Callable[P, R], at: At) -> Callable[[Callable[P, R]], None]:
    if method is None:
        raise ValueError("method arg on @redirect() cannot be None")
    if not callable(method):
        raise ValueError("method arg on @redirect() must be a function")

    if at is None:
        raise ValueError("at arg on @redirect() cannot be None")
    if not isinstance(at, At):
        raise ValueError("at arg on @redirect() is not an actual injection spot")

    def decorator(func):
        pass

    return decorator