def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False
        if n % 2 == 0:
            return n == 2
        d = 3
        while d * d <= n:
            if n % d == 0:
                return False
            d += 2
        return True

    max_prime = None
    for x in lst:
        if is_prime(x) and (max_prime is None or x > max_prime):
            max_prime = x

    if max_prime is None:
        raise ValueError("no prime found")

    return sum(int(ch) for ch in str(max_prime))
