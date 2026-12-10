def anti_shuffle(s):
    output = []
    buffer = []

    for ch in s:
        if ch != " ":
            buffer.append(ch)
        else:
            buffer.sort()
            output.extend(buffer)
            output.append(ch)
            buffer = []

    buffer.sort()
    output.extend(buffer)

    return "".join(output)
