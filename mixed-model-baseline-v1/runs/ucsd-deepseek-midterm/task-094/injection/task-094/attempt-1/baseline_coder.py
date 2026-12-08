def skjkasdkd(lst):
    def is_prime(x):
        if x <= 1:
            return False
        if x == 2:
            return True
        if x % 2 == 0:
            return False
        d = 3
        while d * d <= x:
            if x % d == 0:
                return False
            d += 2
        return True

    largest_prime = None

    for x in lst:
        if is_prime(x):
            if largest_prime is None or x > largest_prime:
                largest_prime = x

    if largest_prime is None:
        return None

    total = 0
    while largest_prime > 0:
        total += largest_prime % 10
        largest_prime //= 10

    return total
