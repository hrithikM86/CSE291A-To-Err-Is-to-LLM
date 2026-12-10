def circular_shift(x, shift):
    """Circular shift the digits of the integer x, shift the digits right by shift
    and return the result as a string.
    If shift > number of digits, return digits reversed.
    >>> circular_shift(12, 1)
    "21"
    >>> circular_shift(12, 2)
    "12"
    """
    s = str(x)
    d = len(s)

    if shift > d:
        return s[::-1]
    if shift == 0 or shift == d:
        return s

    return s[-shift:] + s[:-shift]
