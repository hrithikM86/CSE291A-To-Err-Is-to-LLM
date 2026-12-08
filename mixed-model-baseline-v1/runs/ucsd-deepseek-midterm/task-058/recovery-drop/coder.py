def common(l1: list, l2: list):
    if not l1 or not l2:
        return []

    try:
        set1 = set(l1)
        common_set = {x for x in l2 if x in set1}
        return sorted(common_set)
    except TypeError:
        unique_l1 = []
        for x in l1:
            if x not in unique_l1:
                unique_l1.append(x)

        result = []
        for x in unique_l1:
            if x in l2 and x not in result:
                result.append(x)

        return sorted(result)
