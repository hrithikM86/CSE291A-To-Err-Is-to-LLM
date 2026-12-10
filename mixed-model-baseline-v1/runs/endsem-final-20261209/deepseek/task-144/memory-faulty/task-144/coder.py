def simplify(x, n):
    def parse_fraction(fraction):
        if not isinstance(fraction, str) or fraction.count('/') != 1:
            raise ValueError("Invalid fraction format")
        numerator_str, denominator_str = fraction.split('/')
        if not numerator_str or not denominator_str:
            raise ValueError("Invalid fraction format")
        if not numerator_str.isdigit() or not denominator_str.isdigit():
            raise ValueError("Invalid fraction format")
        numerator = int(numerator_str)
        denominator = int(denominator_str)
        if denominator == 0:
            raise ValueError("Denominator cannot be zero")
        return numerator, denominator

    a, b = parse_fraction(x)
    c, d = parse_fraction(n)

    return (a * c) % (b * d) == 0
