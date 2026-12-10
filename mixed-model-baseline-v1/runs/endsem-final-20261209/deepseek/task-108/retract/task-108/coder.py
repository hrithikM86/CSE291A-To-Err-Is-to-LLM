def count_nums(arr):
    count = 0
    for x in arr:
        if x == 0:
            continue
        if x > 0:
            digit_sum = sum(int(d) for d in str(x))
        else:
            n = abs(x)
            digits = str(n)
            digit_sum = -int(digits[0]) + sum(int(d) for d in digits[1:])
        if digit_sum > 0:
            count += 1
    return count
