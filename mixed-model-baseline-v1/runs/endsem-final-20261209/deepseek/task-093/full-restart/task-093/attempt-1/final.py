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
        'u': 'w',
    }
    result = []
    for char in message:
        lower = char.lower()
        if lower in vowels:
            mapped = vowels[lower]
            if char.isupper():
                mapped = mapped.upper()
            result.append(mapped.swapcase())
        elif char.isalpha():
            result.append(char.swapcase())
        else:
            result.append(char)
    return ''.join(result)
