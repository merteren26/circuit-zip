"""Offline exhaustive uniqueness check. The game never calls the solver."""
from levels import LEVELS, SOLUTIONS
from logic import is_solved


def count_solutions(level):
    n = level["size"]
    terminals = level["terminals"]
    neighbors = {}
    for r in range(n):
        for c in range(n):
            nearby = [(r-1, c), (r+1, c), (r, c-1), (r, c+1)]
            neighbors[r, c] = [(y, x) for y, x in nearby if 0 <= y < n and 0 <= x < n]

    used = set()

    def search(cell, target):
        if cell in terminals:
            if cell != terminals[target]:
                return 0
            target += 1
        if cell == terminals[-1]:
            return int(len(used) == n*n - 1)

        used.add(cell)
        choices = [p for p in neighbors[cell] if p not in used]
        # A non-final neighbor with only one exit must be entered now.
        forced = []
        for p in choices:
            free = [q for q in neighbors[p] if q not in used]
            if p != terminals[-1] and len(free) <= 1:
                forced.append(p)
        if len(forced) == 1:
            choices = forced
        elif len(forced) > 1:
            choices = []

        total = 0
        for p in choices:
            total += search(p, target)
        used.remove(cell)
        return total

    return search(terminals[0], 0)


if __name__ == "__main__":
    assert len(LEVELS) == 10
    for i, level in enumerate(LEVELS):
        assert is_solved(SOLUTIONS[i], level)
        assert count_solutions(level) == 1
        print(f"Level {i+1}: valid and unique")
