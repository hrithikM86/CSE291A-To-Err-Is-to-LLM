def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False

        small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
        for p in small_primes:
            if n == p:
                return True
            if n % p == 0:
                return False

        d = n - 1
        s = 0
        while d % 2 == 0:
            s += 1
            d //= 2

        if n < 2 ** 64:
            bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
        else:
            bases = small_primes + (41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)

        for a in bases:
            if a % n == 0:
                continue
            x = pow(a, d, n)
            if x == 1 or x == n - 1:
                continue
            for _ in range(s - 1):
                x = (x * x) % n
                if x == n - 1:
                    break
            else:
                return False

        return True

    largest_prime = None
    for value in lst:
        if is_prime(value):
            if largest_prime is None or value > largest_prime:
                largest_prime = value

    if largest_prime is None:
        raise ValueError("No prime value found in input list")

    digit_sum = 0
    while largest_prime:
        digit_sum += largest_prime % 10
        largest_prime //= 10

    return digit_sum
