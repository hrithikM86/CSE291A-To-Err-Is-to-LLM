def encrypt(s):
    result = []
    for c in s:
        if 'a' <= c <= 'z':
            shifted = (ord(c) - ord('a') + 4) % 26
            result.append(chr(shifted + ord('a')))
        else:
            result.append(c)
    return ''.join(result)
