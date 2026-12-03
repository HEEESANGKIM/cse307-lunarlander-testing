"""Method C. Inspect the corners first, then include face and interior points."""

from itertools import product


def candidates(bounds):
    yield from product(*bounds)
    choices = [(low, (low + high) / 2, high) for low, high in bounds]
    for indices in product(range(3), repeat=len(bounds)):
        if 1 in indices:  # At least one midpoint. Corners were already checked.
            yield tuple(axis[i] for axis, i in zip(choices, indices))
