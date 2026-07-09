from dataclasses import dataclass, field
from typing import Literal
Priority = Literal["low", "normal", "high"]

@dataclass
class Task:
    id: int
    title: str
    priority: Priority = "normal"
    done: bool = False
@dataclass
class TodoState:
    next_id: int = 1
    tasks: list[Task] = field(default_factory=list)

STATE= TodoState()