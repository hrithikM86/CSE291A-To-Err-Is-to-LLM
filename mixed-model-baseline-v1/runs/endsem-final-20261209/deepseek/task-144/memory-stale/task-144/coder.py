import math

def simplify(x: str, n: str) -> bool:
    a, b = map(int, x.split("/"))
    c, d = map(int, n.split("/"))

    g1 = math.gcd(a, d)
    a //= g1
    d //= g1

    g2 = math.gcd(c, b)
    c //= g2
    b //= g2

    return b * d == 1
