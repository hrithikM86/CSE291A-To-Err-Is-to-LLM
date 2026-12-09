def skjkasdkd(lst):
    def is_prime(n):
        if n < 2:
            return False
        if n in (2, 3):
            return True
        if n % 2 == 0:
            return False
        divisor = 3
        while divisor * divisor <= n:
            if n % divisor == 0:
                return False
            divisor += 2
        return True

    largest_prime = None
    for value in lst:
        if is_prime(value):
            if largest_prime is None or value > largest_prime:
                largest_prime = value

    if largest_prime is None:
        return 0

    return sum(int(digit) for digit in str(largest_prime))
