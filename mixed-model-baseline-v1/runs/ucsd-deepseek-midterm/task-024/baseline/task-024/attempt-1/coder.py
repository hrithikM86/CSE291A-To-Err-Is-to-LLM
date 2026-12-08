def largest_divisor(n: int) -> int:
    """ For a given number n, find the largest number that divides n evenly, smaller than n
    >>> largest_divisor(15)
    5
    """
    if n <= 1:
        raise ValueError("n must be greater than 1")

    d = 2
    while d * d <= n:
        if n % d == 0:
            return n // d
        d += 1

    return 1
