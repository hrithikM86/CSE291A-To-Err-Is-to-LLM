def sort_third(l: list):
    """Return a list where values at indices divisible by three are sorted,
    while all other values remain in their original positions.
    """
    result = l.copy()
    result[::3] = sorted(l[::3])
    return result
