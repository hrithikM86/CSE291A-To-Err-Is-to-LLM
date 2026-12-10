def cycpattern_check(a, b):
    if not a or not b:
        return False
    if len(b) > len(a):
        return False

    doubled = b + b
    for i in range(len(b)):
        if doubled[i:i + len(b)] in a:
            return True
    return False
