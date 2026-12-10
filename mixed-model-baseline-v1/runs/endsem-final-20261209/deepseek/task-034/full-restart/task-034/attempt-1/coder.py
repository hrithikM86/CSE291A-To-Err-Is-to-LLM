def unique(l: list):
    """Return sorted unique elements in a list
    >>> unique([5, 3, 5, 2, 3, 3, 9, 0, 123])
    [0, 2, 3, 5, 9, 123]
    """
    if not l:
        return []

    sorted_items = sorted(l)
    result = [sorted_items[0]]

    for item in sorted_items[1:]:
        if item != result[-1]:
            result.append(item)

    return result
