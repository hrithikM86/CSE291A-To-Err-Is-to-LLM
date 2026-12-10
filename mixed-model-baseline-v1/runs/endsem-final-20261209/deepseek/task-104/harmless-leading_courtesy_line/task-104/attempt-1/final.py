def unique_digits(x):
    return sorted(n for n in x if n > 0 and all(int(d) % 2 == 1 for d in str(n)))
