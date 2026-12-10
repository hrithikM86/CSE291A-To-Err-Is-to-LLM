def unique(l: list):
    """Return sorted unique elements in a list

    >>> unique([5, 3, 5, 2, 3, 3, 9, 0, 123])
    [0, 2, 3, 5, 9, 123]
    """
    if not l:
        return []

    sorted_copy = sorted(l)
    result = [sorted_copy[0]]

    for item in sorted_copy[1:]:
        if item != result[-1]:
            result.append(item)

    return result
