# overwrite is where you delete the entire function code and replace it with another function
# this would add in a slice option to At() which would allow you to only work with specific parts of a function
# From() and To() would be the start and ends of the slice and would use normal At() variables
from ast import NodeTransformer
from typing import ParamSpec, TypeVar, Callable
from ..at import At

class Overwriter(NodeTransformer):
    pass

P = ParamSpec("P")
R = TypeVar("R")
def overwrite(method: Callable[P, R], at: At) -> Callable[[Callable[P, R]], None]:
    if method is None:
        raise ValueError("method arg on @overwrite() cannot be None")
    if not callable(method):
        raise ValueError("method arg on @overwrite() must be a function")

    if at is None:
        raise ValueError("at arg on @overwrite() cannot be None")
    if not isinstance(at, At):
        raise ValueError("at arg on @overwrite() is not an actual injection spot")
    
    def decorator(func):
        pass

    return decorator