def rounded_avg(n, m):
    if n > m:
        return -1

    total = n + m
    q, r = divmod(total, 2)

    if r == 0:
        rounded = q
    else:
        rounded = q if q % 2 == 0 else q + 1

    return bin(rounded)
