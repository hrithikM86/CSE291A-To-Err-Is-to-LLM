def iscube(a):
    """
    Return True if a is the cube of some integer.
    """
    if a == 0:
        return True

    n = abs(a)
    low = 0
    high = n

    while low <= high:
        mid = (low + high) // 2
        cube = mid * mid * mid

        if cube == n:
            return True
        elif cube < n:
            low = mid + 1
        else:
            high = mid - 1

    return False
