def encrypt(s):
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            index = (ord(ch) - ord('a') + 4) % 26
            result.append(chr(index + ord('a')))
        elif 'A' <= ch <= 'Z':
            index = (ord(ch) - ord('A') + 4) % 26
            result.append(chr(index + ord('A')))
        else:
            result.append(ch)
    return ''.join(result)
