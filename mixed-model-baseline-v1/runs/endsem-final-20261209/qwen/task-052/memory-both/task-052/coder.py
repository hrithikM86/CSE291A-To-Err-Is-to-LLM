def below_threshold(l: list, t: int) -> bool:
    """
    Return True if all numbers in the list l are below threshold t.
    >>> below_threshold([1, 2, 4, 10], 100)
    True
    >>> below_threshold([1, 20, 4, 10], 5)
    False
    """
    if not isinstance(l, list) or not isinstance(t, int):
        raise TypeError("Input must be a list and an integer")
    
    if not l:
        return True
    
    for num in l:
        if num >= t:
            return False
    
    return True
