from typing import Optional, Tuple, Dict
from .model import World, Agent

Action = Tuple[str, Optional[dict]]


def policy_psychopath(_w: World, a: Agent) -> Action:
    if not a.alive:
        return ("noop", None)
    return ("random_curse", {})


def policy_survival(_w: World, a: Agent) -> Action:
    if not a.alive:
        return ("noop", None)
    return ("noop", None)


def policy_revenger(w: World, a: Agent) -> Action:
    if not a.alive:
        return ("noop", None)

    for ev in reversed(w.visible_to.get(a.i, [])):
        if ev.victim is None:
            continue
        if ev.victim in a.friends and ev.cause == "curse" and ev.caster is not None:
            if a.certain_ready():
                return ("fuzzy_killer_of", {"victim": ev.victim})
    return ("noop", None)


POLICIES: Dict[str, callable] = {
    "psychopath": policy_psychopath,
    "survival": policy_survival,
    "revenger": policy_revenger,
}
