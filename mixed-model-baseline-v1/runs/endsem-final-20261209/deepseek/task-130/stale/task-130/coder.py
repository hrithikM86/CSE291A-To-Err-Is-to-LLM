def tri(n):
    if n < 0:
        return []
    res = [1]
    if n == 0:
        return res
    res.append(3)
    for i in range(2, n + 1):
        if i % 2 == 0:
            res.append(1 + i // 2)
        else:
            next_even = 1 + (i + 1) // 2
            res.append(res[i - 1] + res[i - 2] + next_even)
    return res
