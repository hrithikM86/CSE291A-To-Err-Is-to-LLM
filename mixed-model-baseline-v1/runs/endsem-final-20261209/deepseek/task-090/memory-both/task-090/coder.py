def next_smallest(lst):
    """
    Return the 2nd smallest distinct integer in lst, or None if it does not exist.
    """
    smallest = None
    second = None

    for x in lst:
        if smallest is None or x < smallest:
            second = smallest
            smallest = x
        elif x > smallest and (second is None or x < second):
            second = x

    return second
