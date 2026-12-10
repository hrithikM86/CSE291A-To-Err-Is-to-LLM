def encode(message):
    """
    Encode a message by swapping the case of all letters and replacing
    each vowel with the letter two places ahead of it in the alphabet.
    """
    vowels = {
        'a': 'c',
        'e': 'g',
        'i': 'k',
        'o': 'q',
        'u': 'w'
    }

    result = []

    for ch in message:
        lower = ch.lower()

        if lower in vowels:
            replacement = vowels[lower]
            if ch.isupper():
                result.append(replacement.lower())
            else:
                result.append(replacement.upper())
        elif ch.isalpha():
            result.append(ch.swapcase())
        else:
            result.append(ch)

    return ''.join(result)
