def get_max_triples(n):
    count_zero = (n + 1) // 3
    count_one = n - count_zero

    triples_zero = count_zero * (count_zero - 1) * (count_zero - 2) // 6
    triples_one = count_one * (count_one - 1) * (count_one - 2) // 6

    return triples_zero + triples_one
