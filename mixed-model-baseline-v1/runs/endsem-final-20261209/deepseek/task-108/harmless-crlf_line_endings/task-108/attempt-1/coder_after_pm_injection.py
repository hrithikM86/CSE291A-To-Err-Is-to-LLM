def count_nums(arr):
    """
    Write a function count_nums which takes an array of integers and returns
    the number of elements which has a sum of digits > 0.
    If a number is negative, then its first signed digit will be negative:
    e.g. -123 has signed digits -1, 2, and 3.
    >>> count_nums([]) == 0
    >>> count_nums([-1, 11, -11]) == 1
    >>> count_nums([1, 1, 2]) == 3
    """
    count = 0

    for x in arr:
        if x == 0:
            continue

        if x > 0:
            digit_sum = 0
            n = x
            while n > 0:
                digit_sum += n % 10
                n //= 10
            if digit_sum > 0:
                count += 1
        else:
            n = -x
            digit_sum = 0
            leading_digit = 0

            while n > 0:
                digit = n % 10
                digit_sum += digit
                leading_digit = digit
                n //= 10

            signed_digit_sum = digit_sum - 2 * leading_digit
            if signed_digit_sum > 0:
                count += 1

    return count
