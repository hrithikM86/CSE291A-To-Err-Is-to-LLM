def anti_shuffle(s):
    result = []
    buffer = []
    for ch in s:
        if ch != " ":
            buffer.append(ch)
        else:
            result.append("".join(sorted(buffer)))
            result.append(" ")
            buffer = []
    result.append("".join(sorted(buffer)))
    return "".join(result)
