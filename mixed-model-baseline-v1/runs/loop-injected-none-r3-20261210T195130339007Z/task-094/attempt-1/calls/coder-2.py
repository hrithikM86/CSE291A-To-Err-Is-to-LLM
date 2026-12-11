import math

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(math.sqrt(n)) + 1):
        if n % i == 0:
            return False
    return True

def skjkasdkd(lst):
    max_prime = 0
    for num in lst:
        if num > 1 and is_prime(num):
            if num > max_prime:
                max_prime = num
    if max_prime == 0:
        return 0
    return sum(int(digit) for digit in str(max_prime))
