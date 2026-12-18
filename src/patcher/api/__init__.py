from typing import Callable, List

from patcher.transformers import Injector, Redirector, Overwriter

__all__ = ["get_injects", "get_redirects", "get_overwrite"]

def get_injects(func: Callable) -> List[Injector]:
    return NotImplemented

def get_redirects(func: Callable) -> List[Redirector]:
    return NotImplemented

def get_overwrite(func: Callable) -> List[Overwriter]:
    return NotImplemented