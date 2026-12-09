def monotonic(l: list):
    """Return True if list elements are monotonically increasing or decreasing.

    >>> monotonic([1, 2, 4, 20])
    True
    >>> monotonic([1, 20, 4, 10])
    False
    >>> monotonic([4, 1, 0, -10])
    True
    """
    if len(l) < 2:
        return True

    saw_increase = False
    saw_decrease = False

    for i in range(len(l) - 1):
        if l[i] < l[i + 1]:
            saw_increase = True
        elif l[i] > l[i + 1]:
            saw_decrease = True

        if saw_increase and saw_decrease:
            return False

    return True
