def count_up_to(n):
    if n <= 2:
        return []

    is_prime = [True] * n
    is_prime[0] = False
    is_prime[1] = False

    p = 2
    while p * p < n:
        if is_prime[p]:
            multiple = p * p
            while multiple < n:
                is_prime[multiple] = False
                multiple += p
        p += 1

    return [i for i in range(2, n) if is_prime[i]]
