from dataclasses import dataclass, field
from typing import Optional, List, Set, Dict


@dataclass
class DeathEvent:
    uid: int
    t: int
    victim: Optional[int]
    cause: str
    mode: str
    caster: Optional[int]


@dataclass
class Agent:
    i: int
    kind: str
    alive: bool = True

    known: Set[int] = field(default_factory=set)
    friends: Set[int] = field(default_factory=set)

    in_cooldown: bool = False
    cooldown_start_uid: Optional[int] = None
    last_victim: Optional[int] = None
    observed_unlock: bool = False

    def certain_ready(self) -> bool:
        return (not self.in_cooldown) or (self.in_cooldown and self.observed_unlock)


@dataclass
class World:
    n: int
    p_news: float
    p_local: float

    agents: List[Agent] = field(default_factory=list)
    t: int = 0
    next_uid: int = 1
    events: List[DeathEvent] = field(default_factory=list)

    visible_to: Dict[int, List[DeathEvent]] = field(default_factory=dict)

    def alive_ids(self) -> List[int]:
        return [a.i for a in self.agents if a.alive]
