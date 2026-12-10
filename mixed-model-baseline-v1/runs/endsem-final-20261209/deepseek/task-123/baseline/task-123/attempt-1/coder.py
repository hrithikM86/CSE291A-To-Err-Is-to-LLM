def get_odd_collatz(n):
    odd_values = set()
    current = n

    while current != 1:
        if current % 2 == 1:
            odd_values.add(current)
            current = 3 * current + 1
        else:
            current = current // 2

    odd_values.add(1)
    return sorted(odd_values)
