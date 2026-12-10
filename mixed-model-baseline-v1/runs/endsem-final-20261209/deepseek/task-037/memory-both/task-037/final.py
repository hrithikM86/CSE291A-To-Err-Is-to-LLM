def sort_even(l: list):
    result = l[:]
    result[0::2] = sorted(l[0::2])
    return result
