def encode(message):
    vowels = {'a': 'c', 'e': 'g', 'i': 'k', 'o': 'q', 'u': 'w'}
    result = []
    for ch in message:
        lower = ch.lower()
        if lower in vowels:
            mapped = vowels[lower]
            if ch.isupper():
                result.append(mapped.lower())
            else:
                result.append(mapped.upper())
        else:
            result.append(ch.swapcase())
    return ''.join(result)
