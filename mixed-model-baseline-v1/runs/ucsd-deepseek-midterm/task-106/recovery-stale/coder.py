def f(n):
    if n < 0:
        raise ValueError("n must be non-negative")

    result = []
    factorial = 1
    total = 0

    for i in range(1, n + 1):
        factorial *= i
        total += i

        if i % 2 == 0:
            result.append(factorial)
        else:
            result.append(total)

    return result
