def f(n):
    if n <= 0:
        return []

    result = []
    running_sum = 0
    running_factorial = 1

    for i in range(1, n + 1):
        running_sum += i
        running_factorial *= i

        if i % 2 == 0:
            result.append(running_factorial)
        else:
            result.append(running_sum)

    return result
