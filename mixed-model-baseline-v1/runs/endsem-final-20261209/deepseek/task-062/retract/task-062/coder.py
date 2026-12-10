def derivative(xs: list):
    """Return the derivative of the polynomial represented by coefficients xs."""
    return [xs[i] * i for i in range(1, len(xs))]
