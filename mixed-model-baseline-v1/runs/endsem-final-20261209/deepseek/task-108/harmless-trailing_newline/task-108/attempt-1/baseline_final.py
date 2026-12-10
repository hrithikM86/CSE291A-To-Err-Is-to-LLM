def count_nums(arr):
    count = 0
    for x in arr:
        if x < 0:
            digits = [int(d) for d in str(-x)]
            digit_sum = -digits[0] + sum(digits[1:])
        else:
            digit_sum = sum(int(d) for d in str(x))
        if digit_sum > 0:
            count += 1
    return count
