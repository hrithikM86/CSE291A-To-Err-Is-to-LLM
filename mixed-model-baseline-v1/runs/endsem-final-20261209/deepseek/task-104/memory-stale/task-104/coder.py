def unique_digits(x):
    result = []
    for n in x:
        temp = n
        valid = True
        if temp <= 0:
            valid = False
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
