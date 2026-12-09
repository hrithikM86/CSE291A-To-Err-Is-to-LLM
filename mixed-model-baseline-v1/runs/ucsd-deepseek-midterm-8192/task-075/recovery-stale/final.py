def is_multiply_prime(a):
    """Return True if a is the product of exactly three prime numbers,
    counting repeated prime factors separately.
    """
    if not isinstance(a, int) or isinstance(a, bool):
        return False
    if a < 8:
        return False

    n = a
    count = 0
    divisor = 2

    while divisor * divisor <= n:
        while n % divisor == 0:
            count += 1
            n //= divisor
            if count > 3:
                return False
        divisor += 1

    if n > 1:
        count += 1

    return count == 3
