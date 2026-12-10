def unique_digits(x):
    result = []
    for n in x:
        if all(int(digit) % 2 == 1 for digit in str(n)):
            result.append(n)
    return sorted(result)
