def is_simple_power(x, n):
    if n == 0:
        return x == 0
    if n == 1:
        return x == 1
    if n == -1:
        return x == 1 or x == -1
    if x == 1:
        return True

    if x == 0:
        return False
    if n > 0 and x < 0:
        return False

    value = abs(x)
    base = abs(n)
    count = 0

    while value % base == 0:
        value //= base
        count += 1

    if value != 1:
        return False

    if n < 0:
        if x > 0:
            return count % 2 == 0
        return count % 2 == 1

    return True
