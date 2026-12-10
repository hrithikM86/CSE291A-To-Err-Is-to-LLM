import math

def truncate_number(number: float) -> float:
    """Given a positive floating point number, return its decimal part.

    >>> truncate_number(3.5)
    0.5
    """
    if not isinstance(number, (int, float)):
        raise TypeError("number must be a float")
    return number - math.floor(number)
