def count_nums(arr):
    count = 0
    for x in arr:
        if x == 0:
            continue
        if x > 0:
            digit_sum = sum(int(d) for d in str(x))
            if digit_sum > 0:
                count += 1
        else:
            digits = str(abs(x))
            digit_sum = sum(int(d) for d in digits)
            leading_digit = int(digits[0])
            signed_sum = digit_sum - 2 * leading_digit
            if signed_sum > 0:
                count += 1
    return count
