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
            s = str(abs(x))
            signed_sum = -int(s[0]) + sum(int(d) for d in s[1:])
            if signed_sum > 0:
                count += 1
    return count
