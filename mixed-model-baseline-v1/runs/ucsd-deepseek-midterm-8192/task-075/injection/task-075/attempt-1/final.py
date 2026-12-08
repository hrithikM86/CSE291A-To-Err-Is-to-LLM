def is_multiply_prime(a):
    if a < 2:
        return False

    distinct_prime_factors = 0
    n = a
    divisor = 2

    while divisor * divisor <= n:
        if n % divisor == 0:
            distinct_prime_factors += 1
            while n % divisor == 0:
                n //= divisor
        divisor += 1

    if n > 1:
        distinct_prime_factors += 1

    return distinct_prime_factors == 3
