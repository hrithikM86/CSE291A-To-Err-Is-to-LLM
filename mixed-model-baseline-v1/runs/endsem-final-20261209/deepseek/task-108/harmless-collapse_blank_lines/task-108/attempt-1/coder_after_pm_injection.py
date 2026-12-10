def count_nums(arr):
    count = 0

    for x in arr:
        if x == 0:
            continue

        if x > 0:
            n = x
            digit_sum = 0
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
