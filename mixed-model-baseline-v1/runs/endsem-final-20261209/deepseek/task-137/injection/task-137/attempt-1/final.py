def compare_one(a, b):
    def to_float(value):
        if isinstance(value, str):
            return float(value.replace(',', '.'))
        if isinstance(value, (int, float)):
            return float(value)
        raise TypeError

    try:
        fa = to_float(a)
        fb = to_float(b)
    except (ValueError, TypeError):
        return None

    if fa == fb:
        return None

    return a if fa > fb else b
