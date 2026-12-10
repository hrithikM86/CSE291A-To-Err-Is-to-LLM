def choose_num(x, y):
    """Return the biggest even integer in [x, y], or -1 if none exists."""
    if x > y:
        return -1

    candidate = y if y % 2 == 0 else y - 1

    if candidate >= x:
        return candidate

    return -1
