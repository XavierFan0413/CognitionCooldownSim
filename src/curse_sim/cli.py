import argparse
import random
import statistics
from .engine import simulate


def main() -> None:
    p = argparse.ArgumentParser(prog="curse-sim")
    p.add_argument("--n", type=int, default=80)
    p.add_argument("--steps", type=int, default=120)
    p.add_argument("--runs", type=int, default=5)
    p.add_argument("--seed", type=int, default=None)

    p.add_argument("--psychopath", type=float, default=0.05)
    p.add_argument("--revenger", type=float, default=0.15)

    p.add_argument("--p_known", type=float, default=0.12)
    p.add_argument("--friends_k", type=int, default=3)

    p.add_argument("--p_news", type=float, default=0.06)
    p.add_argument("--p_local", type=float, default=0.90)

    args = p.parse_args()

    rng = random.Random(args.seed) if args.seed is not None else random.Random()

    results = []
    for _ in range(args.runs):
        seed = rng.randrange(1, 2**31)
        results.append(simulate(
            seed=seed,
            n=args.n,
            steps=args.steps,
            psychopath_ratio=args.psychopath,
            revenger_ratio=args.revenger,
            p_known=args.p_known,
            friends_k=args.friends_k,
            p_news=args.p_news,
            p_local=args.p_local,
        ))

    for r in results:
        print(r)

    alive_totals = [r["alive_total"] for r in results]
    print("alive_total_mean", statistics.mean(alive_totals))
    if len(alive_totals) >= 2:
        print("alive_total_stdev", statistics.pstdev(alive_totals))


if __name__ == "__main__":
    main()
