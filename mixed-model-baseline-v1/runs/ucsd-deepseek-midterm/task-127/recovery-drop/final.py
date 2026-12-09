import math

def intersection(interval1, interval2):
    start1, end1 = interval1
    start2, end2 = interval2

    lo = max(start1, start2)
    hi = min(end1, end2)

    if lo > hi:
        return "NO"

    length = hi - lo

    if length < 2:
        return "NO"
    if length == 2:
        return "YES"
    if length % 2 == 0:
        return "NO"

    limit = int(math.isqrt(length))
    for divisor in range(3, limit + 1, 2):
        if length % divisor == 0:
            return "NO"

    return "YES"
