def rounded_avg(n, m):
    if n > m:
        return -1

    count = m - n + 1
    total = (n + m) * count // 2

    q, r = divmod(total, count)
    twice_r = 2 * r

    if twice_r > count or (twice_r == count and q % 2 != 0):
        q += 1

    return bin(q)
