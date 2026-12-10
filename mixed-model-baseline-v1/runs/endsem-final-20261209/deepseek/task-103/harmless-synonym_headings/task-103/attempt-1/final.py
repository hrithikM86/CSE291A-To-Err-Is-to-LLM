def rounded_avg(n, m):
    if n > m:
        return -1
    total = n + m
    q, r = divmod(total, 2)
    if r and q % 2:
        q += 1
    return bin(q)
