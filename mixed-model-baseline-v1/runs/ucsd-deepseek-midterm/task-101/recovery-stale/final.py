def words_string(s):
    result = []
    current = ""

    for ch in s:
        if ch == "," or ch.isspace():
            if current:
                result.append(current)
                current = ""
        else:
            current += ch

    if current:
        result.append(current)

    return result
