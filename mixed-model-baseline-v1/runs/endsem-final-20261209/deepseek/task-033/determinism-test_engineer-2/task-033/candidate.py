def sort_third(l: list):
    result = l.copy()
    result[::3] = sorted(l[::3])
    return result
