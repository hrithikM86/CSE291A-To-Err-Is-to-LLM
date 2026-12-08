def special_factorial(n):
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer")

    result = 1
    current_factorial = 1

    for i in range(1, n + 1):
        current_factorial *= i
        result *= current_factorial

    return result
