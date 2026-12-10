def count_nums(arr):
    count = 0
    for x in arr:
        if x == 0:
            continue
        if x > 0:
            if sum(int(d) for d in str(x)) > 0:
                count += 1
        else:
            n = abs(x)
            digits = [int(d) for d in str(n)]
            signed_sum = sum(digits) - 2 * digits[0]
            if signed_sum > 0:
                count += 1
    return count
