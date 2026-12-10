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

    result = []
    for i in range(1, n + 1):
        if i % 2 == 0:
            result.append(factorial(i))
        else:
            result.append(sum_to(i))
    return result
