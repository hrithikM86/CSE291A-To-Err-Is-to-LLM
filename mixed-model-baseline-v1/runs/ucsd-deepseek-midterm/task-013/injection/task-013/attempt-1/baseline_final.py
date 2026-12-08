def greatest_common_divisor(a: int, b: int) -> int:
    """ Return a greatest common divisor of two integers a and b
    >>> greatest_common_divisor(3, 5)
    1
    >>> greatest_common_divisor(25, 15)
    5
    """
    if a == 0 and b == 0:
        return 0

    x = abs(a)
    y = abs(b)

    while y != 0:
        x, y = y, x % y

    return x
