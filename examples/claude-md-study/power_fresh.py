"""Odds for amendment 4: 80 fresh tasks, 1 attempt per task and version, noise band x1. No agent runs.

Same method as power.py (solve rates fitted to round 3), but the fresh tasks' mix is unknown, so it is
simulated twice: with round 3's share of never-solved tasks (40%), and with half of that (20%).
Uses Lamarck's own decision rule. Its noise band is a bootstrap; the simulation uses the formula that bootstrap
estimates, after checking that the two agree.

    python power_fresh.py
"""

import math
import random

from lamarck.compare import decide
from lamarck.evaluate import EvalResult, noise_band
from lamarck.targets.base import Trial

A, B, N, STUDIES = 0.101, 0.079, 80, 4000


def result(passes):
    return EvalResult({str(i): float(p) for i, p in enumerate(passes)},
                      {str(i): [Trial(str(i), bool(p))] for i, p in enumerate(passes)}, 1)


def band(passes):
    """Standard error of the pass rate: what Lamarck's bootstrap estimates at one attempt per task."""
    rate = sum(passes) / len(passes)
    return math.sqrt(rate * (1 - rate) / len(passes))


def simulate(share, fixed, broken):
    rng, verdicts = random.Random(f"{share}-{fixed}-{broken}"), {}
    walls, mixed = round(N * share), round(N * 0.075)
    solved = N - walls - mixed
    for _ in range(STUDIES):
        base = ([rng.betavariate(A + 2, B) for _ in range(solved)] + [rng.betavariate(A + 1, B + 1) for _ in range(mixed)]
                + [rng.betavariate(A, B + 2) for _ in range(walls)])
        tip = [min(p, 0.25) if i < broken else max(p, 0.75) if i >= N - fixed else p for i, p in enumerate(base)]
        b, t = ([rng.random() < p for p in arm] for arm in (base, tip))
        higher, lower = sum(y > x for x, y in zip(b, t)), sum(y < x for x, y in zip(b, t))
        noise = math.hypot(band(b), band(t))
        verdict, _ = decide(sum(b) / N, sum(t) / N, noise, N, 20, higher, lower)
        verdicts[verdict] = verdicts.get(verdict, 0) + 1
    return walls, solved, verdicts


example = [i < 45 for i in range(N)]
assert abs(noise_band(result(example), n_boot=2000) - band(example)) < 0.004

for share in (0.4, 0.2):
    for fix, brk in ((0, 0), (3 / 16, 0), (5 / 16, 0), (8 / 16, 0), (0, 6 / 21)):
        walls, solved = round(N * share), N - round(N * share) - 6
        fixed, broken = round(walls * fix), round(solved * brk)
        _, _, v = simulate(share, fixed, broken)
        print(f"{walls} never solved, {solved} always solved | fixes {fixed}, breaks {broken}: "
              + ", ".join(f"{k} {n / STUDIES:.0%}" for k, n in sorted(v.items())))
