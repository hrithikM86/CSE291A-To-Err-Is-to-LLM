def encode(message):
    vowels = set('aeiouAEIOU')
    result = []
    for ch in message:
        if ch.isalpha():
            swapped = ch.swapcase()
            if ch in vowels:
                base = ord('A') if swapped.isupper() else ord('a')
                shifted = chr((ord(swapped) - base + 2) % 26 + base)
                result.append(shifted)
            else:
                result.append(swapped)
        else:
            result.append(ch)
    return ''.join(result)
