from typing import Callable, List
from ..transformers.inject import Injector
from ..transformers.redirect import Redirector
from ..transformers.overwrite import Overwriter

def get_injects(func: Callable) -> List[Injector]:
    return NotImplemented

def get_redirects(func: Callable) -> List[Redirector]:
    return NotImplemented

def get_overwrite(func: Callable) -> List[Overwriter]:
    return NotImplemented