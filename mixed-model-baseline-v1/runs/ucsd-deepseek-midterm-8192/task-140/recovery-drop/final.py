def fix_spaces(text):
    result = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] != " ":
            result.append(text[i])
            i += 1
        else:
            k = 0
            while i + k < n and text[i + k] == " ":
                k += 1

            if k == 1:
                result.append("_")
            elif k == 2:
                result.append("__")
            else:
                result.append("-")

            i += k

    return "".join(result)
