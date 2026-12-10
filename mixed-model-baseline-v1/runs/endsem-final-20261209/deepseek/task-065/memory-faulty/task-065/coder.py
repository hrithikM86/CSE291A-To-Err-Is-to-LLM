def circular_shift(x, shift):
    if x == 0 or shift == 0:
        return "0"
    if x < 0:
        sign = "-"
        x = -x
    else:
        sign = ""
    s = str(x)
    n = len(s)
    if shift > n:
        shift = shift % n
    return sign + s[-shift:] + s[:-shift]
