"""Makes plans for the comparison of the Rattle checker with the Lean one.

    plans.py builds SEED COUNT > builds     random builds, for `Plans.lean solve`
    plans.py plans SEED BUILDS ANSWERS      plans: the solver's own, and spoiled copies
"""
import random
import sys
from fractions import Fraction
from math import lcm

SIZES = [(15, 3, 1), (3, 15, 1), (15, 1, 3), (1, 15, 3), (3, 1, 15), (1, 3, 15)]
K = 4


def builds(rng, count):
    for _ in range(count):
        planks = []
        for _ in range(rng.randint(1, 5)):
            pose = rng.choice([0, 0, 1, 1, 2, 3, 4, 5])
            x, y, z = rng.randint(-40, 40), rng.randint(-40, 40), 0
            if planks and rng.random() < 0.85:
                below, bx, by, bz = rng.choice(planks)
                dx, dy, dz = SIZES[below]
                mx, my, _ = SIZES[pose]
                # Mostly near the middle of the plank below, so that many builds stand.
                spread = rng.choice([0, 1, 4, 20])
                x = bx + (dx - mx) * K // 2 + rng.randint(-spread, spread)
                y = by + (dy - my) * K // 2 + rng.randint(-spread, spread)
                z = bz + dz * K
            planks.append((pose, x, y, z))
        print(K, len(planks), *(n for p in planks for n in p))


def line(k, w, planks, pushes):
    return " ".join(map(str, [k, w, len(planks), *(n for p in planks for n in p),
                              len(pushes), *(n for p in pushes for n in p)]))


def spoil(rng, k, w, planks, pushes):
    """Changes one number."""
    planks, pushes = [list(p) for p in planks], [list(p) for p in pushes]
    if rng.random() < 0.3 or not pushes:
        row, at = rng.choice(planks), rng.randint(0, 3)
        row[at] = rng.randint(0, 5) if at == 0 else row[at] + rng.choice([-k, -1, 1, k])
    else:
        row, at = rng.choice(pushes), rng.randint(0, 4)
        if at == 0:
            row[at] = rng.randint(0, len(planks))
        elif at == 1:
            row[at] = rng.randint(-1, len(planks))
        elif at == 4:
            row[at] = max(0, row[at] + rng.choice([-w, -1, 1, w]))
        else:
            row[at] += rng.choice([-k, -1, 1, k])
    return line(k, w, planks, pushes)


def plans(rng, builds_file, answers_file):
    for build, answer in zip(open(builds_file), open(answers_file), strict=True):
        k, _, *rest = map(int, build.split())
        planks = [rest[i:i + 4] for i in range(0, len(rest), 4)]
        kind, *found = answer.split()
        pushes = [[Fraction(n) for n in p.split(",")] for p in found]
        finer = lcm(1, *(q.denominator for p in pushes for q in (p[2] * k, p[3] * k)))
        w = lcm(1, *(p[4].denominator for p in pushes))
        planks = [(p, *(n * finer for n in at)) for p, *at in planks]
        k *= finer
        whole = [[int(p[0]), int(p[1]), int(p[2] * k), int(p[3] * k), int(p[4] * w)] for p in pushes]
        print(line(k, w, planks, whole))
        for _ in range(4):
            print(spoil(rng, k, w, planks, whole))


if __name__ == "__main__":
    what, seed, *rest = sys.argv[1:]
    if what == "builds":
        builds(random.Random(int(seed)), int(rest[0]))
    else:
        plans(random.Random(int(seed)), *rest)
