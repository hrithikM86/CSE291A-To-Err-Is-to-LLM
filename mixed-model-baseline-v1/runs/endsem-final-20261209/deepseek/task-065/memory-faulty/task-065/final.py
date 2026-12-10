def circular_shift(x, shift):
    sign = ""
    if x < 0:
        sign = "-"
        x = -x
    s = str(x)
    n = len(s)
    if shift > n:
        return sign + s[::-1]
    if shift == 0:
        return sign + s
    return sign + s[-shift:] + s[:-shift]
