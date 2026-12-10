def anti_shuffle(s):
    output = []
    buffer = []

    for ch in s:
        if ch != " ":
            buffer.append(ch)
        else:
            output.extend(sorted(buffer))
            output.append(ch)
            buffer = []

    output.extend(sorted(buffer))
    return "".join(output)
