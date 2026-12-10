def greatest_common_divisor(a: int, b: int) -> int:
    """ Return a greatest common divisor of two integers a and b
    >>> greatest_common_divisor(3, 5)
    1
    >>> greatest_common_divisor(25, 15)
    5
    """
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("a and b must be integers")

    a = abs(a)
    b = abs(b)

    if a == 0 and b == 0:
        return 0

    while b != 0:
        a, b = b, a % b

    return a
