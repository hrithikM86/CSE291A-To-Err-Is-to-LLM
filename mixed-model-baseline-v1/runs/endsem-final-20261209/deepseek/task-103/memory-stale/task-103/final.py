def rounded_avg(n, m):
    if n > m:
        return -1

    total = n + m
    q, r = divmod(total, 2)

    if r == 1 and q % 2 == 1:
        q += 1

    return bin(q)
