def cycpattern_check(a , b):
    if not a or not b:
        return False
    if b in a:
        return True
    for i in range(1, len(b)):
        rotated = b[i:] + b[:i]
        if rotated in a:
            return True
    return False
