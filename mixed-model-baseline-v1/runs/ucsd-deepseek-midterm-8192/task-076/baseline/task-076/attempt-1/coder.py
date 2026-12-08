def is_simple_power(x, n):
    """Return True if x is a simple power of n, otherwise False."""
    if x == 1:
        return n != 0
    if n == 1:
        return x == 1
    if n == 0:
        return False
    if n < 0:
        return False
    if x <= 0:
        return False

    while x % n == 0:
        x //= n

    return x == 1
