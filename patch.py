from enum import Enum
from inspect import getsource
from typing import Callable
import re

patches = {}

def get_code(func: Callable | str, remove_headers=False) -> str:
    if callable(func):
        code_str = getsource(func)
    else:
        code_str = func

    if not remove_headers:
        return code_str

    lines = code_str.split("\n")
    if lines[0].startswith("@"): lines.pop(0)
    lines.pop(0)

    return "\n".join(lines)

class Patch:
    def __init__(self, func: Callable) -> None:
        self._func: Callable = func
        self._code_str: str = get_code(func)

        self._recompile()

    def _recompile(self) -> None:
        """
        Recompiles the function this patch is made for using the function string stored in self._code_str
        :return:
        """
        globals = self._func.__globals__
        exec(compile(self._code_str, self._func.__module__, "exec"), globals)

        match = re.match(r"def (.*)\(.*\):", self._code_str)
        if match is None:
            raise ValueError(f"Function name could not be found in patched function and cannot compile code:\n{self._code_str}")

        function_name = match.group(1)

        new = globals[function_name]
        self._func.__code__ = new.__code__


    def add_code_to_line(self, code_str: str, insert_at: int) -> None:
        """
        Adds code_str to the patched function and recompiles it
        :param code_str: The code to add to the patched function
        :param insert_at: The line to insert at
        :return:
        """
        func_lines = self._code_str.split("\n")
        if insert_at >= 0:
            insert_at += 1

        for i, line in enumerate(code_str.split("\n")):
            func_lines.insert(insert_at + i, line)

        self._code_str = "\n".join(func_lines)

        self._recompile()

class At(Enum):
    """
    HEAD          -> After function definition - end of function
    TAIL          -> Before last return - end of function
    BEFORE_RETURN -> Before every return
    """
    HEAD = "HEAD"
    TAIL = "TAIL"
    BEFORE_RETURN = "BEFORE_RETURN"

def get_or_create_patch(method: Callable):
    """
    Looks through patches to find if a patch already exists for a function or creates a new one
    :param method: The function to patch
    :return:
    """
    patch_name = f"{method.__module__}:{method.__qualname__}"
    if patch := patches.get(patch_name):
        return patch

    patch = Patch(method)
    patches[patch_name] = patch

    return patch

def inject(method: Callable, at: At):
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
    try:
        at = At(at)
    except ValueError:
        raise ValueError("at arg on @inject() is not an actual injection spot")

    def decorator(func):
        func_code = get_code(func, remove_headers=True)
        patch = get_or_create_patch(method)
        match at:
            case At.HEAD:
                patch.add_code_to_line(func_code, 0)
            case At.TAIL:
                patch.add_code_to_line(func_code, -1)
            case At.BEFORE_RETURN:
                patch.add_code_to_line(func_code, -1)
    return decorator
