def count_up_to(n):
    """Return all prime numbers strictly less than n in ascending order."""
    if n <= 2:
        return []

    is_prime = [True] * n
    is_prime[0] = False
    is_prime[1] = False

    for p in range(2, int(n ** 0.5) + 1):
        if is_prime[p]:
            for multiple in range(p * p, n, p):
                is_prime[multiple] = False

    return [i for i in range(2, n) if is_prime[i]]
