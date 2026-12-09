def sort_even(l: list):
    result = list(l)
    result[::2] = sorted(l[::2])
    return result
