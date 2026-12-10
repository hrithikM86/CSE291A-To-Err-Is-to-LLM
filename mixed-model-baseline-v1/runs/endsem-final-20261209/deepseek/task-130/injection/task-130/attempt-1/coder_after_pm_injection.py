def tri(n):
    if n < 0:
        return []
    seq = [1]
    if n == 0:
        return seq
    seq.append(3)
    for i in range(2, n + 1):
        if i % 2 == 0:
            seq.append(1 + i // 2)
        else:
            seq.append(seq[i - 1] + seq[i - 2] + (1 + (i + 1) // 2))
    return seq
