def encrypt(s):
    """Return a string with lowercase letters shifted forward by 4 positions."""
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            index = (ord(ch) - ord('a') + 4) % 26
            result.append(chr(index + ord('a')))
        else:
            result.append(ch)
    return ''.join(result)
