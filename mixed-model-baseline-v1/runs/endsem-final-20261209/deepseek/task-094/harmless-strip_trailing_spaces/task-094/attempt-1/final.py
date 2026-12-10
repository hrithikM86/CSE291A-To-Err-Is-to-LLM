import math

def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False
        if n % 2 == 0:
            return n == 2
        limit = math.isqrt(n)
        for d in range(3, limit + 1, 2):
            if n % d == 0:
                return False
        return True

    max_prime = 0
    for x in lst:
        if is_prime(x) and x > max_prime:
            max_prime = x

    return sum(int(d) for d in str(max_prime))
