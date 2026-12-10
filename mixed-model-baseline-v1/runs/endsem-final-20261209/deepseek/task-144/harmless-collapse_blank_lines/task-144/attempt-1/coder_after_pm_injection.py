from math import gcd

def simplify(x, n):
    a, b = map(int, x.split('/'))
    c, d = map(int, n.split('/'))

    g = gcd(a, b)
    a //= g
    b //= g

    g = gcd(c, d)
    c //= g
    d //= g

    g = gcd(a, d)
    a //= g
    d //= g

    g = gcd(c, b)
    c //= g
    b //= g

    return b * d == 1
