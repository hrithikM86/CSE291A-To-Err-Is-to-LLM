import math

def triangle_area(a, b, c):
    if a + b > c and a + c > b and b + c > a:
        s = (a + b + c) / 2
        p = s * (s - a) * (s - b) * (s - c)
        p = max(0.0, p)
        return round(math.sqrt(p), 2)
    return -1
