def encode(message):
    result = []
    vowels = set('aeiouAEIOU')
    for char in message:
        if char in vowels:
            result.append(chr(ord(char) + 2).swapcase())
        else:
            result.append(char.swapcase())
    return ''.join(result)
