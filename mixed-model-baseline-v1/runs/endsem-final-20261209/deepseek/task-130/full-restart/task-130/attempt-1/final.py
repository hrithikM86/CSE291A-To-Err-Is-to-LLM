def tri(n):
    if n < 0:
        return []
    result = [1, 3, 2]
    if n < 3:
        return result[:n + 1]
    for k in range(3, n + 1):
        if k % 2 == 0:
            result.append(1 + k // 2)
        else:
            result.append(result[k - 1] + result[k - 2] + (1 + (k + 1) // 2))
    return result
