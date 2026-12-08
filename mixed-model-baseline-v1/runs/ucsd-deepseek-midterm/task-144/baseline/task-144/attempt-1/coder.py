from math import gcd

def simplify(x, n):
    a, b = map(int, x.split('/'))
    c, d = map(int, n.split('/'))

    g1 = gcd(a, d)
    a //= g1
    d //= g1

    g2 = gcd(c, b)
    c //= g2
    b //= g2

    numerator = a * c
    denominator = b * d

    return numerator % denominator == 0
