def right_angle_triangle(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return False

    x, y, z = sorted((a, b, c))

    if x + y <= z:
        return False

    return z * z == x * x + y * y
