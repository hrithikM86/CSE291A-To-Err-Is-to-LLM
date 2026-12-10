def any_int(x, y, z):
    if not all(isinstance(n, int) and not isinstance(n, bool) for n in (x, y, z)):
        return False
    return z == x + y
