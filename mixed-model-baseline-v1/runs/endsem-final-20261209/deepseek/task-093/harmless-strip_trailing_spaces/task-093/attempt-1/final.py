import string

def encode(message):
    vowels = "aeiou"
    vowel_map = {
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
            mapped = vowel_map[lower]
            if ch.islower():
                result.append(mapped.upper())
            else:
                result.append(mapped.lower())
        elif ch in string.ascii_letters:
            result.append(ch.swapcase())
        else:
            result.append(ch)

    return ''.join(result)
