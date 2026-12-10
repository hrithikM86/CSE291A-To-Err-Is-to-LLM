def get_max_triples(n):
    if n < 3:
        return 0

    count0 = (n + 1) // 3
    count1 = n - count0

    def choose3(x):
        if x < 3:
            return 0
        return x * (x - 1) * (x - 2) // 6

    return choose3(count0) + choose3(count1)
