import math

def truncate_number(number: float) -> float:
    integer_part = math.floor(number)
    decimal_part = number - integer_part
    if decimal_part == 1.0:
        decimal_part = 0.0
    return decimal_part
