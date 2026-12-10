def fib4(n: int):
    """Compute the n-th element of the Fib4 sequence without recursion."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n < 4:
        return (0, 0, 2, 0)[n]

    a, b, c, d = 0, 0, 2, 0
    for _ in range(4, n + 1):
        a, b, c, d = b, c, d, a + b + c + d
    return d
