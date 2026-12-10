def special_factorial(n):
    if not isinstance(n, int) or isinstance(n, bool):
        raise ValueError("n must be a positive integer")
    if n <= 0:
        raise ValueError("n must be a positive integer")

    result = 1
    factorial = 1
    for i in range(1, n + 1):
        factorial *= i
        result *= factorial
    return result
