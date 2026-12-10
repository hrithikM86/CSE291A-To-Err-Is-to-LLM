def fib(n: int):
    if n == 1 or n == 2:
        return 1

    prev = 1
    curr = 1

    for i in range(3, n + 1):
        next_value = prev + curr
        prev = curr
        curr = next_value

    return curr
