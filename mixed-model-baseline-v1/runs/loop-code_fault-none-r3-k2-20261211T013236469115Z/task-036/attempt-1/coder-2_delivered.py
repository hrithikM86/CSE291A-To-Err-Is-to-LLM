def fizz_buzz(n: int) -> int:
    if n < 1 or n > 10000:
        return 0  # Handle edge cases by returning 0 for invalid inputs

    count = 1
    for i in range(1, n):
        if i % 11 == 0 or i % 13 == 0:
            count += str(i).count('7')

    return count
