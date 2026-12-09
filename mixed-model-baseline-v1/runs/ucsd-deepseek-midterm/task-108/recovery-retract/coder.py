def count_nums(arr):
    count = 0
    for n in arr:
        if n == 0:
            digit_sum = 0
        elif n > 0:
            digit_sum = sum(int(ch) for ch in str(n))
        else:
            digits = [int(ch) for ch in str(-n)]
            digit_sum = -digits[0] + sum(digits[1:])
        if digit_sum > 0:
            count += 1
    return count
