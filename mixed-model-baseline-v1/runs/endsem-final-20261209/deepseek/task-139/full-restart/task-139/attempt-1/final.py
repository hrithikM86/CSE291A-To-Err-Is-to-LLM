def special_factorial(n):
    """Return the Brazilian factorial of n: n! * (n-1)! * ... * 1!."""
    current_factorial = 1
    result = 1
    for i in range(1, n + 1):
        current_factorial *= i
        result *= current_factorial
    return result
