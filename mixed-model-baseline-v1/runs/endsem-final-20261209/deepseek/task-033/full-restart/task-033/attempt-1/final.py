def sort_third(l: list):
    result = list(l)
    indices = [i for i in range(len(l)) if i % 3 == 0]
    values = [l[i] for i in indices]
    values.sort()
    for i, value in zip(indices, values):
        result[i] = value
    return result
