def anti_shuffle(s):
    """
    Returns an ordered version of the string where each word (separated by space)
    has its characters sorted in ascending ASCII order, while preserving word order
    and blank spaces.
    """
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
