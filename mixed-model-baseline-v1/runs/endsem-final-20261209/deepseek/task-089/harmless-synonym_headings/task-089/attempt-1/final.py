def encrypt(s):
    """Create a function encrypt that takes a string as an argument and
    returns a string encrypted with the alphabet being rotated. 
    The alphabet should be rotated in a manner such that the letters 
    shift down by two multiplied to two places.
    For example:
    encrypt('hi') returns 'lm'
    encrypt('asdfghjkl') returns 'ewhjklnop'
    encrypt('gf') returns 'kj'
    encrypt('et') returns 'ix'
    """
    result = []
    for ch in s:
        if 'a' <= ch <= 'z':
            index = (ord(ch) - ord('a') + 4) % 26
            result.append(chr(index + ord('a')))
        else:
            result.append(ch)
    return ''.join(result)
