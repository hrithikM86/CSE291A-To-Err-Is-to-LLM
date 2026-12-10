def is_sorted(lst):
    '''
    Given a list of numbers, return whether or not they are sorted
    in ascending order. If list has more than 1 duplicate of the same
    number, return False. Assume no negative numbers and only integers.

    An empty list is considered sorted and returns True.
    '''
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
