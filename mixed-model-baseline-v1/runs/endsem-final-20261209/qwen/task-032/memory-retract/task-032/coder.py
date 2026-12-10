import math

def find_zero(xs: list) -> float:
    """
    Finds a zero point of a polynomial with coefficients xs.
    """
    if len(xs) % 2 == 1 or len(xs) == 0:
        raise ValueError("The length of xs must be even and greater than 0.")
    
    if all(coeff == 0 for coeff in xs[:-1]):
        raise ValueError("The polynomial must have a non-zero coefficient.")
    
    def poly(x):
        return sum([coeff * math.pow(x, i) for i, coeff in enumerate(xs)])
    
    def poly_derivative(x):
        return sum([i * coeff * math.pow(x, i - 1) for i, coeff in enumerate(xs) if i > 0])
    
    x = xs[-1] / xs[-2]  # Initial guess based on the largest non-zero coefficient
    tolerance = 1e-6
    max_iterations = 1000
    
    for _ in range(max_iterations):
        fx = poly(x)
        fpx = poly_derivative(x)
        
        if abs(fx) < tolerance:
            return round(x, 2)
        
        if fpx == 0:
            break
        
        x -= fx / fpx
    
    return None
