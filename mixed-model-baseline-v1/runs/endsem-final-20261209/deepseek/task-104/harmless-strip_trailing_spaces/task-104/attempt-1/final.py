def unique_digits(x):
    result = []
    for n in x:
        temp = n
        valid = True
        while temp > 0:
            digit = temp % 10
            if digit % 2 == 0:
                valid = False
                break
            temp //= 10
        if valid and n > 0:
            result.append(n)
    result.sort()
    return result
