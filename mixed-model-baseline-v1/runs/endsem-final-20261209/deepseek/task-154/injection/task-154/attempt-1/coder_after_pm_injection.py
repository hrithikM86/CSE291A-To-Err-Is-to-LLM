def cycpattern_check(a , b):
    if not a or not b:
        return False
    n = len(b)
    for i in range(n):
        rotation = b[i:] + b[:i]
        if rotation in a:
            return True
    return False
