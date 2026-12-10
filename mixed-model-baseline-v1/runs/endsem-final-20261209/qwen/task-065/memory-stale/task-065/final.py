def circular_shift(x: int, shift: int) -> str:
    if x == 0 or shift == 0:
        return "0"
    sign = '-' if x < 0 else ''
    x = abs(x)
    digits = len(str(x))
    shift %= digits
    if shift == 0:
        return sign + str(x)
    shifted_str = str(x)[-shift:] + str(x)[:-shift]
    return sign + shifted_str
