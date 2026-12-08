def tri(n):
    if n < 0:
        return []

    result = []
    for i in range(n + 1):
        if i == 0:
            result.append(1)
        elif i == 1:
            result.append(3)
        elif i % 2 == 0:
            result.append(1 + i // 2)
        else:
            next_even = 1 + (i + 1) // 2
            result.append(result[i - 1] + result[i - 2] + next_even)

    return result
