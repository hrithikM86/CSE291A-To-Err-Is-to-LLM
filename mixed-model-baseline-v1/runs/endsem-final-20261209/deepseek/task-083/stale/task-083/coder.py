def starts_one_ends(n):
    if n < 1:
        raise ValueError("n must be a positive integer")
    if n == 1:
        return 1
    return 18 * (10 ** (n - 2))
