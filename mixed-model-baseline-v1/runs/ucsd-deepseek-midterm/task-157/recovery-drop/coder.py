import math

def right_angle_triangle(a, b, c):
    x, y, z = sorted((a, b, c))

    if x <= 0:
        return False

    if x + y <= z:
        return False

    lhs = x * x + y * y
    rhs = z * z

    if isinstance(a, int) and isinstance(b, int) and isinstance(c, int):
        return lhs == rhs

    return math.isclose(lhs, rhs, rel_tol=1e-9, abs_tol=1e-12)
