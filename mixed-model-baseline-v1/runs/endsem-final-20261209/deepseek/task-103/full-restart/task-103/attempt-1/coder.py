def rounded_avg(n, m):
    if n > m:
        return -1
    q, r = divmod(n + m, 2)
    if r == 1 and q % 2 == 1:
        q += 1
    return bin(q)
