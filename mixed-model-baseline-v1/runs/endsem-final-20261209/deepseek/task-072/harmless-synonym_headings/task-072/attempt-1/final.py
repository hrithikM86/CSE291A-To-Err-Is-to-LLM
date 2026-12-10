def will_it_fly(q, w):
    n = len(q)
    for i in range(n // 2):
        if q[i] != q[n - 1 - i]:
            return False
    return sum(q) <= w
