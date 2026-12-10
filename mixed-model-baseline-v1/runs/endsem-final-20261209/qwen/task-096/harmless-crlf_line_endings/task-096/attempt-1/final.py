import math

def count_up_to(n: int) -> list:
    if n < 2:
        return []
    
    primes = []
    for i in range(2, n):
        if all(i % j != 0 for j in range(2, int(math.sqrt(i)) + 1)):
            primes.append(i)
    
    return primes
