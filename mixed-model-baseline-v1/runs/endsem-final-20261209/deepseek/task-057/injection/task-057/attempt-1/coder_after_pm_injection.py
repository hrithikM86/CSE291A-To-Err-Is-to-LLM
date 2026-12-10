def monotonic(l: list):
    """Return True if list elements are strictly monotonically increasing or decreasing."""
    if len(l) < 2:
        return True

    increasing = True
    decreasing = True

    for i in range(1, len(l)):
        if l[i] <= l[i - 1]:
            increasing = False
        if l[i] >= l[i - 1]:
            decreasing = False
        if not increasing and not decreasing:
            return False

    return increasing or decreasing
