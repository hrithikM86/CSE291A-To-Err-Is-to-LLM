def get_odd_collatz(n):
    current = n
    odd_terms = set()

    while True:
        if current % 2 == 1:
            odd_terms.add(current)

        if current == 1:
            break

        if current % 2 == 0:
            current //= 2
        else:
            current = 3 * current + 1

    return sorted(odd_terms)
