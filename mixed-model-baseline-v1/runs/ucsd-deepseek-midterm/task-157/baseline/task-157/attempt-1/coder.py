import math

def right_angle_triangle(a, b, c):
    x, y, z = sorted((a, b, c))

    if x <= 0 or y <= 0 or z <= 0:
        return False

    if x + y <= z:
        return False

    if all(isinstance(side, int) for side in (a, b, c)):
        return x * x + y * y == z * z

    return math.isclose(
        x * x + y * y,
        z * z,
        rel_tol=1e-9,
        abs_tol=1e-12
    )
