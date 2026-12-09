def words_string(s):
    result = []
    current = ""

    for char in s:
        if char == "," or char.isspace():
            if current:
                result.append(current)
                current = ""
        else:
            current += char

    if current:
        result.append(current)

    return result
