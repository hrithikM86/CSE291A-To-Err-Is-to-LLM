def circular_shift(x, shift):
    sign = ""
    if x < 0:
        sign = "-"
        x = -x

    digits = str(x)
    n = len(digits)

    if shift > n:
        return sign + digits[::-1]

    shift %= n
    if shift == 0:
        return sign + digits

    return sign + digits[-shift:] + digits[:-shift]
