def largest_prime_factor(n: int):
    remaining = n
    largest = 1

    while remaining % 2 == 0:
        remaining //= 2
        largest = 2

    d = 3
    while d * d <= remaining:
        if remaining % d == 0:
            while remaining % d == 0:
                remaining //= d
            largest = d
        d += 2

    if remaining > 1:
        largest = remaining

    return largest
