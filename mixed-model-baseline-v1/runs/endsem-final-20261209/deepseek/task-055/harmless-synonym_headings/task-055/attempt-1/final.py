def fib(n: int):
    """Return n-th Fibonacci number.
    >>> fib(10)
    55
    >>> fib(1)
    1
    >>> fib(8)
    21
    """
    if n < 0:
        raise ValueError("n must be a non-negative integer")
    if n == 0:
        return 0
    if n == 1 or n == 2:
        return 1

    prev = 1
    curr = 1

    for _ in range(3, n + 1):
        prev, curr = curr, prev + curr

    return curr
