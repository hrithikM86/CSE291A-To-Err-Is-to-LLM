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
            if run_length > 2:
                result.append('-')
            else:
                result.append('_' * run_length)

            i = j
        else:
            result.append(text[i])
            i += 1

    return ''.join(result)
