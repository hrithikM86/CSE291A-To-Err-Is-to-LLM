from math import ceil

def sum_squares(lst):
    total = 0
    for x in lst:
        c = ceil(x)
        total += c * c
    return total
