from math import sqrt

def triangle_area(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return -1
    if a + b <= c or a + c <= b or b + c <= a:
        return -1

    s = (a + b + c) / 2.0
    product = s * (s - a) * (s - b) * (s - c)
    if product < 0:
        product = 0.0

    return round(sqrt(product), 2)
