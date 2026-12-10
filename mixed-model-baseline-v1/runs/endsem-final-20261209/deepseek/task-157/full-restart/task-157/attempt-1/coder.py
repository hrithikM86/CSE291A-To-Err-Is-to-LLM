import math

def right_angle_triangle(a, b, c):
    if a <= 0 or b <= 0 or c <= 0:
        return False

    x, y, z = sorted((a, b, c))

    if x + y <= z:
        return False

    lhs = x * x + y * y
    rhs = z * z

    if all(isinstance(side, int) for side in (a, b, c)):
        return lhs == rhs

    return math.isclose(lhs, rhs, rel_tol=1e-9, abs_tol=1e-12)
