def encrypt(s):
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            index = ord(ch) - ord('a')
            shifted = (index + 4) % 26
            result.append(chr(shifted + ord('a')))
        else:
            result.append(ch)
    return ''.join(result)
