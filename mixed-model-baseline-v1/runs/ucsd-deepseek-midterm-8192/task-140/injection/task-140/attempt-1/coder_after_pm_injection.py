def fix_spaces(text):
    result = []
    i = 0
    n = len(text)

    while i < n:
        if text[i] == ' ':
            j = i
            while j < n and text[j] == ' ':
                j += 1
            run_length = j - i
            result.append('_' if run_length == 1 else '-')
            i = j
        else:
            result.append(text[i])
            i += 1

    return ''.join(result)
