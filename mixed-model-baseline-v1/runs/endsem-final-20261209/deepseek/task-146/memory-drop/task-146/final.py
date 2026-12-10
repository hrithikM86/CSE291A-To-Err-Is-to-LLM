def specialFilter(nums):
    """Return the number of elements greater than 10 whose first and last digits are odd."""
    count = 0
    odd_digits = {1, 3, 5, 7, 9}

    for num in nums:
        if num <= 10:
            continue

        last_digit = num % 10
        first_digit = num
        while first_digit >= 10:
            first_digit //= 10

        if first_digit in odd_digits and last_digit in odd_digits:
            count += 1

    return count
