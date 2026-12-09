import math

def x_or_y(n, x, y):
    """Return x if n is prime, otherwise return y."""
    if n <= 1:
        return y
    if n == 2:
        return x
    if n % 2 == 0:
        return y

    limit = math.isqrt(n)
    for divisor in range(3, limit + 1, 2):
        if n % divisor == 0:
            return y

    return x
