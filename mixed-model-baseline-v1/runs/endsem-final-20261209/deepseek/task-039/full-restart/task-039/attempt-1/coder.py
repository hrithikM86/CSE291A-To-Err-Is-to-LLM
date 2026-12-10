def prime_fib(n: int):
    if n < 1:
        raise ValueError("n must be a positive integer")

    a, b = 0, 1
    count = 0

    while count < n:
        a, b = b, a + b
        v = a

        if v < 2:
            continue

        if v == 2 or v == 3:
            count += 1
            if count == n:
                return v
            continue

        if v % 2 == 0:
            continue

        is_prime = True
        d = 3
        while d * d <= v:
            if v % d == 0:
                is_prime = False
                break
            d += 2

        if is_prime:
            count += 1
            if count == n:
                return v

    return a
