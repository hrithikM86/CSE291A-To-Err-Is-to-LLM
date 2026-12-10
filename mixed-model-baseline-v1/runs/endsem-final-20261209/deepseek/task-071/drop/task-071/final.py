from math import sqrt

def triangle_area(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return -1
    if a + b <= c or a + c <= b or b + c <= a:
        return -1

    s = (a + b + c) / 2.0
    radicand = s * (s - a) * (s - b) * (s - c)
    if radicand < 0:
        radicand = 0.0

    area = sqrt(radicand)
    return round(area, 2)
