from dataclasses import dataclass
from .at import At

@dataclass
class Slice:
    start: At
    end: At