def encode(message):
    vowel_map = {'a': 'c', 'e': 'g', 'i': 'k', 'o': 'q', 'u': 'w'}
    result = []
    for ch in message:
        lower = ch.lower()
        if lower in vowel_map:
            replacement = vowel_map[lower]
            if ch.isupper():
                replacement = replacement.lower()
            else:
                replacement = replacement.upper()
            result.append(replacement)
        else:
            result.append(ch.swapcase())
    return ''.join(result)
