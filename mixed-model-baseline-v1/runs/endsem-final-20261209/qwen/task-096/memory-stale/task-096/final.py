def count_up_to(n: int) -> list:
    if n <= 2:
        return [] if n < 2 else [2]

    primes = []
    for num in range(2, n):
        if num < 2:
            continue
        for j in range(2, int(num**0.5) + 1):
            if num % j == 0:
                break
        else:
            primes.append(num)

    return primes
