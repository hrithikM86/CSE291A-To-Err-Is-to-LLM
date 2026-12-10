def circular_shift(x, shift):
    if x == 0:
        return "0"

    sign = ""
    if x < 0:
        sign = "-"
        x = -x

    digits = str(x)
    n = len(digits)

    if shift == 0:
        return sign + digits

    shift %= n
    if shift == 0:
        return sign + digits

    return sign + digits[-shift:] + digits[:-shift]
