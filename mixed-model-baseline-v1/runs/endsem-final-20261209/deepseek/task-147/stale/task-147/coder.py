def get_max_triples(n):
    if n < 3:
        return 0
    c0 = (n + 1) // 3
    c1 = n - c0
    return c0 * (c0 - 1) * (c0 - 2) // 6 + c1 * (c1 - 1) * (c1 - 2) // 6
