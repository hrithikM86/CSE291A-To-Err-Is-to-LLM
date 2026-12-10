def generate_integers(a, b):
    lo = min(a, b)
    hi = max(a, b)
    return [digit for digit in (2, 4, 6, 8) if lo <= digit <= hi]
