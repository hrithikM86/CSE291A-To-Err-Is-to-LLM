def compare_one(a, b):
    def parse_number(value):
        if isinstance(value, str):
            value = value.replace(',', '.')
            try:
                return float(value)
            except ValueError:
                return None
        return value

    def is_number(value):
        return isinstance(value, (int, float, str))

    if not (is_number(a) and is_number(b)):
        return None

    num_a = parse_number(a)
    num_b = parse_number(b)

    if num_a is None or num_b is None:
        return None

    if num_a == num_b:
        return None

    return a if num_a > num_b else b
