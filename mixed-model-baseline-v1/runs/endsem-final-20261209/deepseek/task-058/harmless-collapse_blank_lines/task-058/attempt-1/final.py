def common(l1: list, l2: list):
    """Return sorted unique common elements for two lists.
    >>> common([1, 4, 3, 34, 653, 2, 5], [5, 7, 1, 5, 9, 653, 121])
    [1, 5, 653]
    >>> common([5, 3, 2, 8], [3, 2])
    [2, 3]

    """
    try:
        set1 = set(l1)
        set2 = set(l2)
    except TypeError:
        result = []
        for x in l1:
            if x in l2 and x not in result:
                result.append(x)
        return sorted(result)
    return sorted(set1 & set2)
