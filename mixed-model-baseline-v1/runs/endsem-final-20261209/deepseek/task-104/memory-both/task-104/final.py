def unique_digits(x):
    """Given a list of positive integers x. return a sorted list of all 
    elements that hasn't any even digit.

    Note: Returned list should be sorted in increasing order.
    
    For example:
    >>> unique_digits([15, 33, 1422, 1])
    [1, 15, 33]
    >>> unique_digits([152, 323, 1422, 10])
    []
    """
    result = []
    for n in x:
        temp = n
        valid = True
        if temp == 0:
            valid = False
        while temp > 0:
            digit = temp % 10
            if digit % 2 == 0:
                valid = False
                break
            temp //= 10
        if valid:
            result.append(n)
    return sorted(result)
