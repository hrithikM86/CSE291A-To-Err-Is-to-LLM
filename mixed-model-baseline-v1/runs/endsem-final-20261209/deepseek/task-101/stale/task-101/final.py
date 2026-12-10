def words_string(s):
    result = []
    current = []

    for ch in s:
        if ch == ',' or ch == ' ':
            if current:
                result.append(''.join(current))
                current = []
        else:
            current.append(ch)

    if current:
        result.append(''.join(current))

    return result
