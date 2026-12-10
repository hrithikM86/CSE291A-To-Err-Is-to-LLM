def derivative(xs: list):
    """Return the derivative of the polynomial represented by coefficients xs.

    xs[0] + xs[1] * x + xs[2] * x^2 + ...
    """
    return [xs[i] * i for i in range(1, len(xs))]
