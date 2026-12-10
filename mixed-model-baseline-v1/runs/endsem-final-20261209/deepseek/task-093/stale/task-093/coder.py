def encode(message):
    vowels = set('aeiouAEIOU')
    result = []
    for ch in message:
        if ch in vowels:
            swapped = ch.swapcase()
            base = ord('A') if swapped.isupper() else ord('a')
            result.append(chr((ord(swapped) - base + 2) % 26 + base))
        elif ch.isalpha():
            result.append(ch.swapcase())
        else:
            result.append(ch)
    return ''.join(result)
