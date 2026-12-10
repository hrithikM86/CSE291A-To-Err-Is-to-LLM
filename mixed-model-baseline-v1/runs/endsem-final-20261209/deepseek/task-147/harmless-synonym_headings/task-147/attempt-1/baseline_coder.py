def get_max_triples(n):
    c0 = (n + 1) // 3
    c1 = n - c0

    def comb3(x):
        return x * (x - 1) * (x - 2) // 6

    return comb3(c0) + comb3(c1)
