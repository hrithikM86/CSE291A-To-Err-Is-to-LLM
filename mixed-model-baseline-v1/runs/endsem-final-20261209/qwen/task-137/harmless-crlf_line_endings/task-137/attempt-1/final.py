def compare_one(a, b):
    def convert_to_float(value):
        if isinstance(value, str):
            value = value.replace(',', '.')
            return float(value)
        return value

    if not (isinstance(a, (int, float, str)) and isinstance(b, (int, float, str))):
        return None

    a_float = convert_to_float(a)
    b_float = convert_to_float(b)

    if a_float == b_float:
        return None

    if a_float > b_float:
        return a
    else:
        return b
