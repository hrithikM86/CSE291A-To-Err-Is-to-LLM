def can_arrange(arr):
    """Return the largest index of an element that is smaller than the
    element immediately preceding it, or -1 if no such element exists.
    """
    for i in range(len(arr) - 1, 0, -1):
        if arr[i] < arr[i - 1]:
            return i
    return -1
