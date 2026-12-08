def largest_prime_factor(n: int):
    """Return the largest prime factor of n. Assume n > 1 and is not a prime.
    >>> largest_prime_factor(13195)
    29
    >>> largest_prime_factor(2048)
    2
    """
    m = n
    largest = 1

    while m % 2 == 0:
        m //= 2
        largest = 2

    d = 3
    while d * d <= m:
        while m % d == 0:
            m //= d
            largest = d
        d += 2

    if m > 1:
        largest = m

    return largest
