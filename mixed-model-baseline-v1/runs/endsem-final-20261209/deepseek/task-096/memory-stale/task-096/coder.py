def count_up_to(n):
    """Return all primes p such that 0 <= p < n, in ascending order."""
    if n <= 2:
        return []

    is_prime = [True] * n
    is_prime[0] = False
    is_prime[1] = False

    p = 2
    while p * p < n:
        if is_prime[p]:
            for multiple in range(p * p, n, p):
                is_prime[multiple] = False
        p += 1

    return [i for i in range(n) if is_prime[i]]
