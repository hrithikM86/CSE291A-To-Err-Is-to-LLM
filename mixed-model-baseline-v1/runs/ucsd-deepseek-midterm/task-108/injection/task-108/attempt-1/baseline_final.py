def count_nums(arr):
    """
    Return the number of elements in arr whose signed digit sum is greater than 0.
    For negative numbers, the first digit is negative.
    """
    count = 0

    for n in arr:
        if n == 0:
            digit_sum = 0
        elif n > 0:
            digit_sum = 0
            value = n
            while value > 0:
                digit_sum += value % 10
                value //= 10
        else:
            value = -n
            digit_sum = 0
            most_significant = 0

            while value > 0:
                digit = value % 10
                digit_sum += digit
                most_significant = digit
                value //= 10

            digit_sum -= 2 * most_significant

        if digit_sum > 0:
            count += 1

    return count
