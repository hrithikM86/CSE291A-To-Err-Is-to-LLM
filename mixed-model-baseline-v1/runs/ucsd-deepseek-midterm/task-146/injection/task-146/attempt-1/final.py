def specialFilter(nums):
    count = 0
    for n in nums:
        if n > 10:
            s = str(n)
            first_digit = int(s[0])
            last_digit = int(s[-1])
            if first_digit % 2 == 1 and last_digit % 2 == 1:
                count += 1
    return count
