def right_angle_triangle(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return False
    if a + b <= c or a + c <= b or b + c <= a:
        return False
    sides = sorted((a, b, c))
    return sides[0] * sides[0] + sides[1] * sides[1] == sides[2] * sides[2]
