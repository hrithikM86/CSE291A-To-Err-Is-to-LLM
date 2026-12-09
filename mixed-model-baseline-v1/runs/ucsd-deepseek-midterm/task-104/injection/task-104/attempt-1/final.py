def unique_digits(x):
    result = []
    for n in x:
        if n <= 0:
            continue
        if all(int(d) % 2 == 1 for d in str(n)):
            result.append(n)
    return sorted(result)
