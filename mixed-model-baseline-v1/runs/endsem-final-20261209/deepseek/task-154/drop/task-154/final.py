def cycpattern_check(a, b):
    m = len(a)
    n = len(b)

    if n == 0:
        return True
    if n > m:
        return False

    doubled = b + b

    for i in range(m - n + 1):
        candidate = a[i:i + n]
        if candidate in doubled:
            return True

    return False
