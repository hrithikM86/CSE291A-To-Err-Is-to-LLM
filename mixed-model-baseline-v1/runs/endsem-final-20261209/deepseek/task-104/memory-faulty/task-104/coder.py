def unique_digits(x):
    return sorted(
        n for n in x
        if n > 0 and all(int(digit) % 2 == 1 for digit in str(n))
    )
