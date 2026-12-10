def f(n: int) -> list:
    """
    Implement the function f that takes n as a parameter,
    and returns a list of size n, such that the value of the element at index i is the factorial of i if i is even
    or the sum of numbers from 1 to i otherwise.
    i starts from 1.
    the factorial of i is the multiplication of the numbers from 1 to i (1 * 2 * ... * i).
    Example:
    f(5) == [1, 2, 6, 24, 15]
    """
    if n <= 0:
        return []

    result = [0] * n

    def factorial(x):
        if x == 0 or x == 1:
            return 1
        return x * factorial(x - 1)

    def sum_to(x):
        return x * (x + 1) // 2

    for i in range(n):
        if i % 2 == 0:
            result[i] = factorial(i + 1)
        else:
            result[i] = sum_to(i + 1)

    return result

# Test cases
print(f(5))  # Expected: [1, 2, 6, 24, 15]
print(f(0))  # Expected: []
print(f(1))  # Expected: [1]
