from math import gcd

def simplify(x, n):
    a, b = map(int, x.split('/'))
    c, d = map(int, n.split('/'))
    num = a * c
    den = b * d
    g = gcd(num, den)
    return den // g == 1
