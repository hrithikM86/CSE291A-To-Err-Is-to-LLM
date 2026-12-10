def compare_one(a, b):
    def to_number(value):
        if isinstance(value, (int, float)):
            return value
        if isinstance(value, str):
            return float(value.replace(",", "."))
        return value

    a_num = to_number(a)
    b_num = to_number(b)

    if a_num == b_num:
        return None
    if a_num > b_num:
        return a
    return b
