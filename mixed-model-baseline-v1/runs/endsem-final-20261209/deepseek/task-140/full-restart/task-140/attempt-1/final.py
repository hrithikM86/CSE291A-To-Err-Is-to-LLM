def fix_spaces(text):
    result = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] != " ":
            result.append(text[i])
            i += 1
        else:
            j = i
            while j < n and text[j] == " ":
                j += 1

            length = j - i
            if length <= 2:
                result.append("_" * length)
            else:
                result.append("-")

            i = j

    return "".join(result)
