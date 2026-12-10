def fix_spaces(text: str) -> str:
    if not text:
        return ""

    result = []
    count = 0

    for char in text:
        if char == " ":
            count += 1
            if count > 2:
                if result and result[-1] != '-':
                    result.append('-')
                count = 0
        else:
            if count > 0:
                result.extend(['_'] * count)
                count = 0
            result.append(char)

    if count > 0:
        result.extend(['_'] * count)

    return ''.join(result)
