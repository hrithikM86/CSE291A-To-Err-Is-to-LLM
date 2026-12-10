def can_arrange(arr):
    """Return the largest index of an element that is smaller than the
    element immediately preceding it, or -1 if no such element exists.
    """
    result = -1
    for i in range(1, len(arr)):
        if arr[i] < arr[i - 1]:
            result = i
    return result
