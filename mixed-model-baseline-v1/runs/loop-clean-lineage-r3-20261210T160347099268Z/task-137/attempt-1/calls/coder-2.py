def compare_one(a, b):
    def to_float(value):
        if isinstance(value, str):
            value = value.replace(',', '.')
            return float(value)
        return float(value)

    if not (isinstance(a, (int, float, str)) and isinstance(b, (int, float, str))):
        return None

    if isinstance(a, str):
        a = to_float(a)
    if isinstance(b, str):
        b = to_float(b)

    if a == b:
        return None

    if isinstance(a, str):
        return a
    if isinstance(b, str):
        return b

    return a if a > b else b
