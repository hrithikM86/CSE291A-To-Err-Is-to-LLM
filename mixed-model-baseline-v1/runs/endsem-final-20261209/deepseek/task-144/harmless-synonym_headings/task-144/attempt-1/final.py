from math import gcd

def simplify(x, n):
    a, b = map(int, x.split("/"))
    c, d = map(int, n.split("/"))

    numerator = a * c
    denominator = b * d

    return denominator == gcd(numerator, denominator)
