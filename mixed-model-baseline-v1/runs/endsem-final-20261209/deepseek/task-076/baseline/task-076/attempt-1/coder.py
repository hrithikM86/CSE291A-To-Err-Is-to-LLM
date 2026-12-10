def is_simple_power(x, n):
    if not isinstance(x, int) or not isinstance(n, int):
        return False

    if n == 0:
        return x == 0
    if n == 1:
        return x == 1
    if n == -1:
        return x == 1 or x == -1
    if x == 1:
        return n != 0

    if abs(n) > 1:
        if x == 0:
            return False
        if n > 0 and x < 0:
            return False

        a = abs(n)
        y = abs(x)
        k = 0

        while y % a == 0:
            y //= a
            k += 1

        if y != 1:
            return False

        if n > 0:
            return True

        return (x < 0) == (k % 2 == 1)

    return False
