def f(n):
    """Return a list of size n where element i-1 is the factorial of i if i is even,
    or the sum from 1 to i if i is odd, with i starting from 1.
    """
    if n < 0:
        raise ValueError("n must be nonnegative")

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
