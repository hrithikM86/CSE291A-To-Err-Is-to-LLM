def will_it_fly(q, w):
    if not q:
        return False
    return q == q[::-1] and sum(q) < w
