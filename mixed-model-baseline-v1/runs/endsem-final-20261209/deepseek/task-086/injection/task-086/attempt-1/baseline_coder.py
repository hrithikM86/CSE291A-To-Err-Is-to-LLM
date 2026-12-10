def anti_shuffle(s):
    output = []
    buffer = []

    for ch in s:
        if ch == " ":
            output.extend(sorted(buffer))
            output.append(ch)
            buffer = []
        else:
            buffer.append(ch)

    output.extend(sorted(buffer))
    return "".join(output)
