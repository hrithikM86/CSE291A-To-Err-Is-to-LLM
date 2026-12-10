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

    while x != 1 and x % n == 0:
        x //= n

    return x == 1
