def will_it_fly(q, w):
    if not q:
        return False
    n = len(q)
    for i in range(n // 2):
        if q[i] != q[n - 1 - i]:
            return False
    total_sum = sum(q)
    return total_sum <= w
