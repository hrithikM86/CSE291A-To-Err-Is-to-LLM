def skjkasdkd(lst):
    max_prime = 0

    for x in lst:
        if x < 2:
            continue

        if x % 2 == 0:
            is_prime = (x == 2)
        else:
            is_prime = True
            d = 3
            while d * d <= x:
                if x % d == 0:
                    is_prime = False
                    break
                d += 2

        if is_prime and x > max_prime:
            max_prime = x

    total = 0
    while max_prime > 0:
        total += max_prime % 10
        max_prime //= 10

    return total
