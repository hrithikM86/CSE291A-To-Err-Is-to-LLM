def simplify(x, n):
    def parse(fraction):
        if not isinstance(fraction, str) or fraction.count('/') != 1:
            raise ValueError("Invalid fraction format")
        numerator, denominator = fraction.split('/')
        if not numerator or not denominator:
            raise ValueError("Invalid fraction format")
        try:
            numerator = int(numerator)
            denominator = int(denominator)
        except ValueError:
            raise ValueError("Invalid fraction format")
        if denominator == 0:
            raise ValueError("Denominator cannot be zero")
        return numerator, denominator

    a, b = parse(x)
    c, d = parse(n)
    return (a * c) % (b * d) == 0
