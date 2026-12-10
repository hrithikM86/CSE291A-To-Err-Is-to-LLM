def generate_integers(a, b):
    lo = min(a, b)
    hi = max(a, b)
    return [d for d in range(2, 10, 2) if lo <= d <= hi]
