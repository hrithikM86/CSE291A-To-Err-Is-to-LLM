def rounded_avg(n, m):
    if n > m:
        return -1

    q, r = divmod(n + m, 2)

    if r == 0:
        rounded = q
    else:
        rounded = q if q % 2 == 0 else q + 1

    return bin(rounded)
