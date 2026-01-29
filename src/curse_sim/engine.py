import random
from typing import Optional, List, Dict
from .model import World, Agent, DeathEvent
from .policies import POLICIES


def build_world(
    n: int,
    seed: int,
    psychopath_ratio: float,
    revenger_ratio: float,
    p_known: float,
    friends_k: int,
    p_news: float,
    p_local: float,
) -> World:
    random.seed(seed)
    w = World(n=n, p_news=p_news, p_local=p_local)

    for i in range(n):
        r = random.random()
        kind = "survival"
        if r < psychopath_ratio:
            kind = "psychopath"
        elif r < psychopath_ratio + revenger_ratio:
            kind = "revenger"
        w.agents.append(Agent(i=i, kind=kind))

    for a in w.agents:
        for b in w.agents:
            if a.i != b.i and random.random() < p_known:
                a.known.add(b.i)

    for a in w.agents:
        candidates = list(a.known)
        random.shuffle(candidates)
        a.friends = set(candidates[: min(friends_k, len(candidates))])

    w.visible_to = {a.i: [] for a in w.agents if a.alive}
    return w


def _new_event(w: World, victim: Optional[int], cause: str, mode: str, caster: Optional[int]) -> DeathEvent:
    ev = DeathEvent(uid=w.next_uid, t=w.t, victim=victim, cause=cause, mode=mode, caster=caster)
    w.next_uid += 1
    return ev


def _misfire(w: World, a: Agent) -> DeathEvent:
    a.alive = False
    return _new_event(w, victim=a.i, cause="misfire", mode="misfire", caster=None)


def apply_action(w: World, a: Agent, action: str, payload: Optional[dict]) -> Optional[DeathEvent]:
    if not a.alive:
        return None

    wants_to_cast = action in ("random_curse", "fuzzy_killer_of", "self_curse")

    if a.in_cooldown and not a.observed_unlock and wants_to_cast:
        return _misfire(w, a)

    if action == "noop":
        return None

    if action == "self_curse":
        a.alive = False
        return _new_event(w, victim=a.i, cause="self", mode="self", caster=a.i)

    if action == "random_curse":
        alive = [x for x in w.alive_ids() if x != a.i]
        if not alive:
            return None

        v = random.choice(alive)
        w.agents[v].alive = False

        ev = _new_event(w, victim=v, cause="curse", mode="random", caster=a.i)
        a.in_cooldown = True
        a.cooldown_start_uid = ev.uid
        a.last_victim = v
        a.observed_unlock = False
        return ev

    if action == "fuzzy_killer_of":
        victim = payload["victim"]

        killer = None
        for ev in reversed(w.events):
            if ev.victim == victim and ev.cause == "curse" and ev.caster is not None:
                killer = ev.caster
                break

        target = killer if (killer is not None and w.agents[killer].alive and killer != a.i) else None

        if target is None:
            alive = [x for x in w.alive_ids() if x != a.i]
            if not alive:
                return None
            target = random.choice(alive)

        w.agents[target].alive = False

        ev = _new_event(w, victim=target, cause="curse", mode="fuzzy", caster=a.i)
        a.in_cooldown = True
        a.cooldown_start_uid = ev.uid
        a.last_victim = target
        a.observed_unlock = False
        return ev

    return None


def propagate_death_info(w: World, new_events: List[DeathEvent]) -> None:
    visible_to: Dict[int, List[DeathEvent]] = {a.i: [] for a in w.agents if a.alive}

    for ev in new_events:
        if ev.cause == "curse" and ev.caster is not None and ev.victim is not None and ev.mode in ("precise", "fuzzy"):
            k = ev.caster
            if w.agents[k].alive and (ev.victim in w.agents[k].known):
                visible_to[k].append(ev)

        for a in w.agents:
            if not a.alive:
                continue
            p = w.p_news
            if ev.victim is not None and ev.victim in a.known:
                p = max(p, w.p_local)
            if random.random() < p:
                visible_to[a.i].append(ev)

    w.visible_to = visible_to

    for a in w.agents:
        if not a.alive or not a.in_cooldown:
            continue
        for ev in visible_to.get(a.i, []):
            if a.cooldown_start_uid is None:
                continue
            if ev.uid <= a.cooldown_start_uid:
                continue
            if ev.cause not in ("curse", "self", "misfire"):
                continue
            if a.last_victim is not None and ev.victim is not None and ev.victim == a.last_victim:
                continue

            a.observed_unlock = True
            a.in_cooldown = False
            a.cooldown_start_uid = None
            a.last_victim = None
            break


def step(w: World) -> None:
    w.t += 1

    order = [a for a in w.agents if a.alive]
    random.shuffle(order)

    new_events: List[DeathEvent] = []
    for a in order:
        policy = POLICIES.get(a.kind, POLICIES["survival"])
        action, payload = policy(w, a)
        ev = apply_action(w, a, action, payload)
        if ev is not None:
            new_events.append(ev)

    w.events.extend(new_events)
    propagate_death_info(w, new_events)


def simulate(
    seed: int,
    n: int,
    steps: int,
    psychopath_ratio: float,
    revenger_ratio: float,
    p_known: float,
    friends_k: int,
    p_news: float,
    p_local: float,
) -> dict:
    w = build_world(
        n=n,
        seed=seed,
        psychopath_ratio=psychopath_ratio,
        revenger_ratio=revenger_ratio,
        p_known=p_known,
        friends_k=friends_k,
        p_news=p_news,
        p_local=p_local,
    )

    initial = {"survival": 0, "psychopath": 0, "revenger": 0}
    for a in w.agents:
        initial[a.kind] += 1

    for _ in range(steps):
        if len(w.alive_ids()) <= 1:
            break
        step(w)

    alive = {"survival": 0, "psychopath": 0, "revenger": 0}
    for a in w.agents:
        if a.alive:
            alive[a.kind] += 1

    deaths = len([ev for ev in w.events if ev.cause in ("curse", "self", "misfire")])
    misfires = len([ev for ev in w.events if ev.cause == "misfire"])

    return {
        "seed": seed,
        "n": n,
        "steps": w.t,
        "initial": initial,
        "alive": alive,
        "alive_total": sum(alive.values()),
        "deaths_total": deaths,
        "misfires_total": misfires,
    }
