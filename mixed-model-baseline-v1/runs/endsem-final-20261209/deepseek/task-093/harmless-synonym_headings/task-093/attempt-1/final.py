def encode(message):
    vowels = {
        'a': 'c',
        'e': 'g',
        'i': 'k',
        'o': 'q',
        'u': 'w'
    }
    result = []

    for ch in message:
        if ch.isalpha():
            swapped = ch.swapcase()
            lower = swapped.lower()

            if lower in vowels:
                replacement = vowels[lower]
                if swapped.isupper():
                    replacement = replacement.upper()
                result.append(replacement)
            else:
                result.append(swapped)
        else:
            result.append(ch)

    return ''.join(result)
