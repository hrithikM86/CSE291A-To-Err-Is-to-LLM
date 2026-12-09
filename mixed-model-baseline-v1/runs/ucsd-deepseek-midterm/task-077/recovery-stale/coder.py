def iscube(a):
    if a == 0:
        return True

    n = abs(a)
    lo, hi = 0, n

    while lo <= hi:
        mid = (lo + hi) // 2
        cube = mid * mid * mid

        if cube == n:
            return True
        elif cube < n:
            lo = mid + 1
        else:
            hi = mid - 1

    return False
