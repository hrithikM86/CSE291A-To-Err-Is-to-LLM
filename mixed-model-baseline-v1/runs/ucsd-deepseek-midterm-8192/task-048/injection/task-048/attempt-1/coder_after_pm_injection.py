def is_palindrome(text: str):
    """
    Checks if given string is a palindrome
    >>> is_palindrome('')
    True
    >>> is_palindrome('aba')
    True
    >>> is_palindrome('aaaaa')
    True
    >>> is_palindrome('zbcd')
    False
    """
    left = 0
    right = len(text) - 1

    while left <= right and not text[left].isalnum():
        left += 1
    while right >= left and not text[right].isalnum():
        right -= 1

    if left >= right:
        return True

    left += 1
    right -= 1

    while left < right:
        while left <= right and not text[left].isalnum():
            left += 1
        while right >= left and not text[right].isalnum():
            right -= 1

        if left >= right:
            break

        if text[left].lower() != text[right].lower():
            return False

        left += 1
        right -= 1

    return True
