def is_multiply_prime(a):
    """Return True if a is the product of exactly 3 prime numbers."""
    if a <= 1:
        return False

    count = 0
    divisor = 2

    while divisor * divisor <= a:
        while a % divisor == 0:
            count += 1
            a //= divisor
            if count > 3:
                return False
        divisor += 1

    if a > 1:
        count += 1

    return count == 3
