def fib(n: int):
    """Return n-th Fibonacci number."""
    if n < 0:
        raise ValueError("n must be non-negative")
    if n == 0:
        return 0

    prev, curr = 0, 1
    for _ in range(n):
        prev, curr = curr, prev + curr
    return prev
