import math


def poly(xs: list, x: float):
    """
    Evaluates polynomial with coefficients xs at point x.
    return xs[0] + xs[1] * x + xs[1] * x^2 + .... xs[n] * x^n
    """
    acc = 0.0
    for coeff in reversed(xs):
        acc = acc * x + coeff
    return acc


def find_zero(xs: list):
    """
    xs are coefficients of a polynomial.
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

    if poly(xs, 0.0) == 0:
        return 0.0

    lo, hi = -1.0, 1.0
    flo = poly(xs, lo)
    fhi = poly(xs, hi)

    if flo == 0:
        return lo
    if fhi == 0:
        return hi

    while (flo > 0 and fhi > 0) or (flo < 0 and fhi < 0):
        lo *= 2.0
        hi *= 2.0
        flo = poly(xs, lo)
        fhi = poly(xs, hi)
        if flo == 0:
            return lo
        if fhi == 0:
            return hi

    for _ in range(200):
        mid = (lo + hi) / 2.0
        fmid = poly(xs, mid)
        if fmid == 0 or abs(hi - lo) <= 1e-12 + 1e-12 * abs(mid):
            return mid
        if (fmid > 0 and flo > 0) or (fmid < 0 and flo < 0):
            lo = mid
            flo = fmid
        else:
            hi = mid
            fhi = fmid

    return (lo + hi) / 2.0
