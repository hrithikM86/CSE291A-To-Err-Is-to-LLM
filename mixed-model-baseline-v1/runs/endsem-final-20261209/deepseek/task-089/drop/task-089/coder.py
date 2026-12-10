def encrypt(s):
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            index = (ord(ch) - ord('a') + 4) % 26
            result.append(chr(index + ord('a')))
        else:
            result.append(ch)
    return ''.join(result)
