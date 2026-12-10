def count_nums(arr):
    count = 0
    for x in arr:
        if x == 0:
            continue
        if x > 0:
            n = x
            digit_sum = 0
            while n > 0:
                digit_sum += n % 10
                n //= 10
            if digit_sum > 0:
                count += 1
        else:
            n = -x
            digits = []
            while n > 0:
                digits.append(n % 10)
                n //= 10
            signed_sum = -digits[-1] + sum(digits[:-1])
            if signed_sum > 0:
                count += 1
    return count
