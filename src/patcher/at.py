from dataclasses import dataclass
from enum import Enum, auto
from typing import Callable


@dataclass
class At:
    """
    Specifies where to inject code when using @Inject()
    """
    class Shift(Enum):
        """
        Where should the code be placed relative to the target?
        """

        BEFORE = auto() # Default
        """Place code before the target (Default)."""

        AFTER = auto()
        """Place code after the target."""

    class Value(Enum):
        """
        Where should the code be injected on the target?
        """
        HEAD = auto()
        """Inject code after the function definition statement."""

        TAIL = auto()
        """Inject code before the very last return statement."""

        BEFORE_RETURN = auto()
        """Inject code before every return statement, affected by ordinal."""

        INVOKE = auto()
        """Inject code before or after when the function defined with 'target' is called, affected by ordinal and shift. If no shift is given, it will replace the function call."""

    value: Value | None = None
    target: Callable | str | None = None
    ordinal: int | None = None
    """When a value has multiple positions that it can inject into, ordinal can be used to specify which. If none is given, all positions will be injected into. Zero-indexed."""
    shift: Shift = Shift.BEFORE