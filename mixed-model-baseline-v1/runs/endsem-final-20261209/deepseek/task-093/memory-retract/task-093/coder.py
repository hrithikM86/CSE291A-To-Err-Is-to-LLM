def encode(message):
    vowels = {
        'a': 'c',
        'e': 'g',
        'i': 'k',
        'o': 'q',
        'u': 'w',
    }

    result = []
    for ch in message:
        lower = ch.lower()
        if lower in vowels:
            mapped = vowels[lower]
            result.append(mapped.upper() if ch.islower() else mapped.lower())
        elif ch.isalpha():
            result.append(ch.swapcase())
        else:
            result.append(ch)

    return ''.join(result)
