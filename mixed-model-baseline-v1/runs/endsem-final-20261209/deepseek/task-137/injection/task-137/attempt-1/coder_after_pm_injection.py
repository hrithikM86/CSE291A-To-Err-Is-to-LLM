def compare_one(a, b):
    def to_float(value):
        if isinstance(value, str):
            return float(value.replace(',', '.'))
        if isinstance(value, (int, float)):
            return float(value)
        return None

    try:
        fa = to_float(a)
        fb = to_float(b)
    except (ValueError, TypeError):
        return None

    if fa is None or fb is None:
        return None

    if fa == fb:
        return None

    return fa if fa > fb else fb
