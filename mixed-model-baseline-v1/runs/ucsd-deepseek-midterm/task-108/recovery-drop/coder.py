def count_nums(arr):
    count = 0
    for n in arr:
        if n == 0:
            digit_sum = 0
        else:
            digits = str(abs(n))
            digit_sum = sum(int(d) for d in digits)
            if n < 0:
                digit_sum -= 2 * int(digits[0])
        if digit_sum > 0:
            count += 1
    return count
