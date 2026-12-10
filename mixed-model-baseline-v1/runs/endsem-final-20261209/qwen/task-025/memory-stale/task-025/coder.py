from typing import List
import math

def factorize(n: int) -> List[int]:
    if not isinstance(n, int) or n <= 0:
        raise ValueError("Input must be a positive integer")
    
    factors = []
    # Handle edge cases
    if n == 0:
        return factors
    if n == 1:
        return [1]
    
    # Factorization algorithm
    for i in range(2, int(math.sqrt(n)) + 1):
        while n % i == 0:
            factors.append(i)
            n //= i
    
    if n > 1:
        factors.append(n)
    
    return factors
