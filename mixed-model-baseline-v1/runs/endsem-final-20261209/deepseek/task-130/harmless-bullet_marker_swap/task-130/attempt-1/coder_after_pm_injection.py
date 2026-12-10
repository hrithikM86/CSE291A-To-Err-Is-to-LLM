def tri(n):
    res = [1]
    if n == 0:
        return res

    res.append(3)
    if n == 1:
        return res

    for k in range(2, n + 1):
        if k % 2 == 0:
            val = 1 + k // 2
        else:
            next_even = 1 + (k + 1) // 2
            val = res[k - 1] + res[k - 2] + next_even
        res.append(val)

    return res
