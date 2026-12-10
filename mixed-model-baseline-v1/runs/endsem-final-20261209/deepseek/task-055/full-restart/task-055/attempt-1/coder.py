def fib(n: int):
    """Return n-th Fibonacci number.
    >>> fib(10)
    55
    >>> fib(1)
    1
    >>> fib(8)
    21
    """
    if n == 1 or n == 2:
        return 1

    a = 1
    b = 1
    for i in range(3, n + 1):
        next_value = a + b
        a = b
        b = next_value

    return b
