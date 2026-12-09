def rounded_avg(n, m):
    if n > m:
        return -1

    total = n + m
    if total % 2 == 0:
        rounded = total // 2
    else:
        floor = total // 2
        rounded = floor if floor % 2 == 0 else floor + 1

    return bin(rounded)
