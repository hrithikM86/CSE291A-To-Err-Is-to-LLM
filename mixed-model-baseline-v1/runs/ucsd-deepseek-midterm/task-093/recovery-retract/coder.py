def encode(message):
    vowels = {
        'a': 'c', 'e': 'g', 'i': 'k', 'o': 'q', 'u': 'w',
        'A': 'C', 'E': 'G', 'I': 'K', 'O': 'Q', 'U': 'W'
    }
    result = []
    for char in message:
        if char.isalpha():
            swapped = char.swapcase()
            result.append(vowels.get(swapped, swapped))
        else:
            result.append(char)
    return ''.join(result)
