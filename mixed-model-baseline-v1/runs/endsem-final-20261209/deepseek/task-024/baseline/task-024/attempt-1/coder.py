def largest_divisor(n: int) -> int:
    """ For a given number n, find the largest number that divides n evenly, smaller than n
    >>> largest_divisor(15)
    5
    """
    if n <= 1:
        raise ValueError("n must be greater than 1")

    p = 2
    while p * p <= n:
        if n % p == 0:
            return n // p
        p += 1

    return 1
