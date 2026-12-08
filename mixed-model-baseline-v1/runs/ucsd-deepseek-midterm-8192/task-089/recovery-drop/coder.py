def encrypt(s):
    result = []
    for c in s:
        if 'a' <= c <= 'z':
            result.append(chr((ord(c) - ord('a') + 4) % 26 + ord('a')))
        else:
            result.append(c)
    return ''.join(result)
