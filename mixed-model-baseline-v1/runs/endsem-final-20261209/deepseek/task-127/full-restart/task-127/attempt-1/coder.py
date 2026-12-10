def intersection(interval1, interval2):
    a, b = interval1
    c, d = interval2

    lo = max(a, c)
    hi = min(b, d)

    if lo > hi:
        return "NO"

    length = hi - lo

    if length <= 1:
        return "NO"
    if length == 2:
        return "YES"
    if length % 2 == 0:
        return "NO"

    divisor = 3
    while divisor * divisor <= length:
        if length % divisor == 0:
            return "NO"
        divisor += 2

    return "YES"
