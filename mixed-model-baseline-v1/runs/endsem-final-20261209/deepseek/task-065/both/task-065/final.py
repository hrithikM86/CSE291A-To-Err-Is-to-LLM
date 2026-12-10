def circular_shift(x, shift):
    s = str(x)
    d = len(s)
    if shift > d:
        return s[::-1]
    if shift == 0 or shift == d:
        return s
    return s[-shift:] + s[:-shift]
