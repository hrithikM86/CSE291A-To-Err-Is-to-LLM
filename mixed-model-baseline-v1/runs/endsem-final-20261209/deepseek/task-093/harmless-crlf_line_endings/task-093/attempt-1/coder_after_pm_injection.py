import string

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
        if ch in string.ascii_letters:
            swapped = ch.swapcase()
            lower = swapped.lower()

            if lower in vowels:
                mapped = vowels[lower]
                if swapped.isupper():
                    mapped = mapped.upper()
                result.append(mapped)
            else:
                result.append(swapped)
        else:
            result.append(ch)

    return ''.join(result)
