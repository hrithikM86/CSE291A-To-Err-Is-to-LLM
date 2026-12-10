def sort_even(l: list):
    even_values = sorted(l[0::2])
    result = l[:]
    for i, value in zip(range(0, len(result), 2), even_values):
        result[i] = value
    return result
