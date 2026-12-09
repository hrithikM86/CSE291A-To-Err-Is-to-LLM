def generate_integers(a, b):
    if a > b:
        a, b = b, a
    start = max(1, a)
    end = min(9, b)
    if start > end:
        return []
    return [i for i in range(start, end + 1) if i % 2 == 0]
