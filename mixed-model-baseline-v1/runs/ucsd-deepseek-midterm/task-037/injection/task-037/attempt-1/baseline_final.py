def sort_even(l: list):
    result = l[:]
    result[::2] = sorted(l[::2])
    return result
