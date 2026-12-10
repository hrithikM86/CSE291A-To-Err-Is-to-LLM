import math

def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        limit = math.isqrt(n)
        for i in range(3, limit + 1, 2):
            if n % i == 0:
                return False
        return True

    largest_prime = None
    for value in lst:
        if is_prime(value):
            if largest_prime is None or value > largest_prime:
                largest_prime = value

    if largest_prime is None:
        return 0

    return sum(int(digit) for digit in str(largest_prime))
