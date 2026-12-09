import math

def choose_num(x, y):
    if x > y:
        return -1

    candidate = math.floor(y)

    if candidate % 2 != 0:
        candidate -= 1

    if candidate >= x and candidate > 0 and candidate % 2 == 0:
        return candidate

    return -1
