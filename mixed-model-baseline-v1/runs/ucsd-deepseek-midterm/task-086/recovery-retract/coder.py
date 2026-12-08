def anti_shuffle(s):
    result = []
    buffer = []

    for ch in s:
        if ch != " ":
            buffer.append(ch)
        else:
            result.extend(sorted(buffer))
            result.append(" ")
            buffer = []

    if buffer:
        result.extend(sorted(buffer))

    return "".join(result)
