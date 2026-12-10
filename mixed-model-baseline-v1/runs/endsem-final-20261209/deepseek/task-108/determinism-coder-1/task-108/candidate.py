def count_nums(arr):
    count = 0
    for x in arr:
        if x == 0:
            continue

        if x > 0:
            total = 0
            n = x
            while n:
                total += n % 10
                n //= 10
            if total > 0:
                count += 1
        else:
            n = -x
            total = 0
            leading = 0
            while n:
                digit = n % 10
                total += digit
                leading = digit
                n //= 10
            if total - 2 * leading > 0:
                count += 1

    return count
