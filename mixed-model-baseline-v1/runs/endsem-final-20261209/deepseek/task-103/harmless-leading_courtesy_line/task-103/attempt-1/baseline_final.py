def rounded_avg(n, m):
    if n > m:
        return -1

    total = n + m
    quotient, remainder = divmod(total, 2)

    if remainder == 0:
        rounded = quotient
    else:
        rounded = quotient if quotient % 2 == 0 else quotient + 1

    return bin(rounded)
