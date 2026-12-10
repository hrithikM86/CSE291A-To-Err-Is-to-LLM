def count_nums(arr):
    count = 0
    for x in arr:
        if x > 0:
            digit_sum = sum(int(d) for d in str(x))
            if digit_sum > 0:
                count += 1
        elif x < 0:
            n = abs(x)
            digits = str(n)
            digit_sum = sum(int(d) for d in digits)
            leading_digit = int(digits[0])
            signed_digit_sum = digit_sum - 2 * leading_digit
            if signed_digit_sum > 0:
                count += 1
    return count
