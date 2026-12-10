def cycpattern_check(a, b):
    if b == "":
        return True
    if len(b) > len(a):
        return False

    doubled = b + b
    n = len(b)

    for i in range(n):
        rotation = doubled[i:i + n]
        if rotation in a:
            return True

    return False
