import math

def triangle_area(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return -1
    if a + b <= c or a + c <= b or b + c <= a:
        return -1

    s = (a + b + c) / 2.0
    p = s * (s - a) * (s - b) * (s - c)
    p = max(0.0, p)
    area = math.sqrt(p)
    return round(area, 2)
