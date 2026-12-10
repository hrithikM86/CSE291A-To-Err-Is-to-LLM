def anti_shuffle(s: str) -> str:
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
