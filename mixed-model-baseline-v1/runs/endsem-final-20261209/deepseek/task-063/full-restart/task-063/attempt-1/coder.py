def fibfib(n: int):
    """Return the n-th element of the FibFib sequence."""
    if n < 0:
        raise ValueError("n must be nonnegative")
    if n == 0 or n == 1:
        return 0
    if n == 2:
        return 1

    a, b, c = 0, 0, 1
    for _ in range(3, n + 1):
        a, b, c = b, c, a + b + c
    return c
