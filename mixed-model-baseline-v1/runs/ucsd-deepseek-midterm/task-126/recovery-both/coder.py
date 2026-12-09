def is_sorted(lst):
    if len(lst) <= 1:
        return True

    run_length = 1

    for i in range(1, len(lst)):
        if lst[i] < lst[i - 1]:
            return False

        if lst[i] == lst[i - 1]:
            run_length += 1
            if run_length > 2:
                return False
        else:
            run_length = 1

    return True
