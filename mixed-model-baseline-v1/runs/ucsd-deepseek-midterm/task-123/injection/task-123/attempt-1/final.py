def get_odd_collatz(n):
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer")

    odd_numbers = set()
    current = n

    while current != 1:
        if current % 2 == 1:
            odd_numbers.add(current)
            current = 3 * current + 1
        else:
            current //= 2

    odd_numbers.add(1)
    return sorted(odd_numbers)
