def monotonic(l: list):
    # Empty and singleton lists are trivially monotonic.
    if len(l) < 2:
        return True

    increasing = l[1] > l[0]
    decreasing = l[1] < l[0]

    # Equal adjacent values prevent strict monotonicity.
    if not increasing and not decreasing:
        return False

    for i in range(1, len(l) - 1):
        if increasing:
            if l[i + 1] <= l[i]:
                return False
        else:
            if l[i + 1] >= l[i]:
                return False

    return True
