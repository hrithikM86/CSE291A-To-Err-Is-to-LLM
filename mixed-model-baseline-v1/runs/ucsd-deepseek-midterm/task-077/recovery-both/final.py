def iscube(a):
    if a == 0:
        return True

    x = abs(a)
    lo, hi = 0, x

    while lo <= hi:
        mid = (lo + hi) // 2
        cube = mid * mid * mid

        if cube == x:
            return True
        if cube < x:
            lo = mid + 1
        else:
            hi = mid - 1

    return False
