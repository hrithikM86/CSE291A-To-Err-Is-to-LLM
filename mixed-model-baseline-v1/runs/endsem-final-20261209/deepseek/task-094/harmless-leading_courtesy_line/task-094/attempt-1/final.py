import math

def skjkasdkd(lst):
    max_prime = 0

    for x in lst:
        if x < 2:
            continue

        is_prime = True

        if x == 2:
            is_prime = True
        elif x % 2 == 0:
            is_prime = False
        else:
            limit = math.isqrt(x)
            d = 3
            while d <= limit:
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
