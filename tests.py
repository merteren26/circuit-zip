from logic import is_adjacent, can_move, is_solved

a, b, c, d = (0, 0), (0, 1), (1, 1), (1, 0)
level = {"size": 2, "terminals": [a, b, d]}

assert is_adjacent(a, b)
assert is_adjacent(d, a)
assert not is_adjacent(a, c)
assert not is_adjacent(a, a)
assert not is_adjacent(a, (0, 2))

assert can_move([], a, level)
assert not can_move([], b, level)
assert can_move([a], b, level)
assert not can_move([a], c, level)
assert not can_move([a], d, level)  # skipped 2
assert not can_move([a, b], a, level)
assert not can_move([a], (-1, 0), level)
assert not can_move([a, b], (0, 2), level)
assert not can_move([a], d, {"size": 2, "terminals": [a, d]})
assert can_move([a, b, c], d, level)

assert is_solved([a, b, c, d], level)
assert not is_solved([], level)
assert not is_solved([a, b, d], level)
assert not is_solved([a, b, a, d], level)
assert not is_solved([a, c, b, d], level)
assert not is_solved([a, d, c, b], level)
assert not is_solved([a, b, c, d], {"size": 2, "terminals": [a, c, b, d]})
print("Rule tests passed.")
