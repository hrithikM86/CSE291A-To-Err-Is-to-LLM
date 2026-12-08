def compare_one(a, b):
    def is_valid(x):
        return isinstance(x, (int, float, str)) and not isinstance(x, bool)

    if not is_valid(a) or not is_valid(b):
        return None

    def to_float(x):
        if isinstance(x, str):
            return float(x.replace(',', '.'))
        return float(x)

    try:
        fa = to_float(a)
        fb = to_float(b)
    except (ValueError, TypeError):
        return None

    if fa == fb:
        return None

    return a if fa > fb else b
