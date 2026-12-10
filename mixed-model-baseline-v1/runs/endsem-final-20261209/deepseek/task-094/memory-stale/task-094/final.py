def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False
        d = 3
        while d * d <= n:
            if n % d == 0:
                return False
            d += 2
        return True

    largest_prime = 0
    for value in lst:
        if is_prime(value) and value > largest_prime:
            largest_prime = value

    return sum(int(digit) for digit in str(largest_prime))
