def f(n):
    def factorial(x):
        result = 1
        for k in range(1, x + 1):
            result *= k
        return result

    def sum_to(x):
        return x * (x + 1) // 2

    if n <= 0:
        return []

    return [
        factorial(i) if i % 2 == 0 else sum_to(i)
        for i in range(1, n + 1)
    ]
