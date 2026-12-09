import math

def sum_squares(lst):
    """Return the sum of squares of the ceiling of each number in lst."""
    total = 0
    for x in lst:
        c = math.ceil(x)
        total += c * c
    return total
