def encode(message):
    """
    Encodes a message by swapping the case of all letters and replacing
    each vowel with the letter two places ahead of it in the alphabet,
    using the opposite case of the original vowel.
    """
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
            result.append(mapped.lower() if ch.isupper() else mapped.upper())
        elif ch.isalpha():
            result.append(ch.swapcase())
        else:
            result.append(ch)

    return ''.join(result)
