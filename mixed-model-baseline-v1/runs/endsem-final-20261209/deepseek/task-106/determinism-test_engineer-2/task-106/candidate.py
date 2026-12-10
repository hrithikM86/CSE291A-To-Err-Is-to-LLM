def f(n):
    result = []
    running_sum = 0
    running_factorial = 1

    for i in range(1, n + 1):
        running_sum += i
        running_factorial *= i

        if i % 2 == 1:
            result.append(running_sum)
        else:
            result.append(running_factorial)

    return result
