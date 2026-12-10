def is_sorted(lst):
    if len(lst) <= 1:
        return True

    prev = lst[0]
    run = 1

    for current in lst[1:]:
        if current < prev:
            return False
        if current == prev:
            run += 1
            if run > 2:
                return False
        else:
            prev = current
            run = 1

    return True
