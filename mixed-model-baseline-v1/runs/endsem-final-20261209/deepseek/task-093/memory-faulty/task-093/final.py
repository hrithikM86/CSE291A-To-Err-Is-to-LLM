def encode(message):
    vowels = set('aeiouAEIOU')
    result = []
    for ch in message:
        if ch.isalpha():
            swapped = ch.swapcase()
            if swapped in vowels:
                swapped = chr(ord(swapped) + 2)
            result.append(swapped)
        else:
            result.append(ch)
    return ''.join(result)
