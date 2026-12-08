from typing import List


def factorize(n: int) -> List[int]:
    if n <= 1:
        return []

    factors: List[int] = []
    divisor = 2

    while divisor * divisor <= n:
        while n % divisor == 0:
            factors.append(divisor)
            n //= divisor
        divisor += 1

    if n > 1:
        factors.append(n)

    return factors
