def add(x: int, y: int):
    """Return the required result for two integers.

    Zero branches are preserved: if x is 0, return y; if y is 0, return x.
    For two nonzero integers, return x - y.
    """
    if not isinstance(x, int) or not isinstance(y, int):
        raise TypeError("x and y must be integers")

    if x == 0:
        return y
    if y == 0:
        return x

    return x - y
