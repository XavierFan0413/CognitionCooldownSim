# Cognition Cooldown Simulation

A small agent-based simulation where every agent can perform a deterministic “curse-kill”, but repeated use is gated by an information-dependent cooldown. The goal is to explore how violence and information flow can produce stability vs cascades.

## Model (short)

- There are N agents. Death is permanent.
- A successful curse always causes exactly one death.
- After a successful curse, the caster enters cooldown and cannot safely cast again.

## Cooldown rule (key constraint)

Cooldown ends only if the agent learns about a *real* death that:
1) happened *after* the agent entered cooldown, and
2) is NOT the victim of the agent’s own most recent successful curse.

If an agent tries to curse while still in cooldown (without unlocking), the attempt misfires:
- the caster dies
- no one else dies

## Information flow

Each agent has a cognition set `known` (a directed graph).
Each death event becomes known via:
- global news with probability `p_news`
- boosted local awareness `p_local` if the victim is in your `known`

This makes “death news” function as a resource that can unlock future curse capacity.

## Agent types (current)

- survival: does nothing (placeholder)
- psychopath: always random-curses
- revenger: if a friend is seen dying by curse, attempts fuzzy revenge: “curse the killer of my friend”
  - if the intended target is invalid/dead, fuzzy targeting deflects (currently random deflection)

## Run

Install editable:

    py -m pip install -e .

Run 5 trials (fresh random seeds each time):

    python -m curse_sim.cli --runs 5

Try changing knobs:

    python -m curse_sim.cli --runs 30 --psychopath 0.02
    python -m curse_sim.cli --runs 30 --p_news 0.20
    python -m curse_sim.cli --runs 30 --p_known 0.20

## CLI parameters (main)

- --n: agents
- --steps: timesteps
- --runs: trials
- --seed: seed for the seed-generator (for reproducible batches)

Behavior:
- --psychopath: fraction psychopath
- --revenger: fraction revenger

Network:
- --p_known: edge probability for cognition graph
- --friends_k: number of friends per agent

Information:
- --p_news: global news probability
- --p_local: local awareness probability