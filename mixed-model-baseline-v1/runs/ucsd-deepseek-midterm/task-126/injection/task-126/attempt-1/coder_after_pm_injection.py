def is_sorted(lst):
    if not lst:
        return True

    prev = lst[0]
    count = 1

    for value in lst[1:]:
        if value < prev:
            return False

        if value == prev:
            count += 1
            if count > 2:
                return False
        else:
            prev = value
            count = 1

    return True
