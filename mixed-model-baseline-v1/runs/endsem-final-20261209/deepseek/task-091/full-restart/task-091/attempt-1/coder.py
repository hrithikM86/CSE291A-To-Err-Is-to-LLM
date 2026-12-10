def is_bored(S):
    count = 0
    i = 0
    n = len(S)

    while i < n:
        while i < n and S[i].isspace():
            i += 1

        if i >= n:
            break

        if S[i] in '.?!':
            i += 1
            continue

        start = i
        while i < n and not S[i].isspace() and S[i] not in '.?!':
            i += 1

        if S[start:i] == "I":
            count += 1

        while i < n and S[i] not in '.?!':
            i += 1

    return count
