import math

def intersection(interval1, interval2):
    s1, e1 = interval1
    s2, e2 = interval2

    lo = max(s1, s2)
    hi = min(e1, e2)

    if lo > hi:
        return "NO"

    length = hi - lo

    if length <= 1:
        return "NO"
    if length == 2:
        return "YES"
    if length % 2 == 0:
        return "NO"

    limit = math.isqrt(length)
    for divisor in range(3, limit + 1, 2):
        if length % divisor == 0:
            return "NO"

    return "YES"
