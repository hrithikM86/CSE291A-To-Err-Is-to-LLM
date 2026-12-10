def count_nums(arr):
    """
    Return the number of elements whose signed digit sum is greater than 0.
    For negative numbers, the first digit is negative.
    """
    count = 0

    for x in arr:
        if x == 0:
            continue

        if x > 0:
            digit_sum = 0
            n = x
            while n:
                digit_sum += n % 10
                n //= 10
            if digit_sum > 0:
                count += 1
        else:
            n = -x

            leading = n
            while leading >= 10:
                leading //= 10

            digit_sum = 0
            m = n
            while m:
                digit_sum += m % 10
                m //= 10

            signed_digit_sum = digit_sum - 2 * leading
            if signed_digit_sum > 0:
                count += 1

    return count
