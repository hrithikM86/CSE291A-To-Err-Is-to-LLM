def prime_length(string):
    """Return True if the length of string is prime, otherwise False."""
    n = len(string)
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False

    limit = int(n ** 0.5)
    for d in range(3, limit + 1, 2):
        if n % d == 0:
            return False
    return True
