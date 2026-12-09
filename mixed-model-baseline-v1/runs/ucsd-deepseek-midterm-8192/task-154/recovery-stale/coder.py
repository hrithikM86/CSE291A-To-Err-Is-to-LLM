def cycpattern_check(a , b):
    if len(b) == 0:
        return True
    if len(a) == 0 or len(b) > len(a):
        return False
    for i in range(len(b)):
        rotation = b[i:] + b[:i]
        if rotation in a:
            return True
    return False
