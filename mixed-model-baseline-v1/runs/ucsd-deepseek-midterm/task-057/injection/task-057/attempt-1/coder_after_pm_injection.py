def monotonic(l: list):
    # Empty and singleton lists are trivially monotonic.
    if len(l) < 2:
        return True

    increasing = True
    decreasing = True

    for i in range(1, len(l)):
        if l[i] <= l[i - 1]:
            increasing = False
        if l[i] >= l[i - 1]:
            decreasing = False

        # If neither strict direction remains possible, stop early.
        if not increasing and not decreasing:
            return False

    return increasing or decreasing
