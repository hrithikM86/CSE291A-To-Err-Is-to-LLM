def compare_one(a, b):
    """
    Create a function that takes integers, floats, or strings representing
    real numbers, and returns the larger variable in its given variable type.
    Return None if the values are equal.
    Note: If a real number is represented as a string, the floating point might be . or ,
    """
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
