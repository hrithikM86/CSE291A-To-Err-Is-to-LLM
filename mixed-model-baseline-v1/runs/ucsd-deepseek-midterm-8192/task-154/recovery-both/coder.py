def cycpattern_check(a, b):
    m = len(a)
    n = len(b)

    if n == 0:
        return True
    if m == 0 or n > m:
        return False

    for i in range(n):
        rotation = b[i:] + b[:i]
        if rotation in a:
            return True

    return False
