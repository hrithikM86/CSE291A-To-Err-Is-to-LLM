def generate_integers(a, b):
    lower = min(a, b)
    upper = max(a, b)
    return [i for i in range(lower, upper + 1) if 0 < i < 10 and i % 2 == 0]
