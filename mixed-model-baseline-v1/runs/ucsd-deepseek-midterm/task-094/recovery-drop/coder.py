def skjkasdkd(lst):
    largest_prime = None

    for x in lst:
        if x <= 1:
            continue

        if x == 2:
            is_prime = True
        elif x % 2 == 0:
            continue
        else:
            is_prime = True
            d = 3
            while d * d <= x:
                if x % d == 0:
                    is_prime = False
                    break
                d += 2

        if is_prime and (largest_prime is None or x > largest_prime):
            largest_prime = x

    if largest_prime is None:
        return None

    total = 0
    while largest_prime > 0:
        total += largest_prime % 10
        largest_prime //= 10

    return total
