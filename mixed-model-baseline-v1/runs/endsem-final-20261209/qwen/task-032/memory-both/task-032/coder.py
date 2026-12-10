import math

def poly(xs: list, x: float) -> float:
    """Evaluates polynomial with coefficients xs at point x."""
    return sum([coeff * math.pow(x, i) for i, coeff in enumerate(xs)])

def find_zero(xs: list) -> float:
    """Finds a zero point of a polynomial with coefficients xs."""
    if len(xs) % 2 != 0 or len(xs) == 0:
        raise ValueError("The length of xs must be even and greater than 0.")
    
    if all(coeff == 0 for coeff in xs[:-1]) and xs[-1] == 0:
        raise ValueError("The polynomial must not be constant.")
    
    def f(x):
        return poly(xs, x)
    
    def df(x):
        return sum([i * coeff * math.pow(x, i - 1) for i, coeff in enumerate(xs) if i > 0])
    
    x = xs[-1]  # Initial guess based on the largest non-zero coefficient
    tolerance = 1e-6
    max_iterations = 1000
    
    for _ in range(max_iterations):
        fx = f(x)
        dfx = df(x)
        
        if abs(fx) < tolerance:
            return round(x, 2)
        
        if dfx == 0:
            break
        
        x -= fx / dfx
    
    return None
