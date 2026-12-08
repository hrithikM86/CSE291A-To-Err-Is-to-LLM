def unique(l: list):
    """Return sorted unique elements in a list
    >>> unique([5, 3, 5, 2, 3, 3, 9, 0, 123])
    [0, 2, 3, 5, 9, 123]
    """
    sorted_list = sorted(l)
    result = []
    for x in sorted_list:
        if not result or x != result[-1]:
            result.append(x)
    return result
