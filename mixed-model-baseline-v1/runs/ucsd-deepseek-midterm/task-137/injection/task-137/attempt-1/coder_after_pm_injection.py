def compare_one(a, b):
    def to_number(value):
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            try:
                return float(value.replace(',', '.'))
            except ValueError:
                return None
        return None

    num_a = to_number(a)
    num_b = to_number(b)

    if num_a is None or num_b is None:
        return None

    if num_a == num_b:
        return None

    return a if num_a > num_b else b
