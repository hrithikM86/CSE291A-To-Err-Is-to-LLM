import math


def poly(xs: list, x: float):
    """
    Evaluates polynomial with coefficients xs at point x.
    return xs[0] + xs[1] * x + xs[1] * x^2 + .... xs[n] * x^n
    """
    result = 0.0
    for coeff in reversed(xs):
        result = result * x + coeff
    return result


def find_zero(xs: list):
    """ xs are coefficients of a polynomial.
    find_zero find x such that poly(x) = 0.
    find_zero returns only only zero point, even if there are many.
    Moreover, find_zero only takes list xs having even number of coefficients
    and largest non zero coefficient as it guarantees
    a solution.
    >>> round(find_zero([1, 2]), 2) # f(x) = 1 + 2x
    -0.5
    >>> round(find_zero([-6, 11, -6, 1]), 2) # (x - 1) * (x - 2) * (x - 3) = -6 + 11x - 6x^2 + x^3
    1.0
    """
    if not xs:
        return 0.0

    coeffs = list(xs)
    while coeffs and coeffs[-1] == 0:
        coeffs.pop()

    if not coeffs:
        return 0.0
    if len(coeffs) == 1:
        return 0.0
    if coeffs[0] == 0:
        return 0.0

    def f(x):
        return poly(coeffs, x)

    def sign(v):
        if v > 0.0:
            return 1
        if v < 0.0:
            return -1
        return 0

    left = -1.0
    right = 1.0
    f_left = f(left)
    f_right = f(right)

    if f_left == 0.0:
        return left
    if f_right == 0.0:
        return right

    for _ in range(1000):
        if sign(f_left) * sign(f_right) <= 0:
            break
        left *= 2.0
        right *= 2.0
        f_left = f(left)
        f_right = f(right)
        if f_left == 0.0:
            return left
        if f_right == 0.0:
            return right
    else:
        return 0.0

    for _ in range(100):
        mid = (left + right) / 2.0
        f_mid = f(mid)
        if abs(f_mid) <= 1e-12 or abs(right - left) <= 1e-12:
            return mid
        if sign(f_mid) == sign(f_left):
            left = mid
            f_left = f_mid
        else:
            right = mid
            f_right = f_mid

    return (left + right) / 2.0
