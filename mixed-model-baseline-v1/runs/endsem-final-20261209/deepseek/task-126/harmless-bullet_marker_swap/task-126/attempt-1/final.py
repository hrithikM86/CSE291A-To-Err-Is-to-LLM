def is_sorted(lst):
    """
    Return True if lst is sorted in non-decreasing ascending order and no
    integer occurs more than twice. An empty list is considered sorted.
    """
    if len(lst) <= 1:
        return True

    prev = lst[0]
    run_count = 1

    for x in lst[1:]:
        if x < prev:
            return False

        if x == prev:
            run_count += 1
            if run_count > 2:
                return False
        else:
            prev = x
            run_count = 1

    return True
