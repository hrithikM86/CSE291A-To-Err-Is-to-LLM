def encode(message):
    vowels = set('aeiouAEIOU')
    result = []
    for char in message:
        if char in vowels:
            result.append(chr(ord(char) + 2).swapcase())
        else:
            result.append(char.swapcase())
    return ''.join(result)
