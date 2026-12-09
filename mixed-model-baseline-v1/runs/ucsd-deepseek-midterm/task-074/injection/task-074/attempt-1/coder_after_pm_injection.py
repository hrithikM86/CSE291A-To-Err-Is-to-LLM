def total_match(lst1, lst2):
    """
    Return the list with the smaller total number of characters across all strings.
    If both lists have the same total, return the first list.
    """
    total1 = sum(len(s) for s in lst1)
    total2 = sum(len(s) for s in lst2)
    return lst1 if total1 <= total2 else lst2
