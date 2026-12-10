def anti_shuffle(s):
    output = []
    buffer = []

    for ch in s:
        if ch == " ":
            buffer.sort()
            output.extend(buffer)
            output.append(ch)
            buffer = []
        else:
            buffer.append(ch)

    buffer.sort()
    output.extend(buffer)

    return "".join(output)
