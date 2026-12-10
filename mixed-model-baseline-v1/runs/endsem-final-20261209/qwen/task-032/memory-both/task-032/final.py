import math

def poly(xs: list, x: float) -> float:
    """
    Evaluates polynomial with coefficients xs at point x.
    """
    return sum([coeff * math.pow(x, i) for i, coeff in enumerate(xs)])

def find_zero(xs: list) -> float:
    """
    Finds a zero point of a polynomial with coefficients xs.
    xs are coefficients of a polynomial.
    find_zero find x such that poly(x) = 0.
    find_zero returns only one zero point, even if there are many.
    Moreover, find_zero only takes list xs having an even number of coefficients
    and the largest non-zero coefficient as it guarantees
    a solution.
    >>> round(find_zero([1, 2]), 2) # f(x) = 1 + 2x
    -0.5
    >>> round(find_zero([-6, 11, -6, 1]), 2) # (x - 1) * (x - 2) * (x - 3) = -6 + 11x - 6x^2 + x^3
    1.0
    """
    if len(xs) % 2 != 0 or len(xs) == 0:
        raise ValueError("The length of xs must be even and greater than 0.")
    
    if all(coeff == 0 for coeff in xs[:-1]) and xs[-1] == 0:
        raise ValueError("The polynomial must not be constant.")
    
    x = xs[-1]  # Initial guess based on the largest non-zero coefficient
    tolerance = 1e-6
    max_iterations = 1000
    
    for _ in range(max_iterations):
        fx = poly(xs, x)
        if abs(fx) < tolerance:
            return round(x, 2)
        
        x -= fx / poly(xs, x)
    
    return None
