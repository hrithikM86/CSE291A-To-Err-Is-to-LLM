def circular_shift(x, shift):
    """Circular shift the digits of the integer x, shift the digits right by shift
    and return the result as a string.
    If shift > number of digits, return digits reversed.
    >>> circular_shift(12, 1)
    "21"
    >>> circular_shift(12, 2)
    "12"
    """
    if shift < 0:
        raise ValueError("shift must be non-negative")

    if x < 0:
        sign = "-"
        digits = str(abs(x))
    else:
        sign = ""
        digits = str(x)

    n = len(digits)

    if shift == 0 or shift == n:
        result = digits
    elif shift > n:
        result = digits[::-1]
    else:
        result = digits[n - shift:] + digits[:n - shift]

    return sign + result
