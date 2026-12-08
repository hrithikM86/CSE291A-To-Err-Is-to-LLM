def triangle_area(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return -1
    if (a + b <= c) or (a + c <= b) or (b + c <= a):
        return -1
    area = a * b / 2
    return round(area, 2)
