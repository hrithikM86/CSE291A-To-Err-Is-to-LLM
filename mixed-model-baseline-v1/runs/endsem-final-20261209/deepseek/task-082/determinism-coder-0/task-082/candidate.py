def prime_length(string):
    """Return True if the length of string is prime, otherwise False."""
    n = len(string)

    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False

    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2

    return True
