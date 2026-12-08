def is_multiply_prime(a):
    """Return True if a is the product of exactly three prime factors,
    counting multiplicity; otherwise return False.
    """
    if not isinstance(a, int) or isinstance(a, bool):
        return False
    if a < 8:
        return False

    n = a
    count = 0
    d = 2

    while d * d <= n:
        while n % d == 0:
            count += 1
            n //= d
            if count > 3:
                return False
        d += 1

    if n > 1:
        count += 1

    return count == 3
