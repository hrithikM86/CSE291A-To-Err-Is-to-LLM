import math

def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False
        if n in (2, 3):
            return True
        if n % 2 == 0 or n % 3 == 0:
            return False
        limit = math.isqrt(n)
        i = 5
        while i <= limit:
            if n % i == 0 or n % (i + 2) == 0:
                return False
            i += 6
        return True

    largest_prime = None
    for value in lst:
        if is_prime(value):
            if largest_prime is None or value > largest_prime:
                largest_prime = value

    if largest_prime is None:
        return 0

    return sum(int(digit) for digit in str(largest_prime))
