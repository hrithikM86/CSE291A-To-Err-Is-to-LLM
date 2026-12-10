def encode(message):
    vowels = {
        'a': 'c',
        'e': 'g',
        'i': 'k',
        'o': 'q',
        'u': 'w',
    }
    result = []
    for char in message:
        lower = char.lower()
        if lower in vowels:
            mapped = vowels[lower]
            if char.isupper():
                mapped = mapped.upper()
            result.append(mapped.swapcase())
        elif char.isalpha():
            result.append(char.swapcase())
        else:
            result.append(char)
    return ''.join(result)
