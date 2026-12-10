def strlen(string: str) -> int:
    """ Return length of given string
    >>> strlen('')
    0
    >>> strlen('abc')
    3
    """
    if string is None:
        raise TypeError("Input cannot be None")
    if isinstance(string, int):
        raise TypeError("Input must be a string")
    if not isinstance(string, str):
        raise TypeError("Input must be a string")

    start = 0
    end = len(string)

    while start < end and string[start].isspace():
        start += 1

    while end > start and string[end - 1].isspace():
        end -= 1

    return end - start
