import math

def sum_squares(lst):
    total = 0
    for x in lst:
        c = math.ceil(x)
        total += c * c
    return total
