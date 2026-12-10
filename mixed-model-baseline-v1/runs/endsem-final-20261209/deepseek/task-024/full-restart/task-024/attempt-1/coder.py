from math import isqrt


def largest_divisor(n: int) -> int:
    """For a given number n, find the largest number that divides n evenly, smaller than n.

    >>> largest_divisor(15)
    5
    """
    if n <= 1:
        raise ValueError("n must be greater than 1")

    limit = isqrt(n)
    for p in range(2, limit + 1):
        if n % p == 0:
            return n // p

    return 1
