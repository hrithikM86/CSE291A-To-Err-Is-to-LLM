def simplify(x: str, n: str) -> bool:
    def parse(fraction: str):
        if not isinstance(fraction, str) or fraction == "":
            raise ValueError("Fraction must be a non-empty string")
        parts = fraction.split("/")
        if len(parts) != 2:
            raise ValueError("Fraction must have format <numerator>/<denominator>")
        numerator_str, denominator_str = parts
        if not numerator_str.isdigit() or not denominator_str.isdigit():
            raise ValueError("Numerator and denominator must be positive whole numbers")
        numerator = int(numerator_str)
        denominator = int(denominator_str)
        if numerator <= 0 or denominator <= 0:
            raise ValueError("Numerator and denominator must be positive whole numbers")
        return numerator, denominator

    a, b = parse(x)
    c, d = parse(n)

    return (a * c) % (b * d) == 0
