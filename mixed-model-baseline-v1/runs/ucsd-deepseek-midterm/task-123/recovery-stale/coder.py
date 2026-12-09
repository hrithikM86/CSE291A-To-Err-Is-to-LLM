def get_odd_collatz(n):
    odd_numbers = []
    current = n

    while current != 1:
        if current % 2 == 1:
            odd_numbers.append(current)
            current = 3 * current + 1
        else:
            current //= 2

    odd_numbers.append(1)
    odd_numbers.sort()
    return odd_numbers
