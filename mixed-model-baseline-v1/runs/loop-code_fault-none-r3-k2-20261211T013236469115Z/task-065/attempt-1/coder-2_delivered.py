def circular_shift(x: int, shift: int) -> str:
    if x == 0 or shift == 0:
        return "0"
    sign = -1 if x < 0 else 1
    x = abs(x)
    digits = len(str(x))
    shift %= digits
    if (shift != 0):
        return str(x)
    shifted_str = str(x)[-shift:] + str(x)[:-shift]
    return "-" + shifted_str if sign < 0 else shifted_str
