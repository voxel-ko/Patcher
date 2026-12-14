from typing import Callable, List
from ..transformers.inject import Patcher # TODO: Change the name of the class here to be more inject related
#from ..transformers.redirect import Patcher
#from ..transformers.overwrite import Patcher

def get_injects(func: Callable) -> List[Patcher]:
    return NotImplemented

def get_redirects(func: Callable) -> List[Patcher]:
    return NotImplemented

def get_overwrite(func: Callable) -> List[Patcher]:
    return NotImplemented