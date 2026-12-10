def right_angle_triangle(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return False
    if a + b <= c or a + c <= b or b + c <= a:
        return False
    x, y, z = sorted((a, b, c))
    return x * x + y * y == z * z
