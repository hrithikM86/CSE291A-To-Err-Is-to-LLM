def fib(n: int):
    if n == 1 or n == 2:
        return 1

    prev = 1
    curr = 1

    for _ in range(3, n + 1):
        prev, curr = curr, prev + curr

    return curr
