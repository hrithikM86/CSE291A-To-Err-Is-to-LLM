def intersection(interval1, interval2):
    def is_prime(n):
        if n <= 1:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        divisor = 3
        while divisor * divisor <= n:
            if n % divisor == 0:
                return False
            divisor += 2
        return True

    start1, end1 = interval1
    start2, end2 = interval2

    lo = max(start1, start2)
    hi = min(end1, end2)

    if lo > hi:
        return "NO"

    length = hi - lo
    return "YES" if is_prime(length) else "NO"
