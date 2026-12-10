import math

def choose_num(x, y):
    """Return the biggest even integer in [x, y], or -1 if none exists."""
    if x > y:
        return -1

    candidate = math.floor(y)

    if candidate % 2 != 0:
        candidate -= 1

    if candidate >= x:
        return candidate

    return -1
