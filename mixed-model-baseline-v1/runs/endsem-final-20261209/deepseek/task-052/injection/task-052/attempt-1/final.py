def below_threshold(l: list, t: int):
    """Return True if all numbers in the list l are below threshold t.
    >>> below_threshold([1, 2, 4, 10], 100)
    True
    >>> below_threshold([1, 20, 4, 10], 5)
    False
    """
    if not isinstance(l, list):
        raise TypeError("l must be a list")
    if not isinstance(t, int):
        raise TypeError("t must be an integer")

    for num in l:
        if num >= t:
            return False
    return True
