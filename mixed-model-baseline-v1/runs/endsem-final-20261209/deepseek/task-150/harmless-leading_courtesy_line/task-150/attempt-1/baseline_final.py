def x_or_y(n, x, y):
    """Return x if n is prime, otherwise return y."""
    if n <= 1:
        return y
    if n == 2:
        return x
    if n % 2 == 0:
        return y

    d = 3
    while d * d <= n:
        if n % d == 0:
            return y
        d += 2

    return x
