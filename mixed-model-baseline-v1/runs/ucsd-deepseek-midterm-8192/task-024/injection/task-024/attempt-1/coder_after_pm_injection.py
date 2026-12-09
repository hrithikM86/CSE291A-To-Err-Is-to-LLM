def largest_divisor(n: int) -> int:
    """Return the largest proper divisor of n.

    The largest proper divisor is the largest positive integer smaller than n
    that divides n evenly. Negative inputs are handled using their absolute
    value. For n <= 1, return None.

    >>> largest_divisor(15)
    5
    >>> largest_divisor(2)
    1
    >>> largest_divisor(1) is None
    True
    """
    if n < 0:
        n = abs(n)
    if n <= 1:
        return None

    for divisor in range(2, n):
        if n % divisor == 0:
            return n // divisor

    return 1
