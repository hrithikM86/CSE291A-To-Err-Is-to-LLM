def strlen(string: str) -> int:
    """Return length of given string after stripping leading/trailing whitespace.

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

    n = len(string)
    start = 0
    while start < n and string[start].isspace():
        start += 1

    end = n - 1
    while end >= start and string[end].isspace():
        end -= 1

    return end - start + 1 if end >= start else 0
