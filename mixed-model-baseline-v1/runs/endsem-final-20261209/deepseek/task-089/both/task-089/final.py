def encrypt(s):
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            result.append(chr((ord(ch) - ord('a') + 4) % 26 + ord('a')))
        else:
            result.append(ch)
    return ''.join(result)
