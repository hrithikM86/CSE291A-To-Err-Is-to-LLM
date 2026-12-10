def greatest_common_divisor(a: int, b: int) -> int:
    """
    Return a greatest common divisor of two integers a and b
    >>> greatest_common_divisor(3, 5)
    1
    >>> greatest_common_divisor(25, 15)
    5
    """
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("Both inputs must be integers")

    if a == 0 and b == 0:
        return 0

    a, b = abs(a), abs(b)

    def gcd_helper(x: int, y: int) -> int:
        if y == 0:
            return x
        return gcd_helper(y, x % y)

    return gcd_helper(a, b)
