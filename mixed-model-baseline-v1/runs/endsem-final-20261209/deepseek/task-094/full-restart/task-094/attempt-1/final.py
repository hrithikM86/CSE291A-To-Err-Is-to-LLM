from math import isqrt

def skjkasdkd(lst):
    largest_prime = None

    for x in lst:
        if x <= 1:
            continue
        if largest_prime is not None and x <= largest_prime:
            continue

        if x == 2:
            is_prime = True
        elif x % 2 == 0:
            is_prime = False
        else:
            is_prime = True
            for divisor in range(3, isqrt(x) + 1, 2):
                if x % divisor == 0:
                    is_prime = False
                    break

        if is_prime:
            largest_prime = x

    if largest_prime is None:
        return 0

    total = 0
    value = largest_prime
    while value > 0:
        total += value % 10
        value //= 10

    return total
