def count_up_to(n: int) -> list:
    def is_prime(num: int) -> bool:
        if num < 2:
            return False
        for j in range(2, int(num**0.5) + 1):
            if num % j == 0:
                return False
        return True

    primes = []
    for i in range(2, n):
        if is_prime(i):
            primes.append(i)
    return primes
