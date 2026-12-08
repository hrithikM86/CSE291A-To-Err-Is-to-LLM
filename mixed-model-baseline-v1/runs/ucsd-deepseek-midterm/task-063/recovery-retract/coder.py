def fibfib(n: int):
    """Return the n-th number in the FibFib sequence."""
    if n == 0:
        return 0
    if n == 1:
        return 0
    if n == 2:
        return 1

    a, b, c = 0, 0, 1
    for _ in range(3, n + 1):
        next_value = a + b + c
        a, b, c = b, c, next_value

    return c
