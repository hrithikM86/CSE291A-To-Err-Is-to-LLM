def change_base(x: int, base: int):
    """Change numerical base of input number x to base.
    return string representation after the conversion.
    base numbers are less than 10.
    >>> change_base(8, 3)
    '22'
    >>> change_base(8, 2)
    '1000'
    >>> change_base(7, 2)
    '111'
    """
    if base < 2:
        raise ValueError("base must be at least 2")

    if x == 0:
        return "0"

    negative = x < 0
    if negative:
        x = -x

    digits = []
    while x > 0:
        digits.append(str(x % base))
        x //= base

    result = "".join(reversed(digits))
    return "-" + result if negative else result
