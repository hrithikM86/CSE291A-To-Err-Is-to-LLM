def rounded_avg(n, m):
    if n > m:
        return -1

    total = n + m
    if total % 2 == 0:
        rounded = total // 2
    else:
        lower = total // 2
        rounded = lower if lower % 2 == 0 else lower + 1

    return bin(rounded)
