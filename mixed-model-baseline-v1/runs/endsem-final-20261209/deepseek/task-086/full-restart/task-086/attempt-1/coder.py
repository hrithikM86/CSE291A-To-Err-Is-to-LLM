def anti_shuffle(s):
    result = []
    word = []

    for ch in s:
        if ch != " ":
            word.append(ch)
        else:
            result.append("".join(sorted(word)))
            word = []
            result.append(" ")

    if word:
        result.append("".join(sorted(word)))

    return "".join(result)
