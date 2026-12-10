def compare_one(a, b):
    def is_valid_input(x):
        return isinstance(x, (int, float, str))

    def convert_to_float(s):
        s = s.replace(',', '.')
        return float(s)

    if not (is_valid_input(a) and is_valid_input(b)):
        return None

    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if a == b:
            return None
        return a if a > b else b

    if isinstance(a, str) and isinstance(b, (int, float)):
        a_float = convert_to_float(a)
        if a_float == b:
            return None
        return a if a_float > b else b

    if isinstance(a, (int, float)) and isinstance(b, str):
        b_float = convert_to_float(b)
        if a == b_float:
            return None
        return a if a > b_float else b

    if isinstance(a, str) and isinstance(b, str):
        a_float = convert_to_float(a)
        b_float = convert_to_float(b)
        if a_float == b_float:
            return None
        return a if a_float > b_float else b

    return None
