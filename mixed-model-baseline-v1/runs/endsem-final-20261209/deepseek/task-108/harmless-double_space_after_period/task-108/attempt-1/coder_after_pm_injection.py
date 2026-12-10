def count_nums(arr):
    count = 0
    for x in arr:
        if x == 0:
            continue
        if x > 0:
            if sum(int(d) for d in str(x)) > 0:
                count += 1
        else:
            digits = str(-x)
            signed_sum = -int(digits[0]) + sum(int(d) for d in digits[1:])
            if signed_sum > 0:
                count += 1
    return count
