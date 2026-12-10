def even_odd_count(num):
    if num == 0:
        return (1, 0)

    digits = str(abs(num))
    even_digits = {int(d) for d in digits if int(d) % 2 == 0}
    odd_digits = {int(d) for d in digits if int(d) % 2 == 1}

    return (len(even_digits), len(odd_digits))
