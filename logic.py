def is_adjacent(a, b):
    rows = abs(a[0] - b[0])
    columns = abs(a[1] - b[1])
    return rows + columns == 1


def can_move(path, cell, level):
    size = level["size"]
    terminals = level["terminals"]
    row, column = cell
    if not (0 <= row < size and 0 <= column < size):
        return False
    if not path:
        return cell == terminals[0]
    if cell in path:
        return False
    if not is_adjacent(path[-1], cell):
        return False
    if cell in terminals:
        visited = 0
        for old_cell in path:
            if old_cell in terminals:
                visited += 1
        if cell != terminals[visited]:
            return False
        if cell == terminals[-1] and len(path) != size * size - 1:
            return False
    return True


def is_solved(path, level):
    size = level["size"]
    if len(path) != size * size:
        return False
    if path[-1] != level["terminals"][-1]:
        return False
    checked = []
    for cell in path:
        if not can_move(checked, cell, level):
            return False
        checked.append(cell)
    return True
