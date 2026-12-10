def count_nums(arr):
    count = 0
    for n in arr:
        if n == 0:
            continue
        if n > 0:
            digit_sum = sum(int(ch) for ch in str(n))
        else:
            digits = str(abs(n))
            digit_sum = -int(digits[0]) + sum(int(ch) for ch in digits[1:])
        if digit_sum > 0:
            count += 1
    return count
