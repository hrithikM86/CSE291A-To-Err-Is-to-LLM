def count_nums(arr):
    count = 0
    for num in arr:
        if num < 0:
            digits = str(-num)
            digit_sum = -int(digits[0]) + sum(int(d) for d in digits[1:])
        else:
            digit_sum = sum(int(d) for d in str(num))
        if digit_sum > 0:
            count += 1
    return count
