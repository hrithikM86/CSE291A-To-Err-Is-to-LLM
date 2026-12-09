def choose_num(x, y):
    """Return the biggest even integer in the inclusive range [x, y],
    or -1 if no such number exists.
    """
    if x > y:
        return -1

    # Start from the largest possible value, y, and move down to the
    # nearest even integer.
    candidate = y if y % 2 == 0 else y - 1

    if candidate >= x:
        return candidate

    return -1
