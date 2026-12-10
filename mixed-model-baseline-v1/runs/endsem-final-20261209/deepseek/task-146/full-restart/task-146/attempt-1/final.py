def specialFilter(nums):
    """Return the count of numbers greater than 10 whose first and last digits are odd."""
    count = 0
    for num in nums:
        if num <= 10:
            continue

        last = num % 10
        if last % 2 == 0:
            continue

        first = num
        while first >= 10:
            first //= 10

        if first % 2 == 0:
            continue

        count += 1

    return count
