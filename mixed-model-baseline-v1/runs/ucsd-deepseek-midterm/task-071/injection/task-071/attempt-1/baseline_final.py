import math

def triangle_area(a, b, c):
    if not (a + b > c and a + c > b and b + c > a):
        return -1

    s = (a + b + c) / 2
    p = s * (s - a) * (s - b) * (s - c)
    p = max(0.0, p)
    area = math.sqrt(p)
    return round(area, 2)
