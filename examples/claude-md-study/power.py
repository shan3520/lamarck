"""How often would the tip study reach a verdict? Simulates it with Lamarck's real decision rule. No agent runs.

Each task's true solve rate is drawn from a distribution fitted to round 3 (21 tasks solved 2 of 2, 3 solved
1 of 2, 16 solved 0 of 2): Beta(0.101, 0.079), updated with that task's own result. A tip that "fixes" a task
raises its solve rate to 75%; one that "breaks" a task lowers it to 25%.

    python power.py
"""

import math
import random

from lamarck.compare import decide

A, B, K, NOISE_MULT, STUDIES = 0.101, 0.079, 2, 2.0, 4000


def band(rates):
    return math.sqrt(sum(x * (1 - x) / K for x in rates)) / len(rates)  # what Lamarck's bootstrap estimates


def simulate(fixed, broken):
    rng, verdicts = random.Random(f"{fixed}-{broken}"), {}
    for _ in range(STUDIES):
        solved = [rng.betavariate(A + 2, B) for _ in range(21)]
        mixed = [rng.betavariate(A + 1, B + 1) for _ in range(3)]
        walls = [rng.betavariate(A, B + 2) for _ in range(16)]
        base = solved + mixed + walls
        tip = ([min(p, 0.25) if i < broken else p for i, p in enumerate(solved)] + mixed
               + [max(p, 0.75) if i < fixed else p for i, p in enumerate(walls)])
        b, t = ([sum(rng.random() < p for _ in range(K)) / K for p in arm] for arm in (base, tip))
        higher, lower = sum(y > x for x, y in zip(b, t)), sum(y < x for x, y in zip(b, t))
        verdict, _ = decide(sum(b) / 40, sum(t) / 40, NOISE_MULT * math.hypot(band(b), band(t)), 40 * K, 20, higher, lower)
        verdicts[verdict] = verdicts.get(verdict, 0) + 1
    return verdicts


for fixed, broken in ((0, 0), (3, 0), (5, 0), (6, 0), (8, 0), (0, 6)):
    v = simulate(fixed, broken)
    print(f"fixes {fixed}, breaks {broken}: " + ", ".join(f"{k} {n / STUDIES:.0%}" for k, n in sorted(v.items())))
