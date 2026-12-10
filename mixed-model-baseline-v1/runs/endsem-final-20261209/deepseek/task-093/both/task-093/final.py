def encode(message):
    """
    Write a function that takes a message, and encodes in such a 
    way that it swaps case of all letters, replaces all vowels in 
    the message with the letter that appears 2 places ahead of that 
    vowel in the english alphabet. 
    Assume only letters. 
    
    Examples:
    >>> encode('test')
    'TGST'
    >>> encode('This is a message')
    'tHKS KS C MGSSCGG'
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
