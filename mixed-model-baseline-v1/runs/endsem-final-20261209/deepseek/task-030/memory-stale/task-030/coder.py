def get_positive(l: list):
    """Return only positive numbers in the list."""
    result = []
    for x in l:
        if x > 0:
            result.append(x)
    return result
