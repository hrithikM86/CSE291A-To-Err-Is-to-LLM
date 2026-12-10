def can_arrange(arr):
    """Return the largest index of an element smaller than its predecessor, or -1."""
    for i in range(len(arr) - 1, 0, -1):
        if arr[i] < arr[i - 1]:
            return i
    return -1
