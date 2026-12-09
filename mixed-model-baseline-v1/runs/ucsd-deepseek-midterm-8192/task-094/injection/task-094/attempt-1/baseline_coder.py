def _is_prime(n):
    if n < 2:
        return False

    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small_primes:
        if n % p == 0:
            return n == p

    if n < 1_000_000:
        d = 41
        while d * d <= n:
            if n % d == 0:
                return False
            d += 2
        return True

    d = n - 1
    s = 0
    while d % 2 == 0:
        s += 1
        d //= 2

    if n < 2**64:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    else:
        bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71)

    for a in bases:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False

    return True


def skjkasdkd(lst):
    largest_prime = None

    for n in lst:
        if n <= 1:
            continue
        if _is_prime(n):
            if largest_prime is None or n > largest_prime:
                largest_prime = n

    if largest_prime is None:
        raise ValueError("No prime value found in input list")

    total = 0
    p = largest_prime
    while p > 0:
        total += p % 10
        p //= 10

    return total
