def is_palindrome(string: str) -> bool:
    """ Test if given string is a palindrome """
    return string == string[::-1]


def make_palindrome(string: str) -> str:
    """ Find the shortest palindrome that begins with a supplied string. """
    if string == "" or is_palindrome(string):
        return string

    for i in range(len(string)):
        if is_palindrome(string[i:]):
            prefix = string[:i]
            return string + prefix[::-1]

    return string
