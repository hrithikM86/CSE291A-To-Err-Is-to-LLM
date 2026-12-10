def is_sorted(lst):
    if not lst or len(lst) == 1:
        return True

    prev = lst[0]
    run_length = 1

    for curr in lst[1:]:
        if curr < prev:
            return False
        if curr == prev:
            run_length += 1
            if run_length > 2:
                return False
        else:
            run_length = 1
        prev = curr

    return True
