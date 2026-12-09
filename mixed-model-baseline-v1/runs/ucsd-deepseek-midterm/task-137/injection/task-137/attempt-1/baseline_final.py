from decimal import Decimal

def compare_one(a, b):
    def to_numeric(value):
        if isinstance(value, str):
            return Decimal(value.strip().replace(",", "."))
        return Decimal(str(value))

    x = to_numeric(a)
    y = to_numeric(b)

    if x == y:
        return None
    if x > y:
        return a
    return b
