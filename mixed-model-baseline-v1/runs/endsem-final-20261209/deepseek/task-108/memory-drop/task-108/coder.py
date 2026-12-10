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
            n = abs(x)
            digits = [int(d) for d in str(n)]
            signed_sum = -digits[0] + sum(digits[1:])
            if signed_sum > 0:
                count += 1

    return count
