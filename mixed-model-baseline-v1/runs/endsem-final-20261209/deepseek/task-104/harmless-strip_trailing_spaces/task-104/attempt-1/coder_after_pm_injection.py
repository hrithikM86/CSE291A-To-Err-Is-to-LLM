def unique_digits(x):
    result = []
    for n in x:
        if n == 0:
            continue
        temp = n
        valid = True
        while temp > 0:
            digit = temp % 10
            if digit % 2 == 0:
                valid = False
                break
            temp //= 10
        if valid:
            result.append(n)
    result.sort()
    return result
