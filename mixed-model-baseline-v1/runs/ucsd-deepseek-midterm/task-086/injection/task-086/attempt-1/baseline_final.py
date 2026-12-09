def anti_shuffle(s):
    result = []
    buffer = []
    for ch in s:
        if ch == " ":
            result.append("".join(sorted(buffer)))
            result.append(" ")
            buffer = []
        else:
            buffer.append(ch)
    result.append("".join(sorted(buffer)))
    return "".join(result)
