"""Smallest experiment for our top risk: are seeded rolls reproducible and hand-checkable?

Every teammate runs:  python3 experiments/rng_check.py
and pastes the output into the team channel.  The risk is retired if all three
outputs are identical and every line says OK.
"""
import platform
import random


def faces(rng, count, sides):
    """The draw order from SEMANTICS.md §17: one randint per die, left to right."""
    return [rng.randint(1, sides) for _ in range(count)]


class FakeRng:
    """Stands in for random.Random in tests: hands out faces we choose."""

    def __init__(self, values):
        self.values = list(values)

    def randint(self, low, high):
        return self.values.pop(0)


def check(label, got, expected):
    print(f"{'OK  ' if got == expected else 'FAIL'} {label}: got {got}, expected {expected}")


print("python", platform.python_version(), "on", platform.system())

# 1. Same seed, same faces, on every machine.
check("seed 42, 4d6 faces", faces(random.Random(42), 4, 6), [6, 1, 1, 6])
check("seed 42, 1d20 then 1d20", faces(random.Random(42), 2, 20), [4, 1])

# 2. Re-seeding restarts the sequence.
rng = random.Random(42)
first = faces(rng, 3, 6)
rng.seed(42)
check("reseed restarts", faces(rng, 3, 6), first)

# 3. A fake generator lets tests use hand-computed faces.
f = faces(FakeRng([2, 5, 1, 6]), 4, 6)
check("keep highest 3 of 2,5,1,6", sum(sorted(f)[-3:]), 13)
