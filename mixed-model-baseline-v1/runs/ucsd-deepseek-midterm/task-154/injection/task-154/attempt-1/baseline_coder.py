def cycpattern_check(a, b):
    n = len(a)
    m = len(b)

    if m == 0:
        return True
    if m > n:
        return False

    doubled = b + b

    for i in range(n - m + 1):
        if a[i:i + m] in doubled:
            return True

    return False
