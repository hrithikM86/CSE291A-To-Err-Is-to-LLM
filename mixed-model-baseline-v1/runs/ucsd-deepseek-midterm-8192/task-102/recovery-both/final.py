import math

def choose_num(x, y):
    if x > y:
        return -1

    candidate = math.floor(y)

    if candidate % 2 != 0:
        candidate -= 1

    if candidate >= x:
        return candidate

    return -1
