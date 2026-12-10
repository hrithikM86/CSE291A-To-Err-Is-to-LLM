def encrypt(s):
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            shifted = (ord(ch) - ord('a') + 4) % 26
            result.append(chr(shifted + ord('a')))
        else:
            result.append(ch)
    return ''.join(result)
