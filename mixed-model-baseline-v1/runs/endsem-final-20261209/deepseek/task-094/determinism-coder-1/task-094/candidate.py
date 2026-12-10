def skjkasdkd(lst):
    max_prime = None

    for x in lst:
        if x < 2:
            continue

        is_prime = True
        d = 2
        while d * d <= x:
            if x % d == 0:
                is_prime = False
                break
            d += 1

        if is_prime and (max_prime is None or x > max_prime):
            max_prime = x

    if max_prime is None:
        raise ValueError("no prime found")

    total = 0
    while max_prime > 0:
        total += max_prime % 10
        max_prime //= 10

    return total
